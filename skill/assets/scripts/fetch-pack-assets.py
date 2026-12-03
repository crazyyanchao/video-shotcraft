#!/usr/bin/env python3
"""Fetch video-shotcraft BGM from the VisionEngine public resource pack.

Python standard library only. The script launches the VisionEngine resources MCP
server (`ve-resources`, or `npx @visionengine/resources`) and calls:

  - list_resource_pack_files
  - download_resource_pack_file

The resource pack contains only the 5 BGM tracks (>3MB each). Page textures,
template SFX and brand SVGs ship with the skill package and are not downloaded.

By default the pack-relative paths are restored under the skill root
(`assets/audio/bgm/*.mp3`), so the documented BGM pool works out of the box.

Commands:
    list      Show the pack contents (path / bytes / checksum / url)
    download  Download missing or changed BGM files (idempotent; hash8 + size check)
    verify    Compare local BGM files with the pack without downloading

Environment:
    VEC_AI_API_KEY  required; the platform injects it in VECONLINE/VECSKILL.
                    Standalone: export VEC_AI_API_KEY=sk-or-v1-...
    VE_MCP_BIN_RESOURCES  optional command override, e.g. "node /path/dist/index.js"
    API_URL / --api-url   default https://api.visionengine-tech.com
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import queue
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path

DEFAULT_IDENTIFIER = "video-shotcraft"
DEFAULT_API_URL = "https://api.visionengine-tech.com"
DEFAULT_TIMEOUT = 600.0
LIST_TIMEOUT = 60.0
LOCK_NAME = ".fetch-pack-assets.lock"
WINDOWS_BAD_CHARS = re.compile(r'[<>:"|?*\x00-\x1f]')
PROTOCOL_VERSION = "2025-06-18"
CLIENT_NAME = "video-shotcraft-fetch-pack-assets"
CLIENT_VERSION = "1.0.0"


class PackError(Exception):
    def __init__(self, message: str, code: str = "PACK_ERROR"):
        super().__init__(message)
        self.code = code


class McpError(PackError):
    def __init__(self, message: str, *, code: str = "MCP_ERROR"):
        super().__init__(message, code=code)


def emit(data: dict) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False))


def skill_root() -> Path:
    # assets/scripts/fetch-pack-assets.py -> skill/
    return Path(__file__).resolve().parents[2]


def target_root(args) -> Path:
    root = Path(args.target_dir).expanduser() if args.target_dir else skill_root()
    root = root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def require_key() -> str:
    key = os.environ.get("VEC_AI_API_KEY", "").strip()
    if not key:
        raise PackError(
            "缺少 VEC_AI_API_KEY。平台（VECONLINE/VECSKILL）会自动注入；"
            "本地运行请先 export VEC_AI_API_KEY=sk-or-v1-...，"
            "或在 https://www.visionengine-tech.com/keys 获取。",
            code="MISSING_API_KEY",
        )
    return key


def resolve_command() -> list:
    override = os.environ.get("VE_MCP_BIN_RESOURCES", "").strip()
    if override:
        return shlex.split(override)
    found = shutil.which("ve-resources")
    if found:
        return [found]
    npx = shutil.which("npx")
    if not npx:
        raise PackError(
            "未找到 Node.js/npx，也没有 PATH 上的 ve-resources。"
            "请安装 Node.js 18+，或设置 VE_MCP_BIN_RESOURCES 指向本地 @visionengine/resources 的 dist/index.js。",
            code="MCP_RUNTIME_MISSING",
        )
    return [npx, "-y", "@visionengine/resources@latest"]


def child_env(root: Path, args) -> dict:
    env = os.environ.copy()
    env["VEC_AI_API_KEY"] = require_key()
    env["API_URL"] = args.api_url
    env["WORKDIR"] = str(root)
    env["API_TIMEOUT_MS"] = str(int(LIST_TIMEOUT * 1000))
    env["DOWNLOAD_TIMEOUT_MS"] = str(int(args.timeout * 1000))
    return env


class McpClient:
    """Minimal newline-delimited JSON-RPC MCP stdio client."""

    def __init__(self, command: list, env: dict, cwd: Path):
        self.command = command
        self.env = env
        self.cwd = str(cwd)
        self.proc = None
        self._responses: "queue.Queue[dict]" = queue.Queue()
        self._stderr = collections.deque(maxlen=200)
        self._next_id = 0
        self._id_lock = threading.Lock()

    def _spawn(self, argv: list):
        return subprocess.Popen(
            argv,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=self.cwd,
            env=self.env,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )

    def start(self) -> None:
        try:
            self.proc = self._spawn(self.command)
        except OSError:
            if os.name == "nt" and self.command and self.command[0].lower().endswith((".cmd", ".bat")):
                wrapped = [
                    os.environ.get("COMSPEC", "cmd.exe"),
                    "/d",
                    "/s",
                    "/c",
                    subprocess.list2cmdline(self.command),
                ]
                self.proc = self._spawn(wrapped)
            else:
                raise
        threading.Thread(target=self._read_stdout, daemon=True).start()
        threading.Thread(target=self._read_stderr, daemon=True).start()
        self._rpc(
            "initialize",
            {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": CLIENT_NAME, "version": CLIENT_VERSION},
            },
            timeout=60.0,
        )
        self._notify("notifications/initialized")

    def _read_stdout(self) -> None:
        assert self.proc and self.proc.stdout
        for line in self.proc.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(message, dict) and "id" in message and (
                "result" in message or "error" in message
            ):
                self._responses.put(message)

    def _read_stderr(self) -> None:
        assert self.proc and self.proc.stderr
        for line in self.proc.stderr:
            self._stderr.append(line.rstrip())

    def _send(self, message: dict) -> None:
        assert self.proc and self.proc.stdin
        self.proc.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()

    def _notify(self, method: str, params: dict | None = None) -> None:
        self._send({"jsonrpc": "2.0", "method": method, "params": params or {}})

    def _rpc(self, method: str, params: dict, timeout: float) -> dict:
        with self._id_lock:
            self._next_id += 1
            request_id = self._next_id
        self._send({"jsonrpc": "2.0", "id": request_id, "method": method, "params": params})
        deadline = time.time() + timeout
        while True:
            remaining = deadline - time.time()
            if remaining <= 0:
                raise McpError(f"等待 MCP {method} 超时（{timeout:.0f}s）")
            try:
                message = self._responses.get(timeout=min(0.5, remaining))
            except queue.Empty:
                if self.proc.poll() is not None:
                    tail = " | ".join(self._stderr) or "无 stderr"
                    raise McpError(
                        f"MCP server 退出（code={self.proc.returncode}）：{tail}",
                        code="MCP_SERVER_EXITED",
                    )
                continue
            if message.get("id") != request_id:
                continue
            if "error" in message:
                error = message["error"]
                raise McpError(f"MCP {method} 失败：{error.get('message', error)}")
            return message.get("result") or {}

    def call(self, tool: str, arguments: dict, timeout: float = DEFAULT_TIMEOUT):
        result = self._rpc("tools/call", {"name": tool, "arguments": arguments}, timeout=timeout)
        texts = [
            item.get("text", "")
            for item in (result.get("content") or [])
            if isinstance(item, dict) and item.get("type") == "text"
        ]
        raw = "\n".join(texts)
        if result.get("isError"):
            raise McpError(raw or f"{tool} 返回 isError")
        parsed = None
        if raw:
            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError:
                parsed = None
        if isinstance(parsed, dict) and parsed.get("success") is False:
            raise McpError(str(parsed.get("error") or raw), code="MCP_TOOL_FAILED")
        if parsed is None:
            raise McpError(f"{tool} 返回了非 JSON 内容：{raw[:300]}")
        return parsed

    def close(self) -> None:
        if not self.proc:
            return
        try:
            if self.proc.stdin:
                self.proc.stdin.close()
        except Exception:
            pass
        try:
            self.proc.wait(timeout=2)
            return
        except Exception:
            pass
        try:
            self.proc.terminate()
            self.proc.wait(timeout=2)
        except Exception:
            try:
                self.proc.kill()
            except Exception:
                pass


@contextmanager
def download_lock(root: Path):
    lock_path = root / LOCK_NAME
    try:
        fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise PackError(f"另一个下载进程正在运行（{lock_path}）；确认无进程后删除该锁文件。", code="LOCKED")
    try:
        os.write(fd, str(os.getpid()).encode("ascii"))
        os.close(fd)
        yield
    finally:
        try:
            lock_path.unlink()
        except FileNotFoundError:
            pass


def hash8(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()[:8]


def local_path(root: Path, relative: str) -> Path:
    parts = relative.split("/")
    if not relative or relative.startswith("/") or "\\" in relative:
        raise PackError(f"包内路径不合法：{relative}")
    for part in parts:
        if not part or part in (".", "..") or WINDOWS_BAD_CHARS.search(part):
            raise PackError(f"包内路径不合法：{relative}")
    return root.joinpath(*parts)


def call_with_retry(client: McpClient, tool: str, arguments: dict, timeout: float, attempts: int = 2):
    """Retry transient MCP/network failures once (e.g. Node fetch failed)."""
    last = None
    for attempt in range(attempts):
        try:
            return client.call(tool, arguments, timeout=timeout)
        except McpError as exc:
            last = exc
            if attempt + 1 < attempts:
                time.sleep(1.0)
    raise last if last else McpError(f"{tool} failed")


def list_files(client: McpClient, identifier: str, prefix: str | None) -> list:
    items = []
    cursor = None
    while True:
        args = {"identifier": identifier, "limit": 200}
        if prefix:
            args["prefix"] = prefix
        if cursor:
            args["cursor"] = cursor
        data = call_with_retry(client, "list_resource_pack_files", args, LIST_TIMEOUT)
        items.extend(data.get("items") or [])
        cursor = data.get("nextCursor")
        if not cursor:
            return items


def matches(path: Path, size, checksum) -> bool:
    try:
        if size is not None and path.stat().st_size != int(size):
            return False
        if checksum:
            return hash8(path) == checksum
        return True
    except OSError:
        return False


def progress(args, message: str) -> None:
    if not args.quiet:
        print(message, file=sys.stderr, flush=True)


def open_client(args, root: Path) -> McpClient:
    command = resolve_command()
    client = McpClient(command, child_env(root, args), root)
    try:
        client.start()
    except Exception:
        client.close()
        raise
    return client


def cmd_list(args) -> int:
    root = target_root(args)
    client = open_client(args, root)
    try:
        files = list_files(client, args.identifier, args.prefix)
    finally:
        client.close()
    emit(
        {
            "success": True,
            "identifier": args.identifier,
            "total": len(files),
            "files": [
                {
                    "path": item.get("path"),
                    "bytes": item.get("bytes"),
                    "checksum": item.get("checksum"),
                    "url": item.get("url"),
                }
                for item in files
            ],
        }
    )
    return 0


def cmd_download(args) -> int:
    root = target_root(args)
    with download_lock(root):
        client = open_client(args, root)
        try:
            files = list_files(client, args.identifier, args.prefix)
            downloaded = 0
            skipped = 0
            errors = []
            for index, item in enumerate(files, 1):
                relative = item.get("path") or ""
                try:
                    destination = local_path(root, relative)
                    if not args.force and destination.exists() and matches(
                        destination, item.get("bytes"), item.get("checksum")
                    ):
                        skipped += 1
                        progress(args, f"[{index}/{len(files)}] skip {relative}")
                        continue
                    call_with_retry(
                        client,
                        "download_resource_pack_file",
                        {
                            "identifier": args.identifier,
                            "path": relative,
                            "targetDir": ".",
                        },
                        args.timeout,
                    )
                    if not destination.exists():
                        raise PackError("下载后本地文件不存在")
                    if item.get("bytes") is not None and destination.stat().st_size != int(
                        item["bytes"]
                    ):
                        raise PackError(
                            f"大小不一致：本地 {destination.stat().st_size}，期望 {item['bytes']}"
                        )
                    if item.get("checksum") and hash8(destination) != item["checksum"]:
                        raise PackError("hash8 不一致")
                    downloaded += 1
                    progress(args, f"[{index}/{len(files)}] ok {relative}")
                except Exception as exc:
                    errors.append({"path": relative, "error": str(exc)})
                    progress(args, f"[{index}/{len(files)}] FAIL {relative}: {exc}")
            emit(
                {
                    "success": not errors,
                    "identifier": args.identifier,
                    "targetDir": str(root),
                    "total": len(files),
                    "downloaded": downloaded,
                    "skipped": skipped,
                    "failed": len(errors),
                    "errors": errors,
                }
            )
            return 0 if not errors else 1
        finally:
            client.close()


def cmd_verify(args) -> int:
    root = target_root(args)
    client = open_client(args, root)
    try:
        files = list_files(client, args.identifier, args.prefix)
    finally:
        client.close()
    ok = 0
    missing = []
    mismatched = []
    for item in files:
        relative = item.get("path") or ""
        try:
            path = local_path(root, relative)
        except PackError as exc:
            mismatched.append({"path": relative, "error": str(exc)})
            continue
        if not path.exists():
            missing.append(relative)
            continue
        if matches(path, item.get("bytes"), item.get("checksum")):
            ok += 1
        else:
            mismatched.append(
                {
                    "path": relative,
                    "localBytes": path.stat().st_size,
                    "expectedBytes": item.get("bytes"),
                    "localHash8": hash8(path),
                    "expectedHash8": item.get("checksum"),
                }
            )
    emit(
        {
            "success": not missing and not mismatched,
            "identifier": args.identifier,
            "targetDir": str(root),
            "total": len(files),
            "ok": ok,
            "missing": missing,
            "mismatched": mismatched,
        }
    )
    return 0 if not missing and not mismatched else 1


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--identifier", default=DEFAULT_IDENTIFIER, help="资源包标识符（默认 video-shotcraft）")
    common.add_argument("--prefix", default=None, help="只处理该包内路径前缀，例如 assets/audio/bgm/")
    common.add_argument("--target-dir", default=None, help="下载根目录（默认技能根目录）")
    common.add_argument("--api-url", default=DEFAULT_API_URL, help="ve-backend 地址")
    common.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="单文件下载超时秒数（默认 600）")
    common.add_argument("--quiet", action="store_true", help="不输出进度到 stderr")

    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", parents=[common], help="列出资源包内容，不下载")
    download = commands.add_parser("download", parents=[common], help="下载缺失/变更文件（幂等）")
    download.add_argument("--force", action="store_true", help="忽略本地已有文件，强制重下")
    commands.add_parser("verify", parents=[common], help="比对本地文件与资源包，不下载")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "list":
            return cmd_list(args)
        if args.command == "download":
            return cmd_download(args)
        if args.command == "verify":
            return cmd_verify(args)
        raise PackError(f"未知命令：{args.command}", code="UNKNOWN_COMMAND")
    except PackError as exc:
        emit({"success": False, "error": str(exc), "code": exc.code})
        return 2 if exc.code in ("MISSING_API_KEY", "MCP_RUNTIME_MISSING", "LOCKED") else 1
    except OSError as exc:
        emit({"success": False, "error": str(exc), "code": "IO_ERROR"})
        return 1
    except KeyboardInterrupt:
        emit({"success": False, "error": "interrupted", "code": "INTERRUPTED"})
        return 130


if __name__ == "__main__":
    sys.exit(main())
