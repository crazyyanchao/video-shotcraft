# BGM 资源包（`video-shotcraft`）

本技能只把 **5 首大于 3MB 的 BGM 备选**放在 VisionEngine 公共资源包
**`video-shotcraft`**，由 `assets/scripts/fetch-pack-assets.py` 通过
`@visionengine/resources` MCP 按需下载。

页面纹理（`demos/_textures`、`template/public/textures/live`）、模板 SFX
（`template/public/audio`）和品牌 SVG（`assets/brand`）仍随技能包提供，**不在**这个
资源包里，也不需要下载。

## 资源包里有什么

| 包内路径 | 用途 |
|---|---|
| `assets/audio/bgm/bgm-tech-house.mp3` | BGM 备选（Mixkit；来源待复核） |
| `assets/audio/bgm/cat-walk.mp3` | BGM 备选（Mixkit Stock Music Free License） |
| `assets/audio/bgm/g-eazy-nba-type.mp3` | BGM 备选（Mixkit Stock Music Free License） |
| `assets/audio/bgm/house-vibez.mp3` | BGM 备选（Mixkit Stock Music Free License） |
| `assets/audio/bgm/tonight-hiphop.mp3` | BGM 备选（Mixkit Stock Music Free License） |

授权记录：`assets/audio/ATTRIBUTION.md`。模板历史 SFX 的授权（含 5 个待复核项）见
`template/public/audio/ATTRIBUTION.md`，但那些文件随技能包提供，不在资源包里。

## 前置条件

- `VEC_AI_API_KEY`：平台（VECONLINE / VECSKILL）会自动注入；本地运行
  `export VEC_AI_API_KEY=sk-or-v1-...`（可在 https://www.visionengine-tech.com/keys 获取）。
- Python 3.9+（仅标准库）。
- `ve-resources` 在 PATH 上（平台预装），或 Node.js 18+ / `npx`（脚本会回退到
  `npx -y @visionengine/resources@latest`）。
- 不需要其他 Key；资源包读取不扣积分，只按 API Key 限流。

## 命令

```bash
# 查看资源包内容（不下载）
python3 assets/scripts/fetch-pack-assets.py list

# 下载缺失/变更的 BGM（幂等；已有且 hash8/大小一致则跳过）
python3 assets/scripts/fetch-pack-assets.py download
python3 assets/scripts/fetch-pack-assets.py download --prefix assets/audio/bgm/

# 强制重下（例如怀疑本地文件被改过）
python3 assets/scripts/fetch-pack-assets.py download --force

# 只比对本地 BGM 与资源包，不下载
python3 assets/scripts/fetch-pack-assets.py verify
```

通用参数：

| 参数 | 说明 |
|---|---|
| `--identifier` | 资源包标识符，默认 `video-shotcraft` |
| `--prefix` | 只处理该包内路径前缀，默认全部（当前只有 BGM） |
| `--target-dir` | 下载根目录；默认脚本所在技能根目录 |
| `--force` | 忽略本地已有文件，强制重新下载（仅 `download`） |
| `--api-url` | ve-backend 地址，默认 `https://api.visionengine-tech.com` |
| `--timeout` | 单文件下载超时秒数，默认 600 |
| `--quiet` | 不输出进度到 stderr |

输出为 JSON（stdout），进度写 stderr。`download` 汇总
`total / downloaded / skipped / failed`；`verify` 输出 `missing / mismatched / ok`。

## 恢复后的路径

脚本默认把包内路径原样恢复到技能根目录：

```text
skill/
└── assets/audio/bgm/*.mp3
```

页面纹理、模板 SFX、品牌 SVG 本来就在技能包里，不受脚本影响。

如果技能目录只读（例如某些平台把技能挂在只读路径），可以：

1. 把技能复制到可写目录后再运行；或
2. `--target-dir <可写目录>` 下载到镜像目录，再把 `assets/audio/bgm/` 拷回/软链到使用位置。

## 何时运行

- 需要从 5 首 BGM 里选曲时（阶段 6 声音设计），运行 `download`。
- 不需要 BGM、或用户自带音乐时，可以不下载。
- 资源包更新后，`download` 会按 `checksum`（hash8）+ `bytes` 发现变化并重新下载。
- 脚本幂等；重复执行不会重复下载。

## 管理端更新

普通用户只读。资源包由管理员在 ve-admin 的「公共资源包」页面维护：

- 标识符：`video-shotcraft`
- 只放 5 首大于 3MB 的 BGM；不要把小于 3MB 的音效、图片或 SVG 放进来，保持资源包精简。
- 上传后返回公开 CDN 直链；技能侧无需改代码，运行 `download` 即可拿到新内容。

## 授权与来源

- BGM：Mixkit Stock Music Free License；`bgm-tech-house.mp3` 无法逐曲反查，商用前复核。
- 模板 SFX（随技能包提供，不在资源包）：6 个已核验 Mixkit；
  `keyboard.mp3`、`riser-cine.mp3`、`sparkle.mp3`、`whoosh-big.mp3`、`pop.mp3` 来源待复核。
- 模板截图：来自内部研究管理工具的虚构演示数据；对外成片前应替换为目标产品截图。
- 详见 `assets/audio/ATTRIBUTION.md` 与 `template/public/audio/ATTRIBUTION.md`。

资源包是公开可读的（API Key 只用于换取直链）；不要把未确认授权的素材用于对外分发。

## 故障排查

| 现象 | 处理 |
|---|---|
| `MISSING_API_KEY` | 设置 `VEC_AI_API_KEY`；平台内应由平台自动注入 |
| `MCP_RUNTIME_MISSING` | 安装 Node.js 18+ / npx，或把 `VE_MCP_BIN_RESOURCES` 指向本地 `@visionengine/resources` 的 `dist/index.js` |
| `fetch failed` 偶发 | 脚本已对列表/单文件重试一次；仍失败时检查网络后重跑 `download` |
| `LOCKED` | 另一个下载进程在运行；确认无进程后删除技能根目录下的 `.fetch-pack-assets.lock` |
| `verify` 报 mismatched | 用 `download --force` 重新拉取 |
| 技能目录只读 | 复制到可写目录，或用 `--target-dir` |
