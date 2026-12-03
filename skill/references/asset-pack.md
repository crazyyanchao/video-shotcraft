# 素材包（`video-shotcraft` 公共资源包）

本技能的图片/音频不再随技能包分发，统一放在 VisionEngine 公共资源包
**`video-shotcraft`**，由 `assets/scripts/fetch-pack-assets.py` 通过
`@visionengine/resources` MCP 按需下载。

## 资源包里有什么

| 包内路径 | 用途 |
|---|---|
| `assets/audio/bgm/*.mp3` | 5 首 BGM 备选（Mixkit Stock Music Free License；授权见 `assets/audio/ATTRIBUTION.md`） |
| `template/public/audio/*.mp3` | 模板固定 SFX（历史依赖；授权见 `template/public/audio/ATTRIBUTION.md`） |
| `template/public/textures/live/*.png` | Ink Press 模板的整页截图 / 元素切片 / 空板 |
| `demos/_textures/*.png` | demo 的真实页面纹理（使用时复制到目标工程 `public/textures/live/`） |
| `assets/brand/*.svg` | 品牌 logo / 字标（README、Codex 图标；默认仍保留在技能包里） |

`live-layout.json`、`ATTRIBUTION.md`、`BRAND.md` 等文本文件不在资源包里，始终随技能包提供。

> 这些是技能自带的演示/模板素材，不是用户产品素材。做用户产品片时，页面截图仍按
> `references/pipeline.md` 阶段 4 采集目标产品自己的页面，不能拿演示截图替代。

## 前置条件

- `VEC_AI_API_KEY`：平台（VECONLINE / VECSKILL）会自动注入；本地运行
  `export VEC_AI_API_KEY=sk-or-v1-...`（可在 https://www.visionengine-tech.com/keys 获取）。
- Python 3.9+（仅标准库）。
- `ve-resources` 在 PATH 上（平台预装），或 Node.js 18+ / `npx`（脚本会回退到
  `npx -y @visionengine/resources@latest`）。
- 不需要 Freesound/OpenRouter 等其他 Key；资源包读取不扣积分，只按 API Key 限流。

## 命令

```bash
# 查看资源包内容（不下载）
python3 assets/scripts/fetch-pack-assets.py list
python3 assets/scripts/fetch-pack-assets.py list --prefix assets/audio/bgm/

# 下载缺失/变更的素材（幂等；已有且 hash8/大小一致则跳过）
python3 assets/scripts/fetch-pack-assets.py download

# 只补某一类
python3 assets/scripts/fetch-pack-assets.py download --prefix template/public/audio/
python3 assets/scripts/fetch-pack-assets.py download --prefix assets/audio/bgm/

# 强制重下（例如怀疑本地文件被改过）
python3 assets/scripts/fetch-pack-assets.py download --prefix assets/brand/ --force

# 只比对本地与资源包，不下载
python3 assets/scripts/fetch-pack-assets.py verify
```

通用参数：

| 参数 | 说明 |
|---|---|
| `--identifier` | 资源包标识符，默认 `video-shotcraft` |
| `--prefix` | 只处理该包内路径前缀 |
| `--target-dir` | 下载根目录；默认脚本所在技能根目录 |
| `--force` | 忽略本地已有文件，强制重新下载（仅 `download`） |
| `--api-url` | ve-backend 地址，默认 `https://api.visionengine-tech.com` |
| `--timeout` | 单文件下载超时秒数，默认 600 |
| `--quiet` | 不输出进度到 stderr |

输出为 JSON（stdout），进度写 stderr。`download` 汇总
`total / downloaded / skipped / failed`；`verify` 输出 `missing / mismatched / ok`。

## 恢复后的路径

脚本默认把包内路径原样恢复到技能根目录，和仓库原有布局完全一致：

```text
skill/
├── assets/audio/bgm/*.mp3
├── assets/brand/*.svg
├── demos/_textures/*.png
└── template/public/
    ├── audio/*.mp3
    └── textures/live/*.png
```

如果技能目录只读（例如某些平台把技能挂在只读路径），可以：

1. 把技能复制到可写目录后再运行；或
2. `--target-dir <可写目录>` 下载到镜像目录，再按相同结构使用。

## 首次使用 / 何时运行

- **首次使用、模板或 demo 前**：先运行 `download`。否则
  `template/public/textures/live`、`template/public/audio`、`demos/_textures` 里的
  图片/音频缺失，模板和 demo 会找不到 `staticFile()` 资源。
- 只做镜头卡分析/写作、不跑模板或 demo 时，可以不下载；需要 BGM 时再
  `--prefix assets/audio/bgm/`。
- 资源包更新后，`download` 会按 `checksum`（hash8）+ `bytes` 发现变化并重新下载。
- 脚本幂等；重复执行不会重复下载。

## 管理端更新

普通用户只读。资源包由管理员在 ve-admin 的「公共资源包」页面维护：

- 标识符：`video-shotcraft`
- 更新方式：选择文件夹 / 单文件上传；同路径覆盖、新路径追加
- 上传后返回公开 CDN 直链；技能侧无需改代码，运行 `download` 即可拿到新内容

## 授权与来源

- BGM：Mixkit Stock Music Free License；`bgm-tech-house.mp3` 无法逐曲反查，商用前复核。
- 模板 SFX：6 个已核验 Mixkit；`keyboard.mp3`、`riser-cine.mp3`、`sparkle.mp3`、
  `whoosh-big.mp3`、`pop.mp3` 来源待复核。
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
| `verify` 报 mismatched | 用 `download --force` 重新拉取对应前缀 |
| 技能目录只读 | 复制到可写目录，或用 `--target-dir` |
