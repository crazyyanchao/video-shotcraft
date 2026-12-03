<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="skill/assets/brand/logo-mark-reverse.svg">
  <source media="(prefers-color-scheme: light)" srcset="skill/assets/brand/logo-mark.svg">
  <img alt="video-shotcraft logo" src="skill/assets/brand/logo-mark.svg" width="96" height="96">
</picture>

# video-shotcraft

[English](README.md) | **中文**

[![Gallery](https://img.shields.io/badge/Gallery-live%20previews-d3923c)](https://vincentwei1021.github.io/video-shotcraft/)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-d97757)](skill/SKILL.md)
[![Codex](https://img.shields.io/badge/Codex-skill-10a37f)](skill/SKILL.md)

[**▶ 在 Gallery 浏览全部 150 个镜头**](https://vincentwei1021.github.io/video-shotcraft/)

</div>

## 它做什么

对 Claude Code 或 Codex 说一句「给我的产品做一支宣传片」。agent 会抓取你的真实页面，从调校好的动效配方库里挑镜头，
排分镜，用 [Remotion](https://www.remotion.dev/) 做动画，按音乐卡点剪辑，配上音效，逐帧检查，最后交给你一支
成品 MP4 和它的 Remotion 工程——每一帧都能在代码里继续改。

它不是视频生成模型。每一帧都由代码基于你自己的截图和文案绘制，画面清晰、品牌准确，也能逐项修改。

## 安装

为 Claude Code 和 Codex 调校。最简单的方式是把仓库链接丢给你的 agent：

```text
帮我安装这个 skill：https://github.com/Vincentwei1021/video-shotcraft
```

或者用 [skills](https://skills.sh/) CLI：

```bash
npx skills add Vincentwei1021/video-shotcraft
```

或者手动安装：

```bash
git clone https://github.com/Vincentwei1021/video-shotcraft.git
cd video-shotcraft/skill
ln -s "$(pwd)" ~/.claude/skills/video-shotcraft   # Claude Code
ln -s "$(pwd)" ~/.codex/skills/video-shotcraft    # Codex
```

国内访问 GitHub 慢的话，可以从 AtomGit 镜像克隆：
`git clone https://atomgit.com/VincentWei/video-shotcraft.git`。

### 下载 BGM 素材

技能的页面纹理、模板 SFX 与品牌 SVG 随包提供；只有 **5 首 BGM 备选（均大于 3MB）**
通过 **VisionEngine 公共资源包 `video-shotcraft`** 分发。需要 BGM 时运行一次
（幂等，使用 VisionEngine resources MCP）：

```bash
export VEC_AI_API_KEY=sk-or-v1-...   # VECONLINE / VECSKILL 会自动注入
cd ~/.claude/skills/video-shotcraft   # 或 ~/.codex/skills/video-shotcraft
python3 assets/scripts/fetch-pack-assets.py download
```

不需要其他 Key；资源包读取不扣积分。`list` / `verify`、路径布局与故障排查见
[asset-pack.md](skill/references/asset-pack.md)。用户自己的产品截图仍按制作流水线采集，
不从该资源包下载。

> 本 `slim/production-only` 分支（fork：`crazyyanchao/video-shotcraft`）不再随包携带
> 5 首 BGM（纹理与模板 SFX 仍随包提供）；请从该 fork/分支安装，或直接复制 `skill/`。上游
> `Vincentwei1021/video-shotcraft` 仍包含完整媒体。

## 使用

直接描述你想要的片子就行，不需要命令。

| 你说 | 会发生什么 |
|---|---|
| `用 video-shotcraft 给我的产品做一支宣传片。` | agent 先介绍 Ink Press 模板并问你是否采用，然后抓取页面、做片 |
| `用 Ink Press 模板给这个仓库做一支发布片。` | 最快的路径：把你的截图、文案和标志放进已验收的模板 |
| `用 deck-deal-flyin 和 row-embed 两张镜头卡展示这个功能。` | 你按名字点镜头（名字可以直接从 Gallery 复制） |
| `参考 spotlight-hero-card，为这个页面设计一个产品特写镜头。` | 单个镜头，按你的产品改编 |

## 镜头库

124 张配方卡，分 10 类，共 150 个镜头。可以在 [Gallery](https://vincentwei1021.github.io/video-shotcraft/)
里搜索、筛选、复制卡名。

| 类别 | 镜头数 | 类别 | 镜头数 |
|---|---|---|---|
| 开场与品牌 | 11 | 运镜与空间 | 13 |
| 转场 | 19 | 文字与字卡 | 25 |
| 界面登场 | 22 | 交互演示 | 13 |
| 数据与指标 | 9 | 光效与强调 | 23 |
| 节奏与蒙太奇 | 8 | 收尾 | 7 |

每张卡在 `references/shots/<类别>/<卡名>.md`，对应的 Remotion 实现在 `demos/<类别>/<卡名>/`
（怎么接进你的工程见 [demos/README.md](skill/demos/README.md)）。

## 你会拿到什么

| 产出 | 说明 |
|---|---|
| 成片 | `MP4`，1920×1080、30fps、h264，含音乐和音效 |
| Remotion 工程 | 整支片的源码：每个镜头都是一个 React 组件，你或 agent 都能改 |
| 镜头卡与 demo 源码 | 124 张配方卡 + 调校过的 TSX 实现，可复制进任意 Remotion 工程 |
| 制作方法 | 素材采集、风格定调、分镜、声音设计、节奏卡点、最终验收，见 [references/](skill/references/pipeline.md) |

另外还附带：可复用的 Remotion 组件（2.5D 页面相机、字幕、闪切、数字滚动）、Freesound 音效搜索下载工具和
页面素材采集脚本。5 首 BGM（均大于 3MB）放在 VisionEngine 公共资源包，由
`assets/scripts/fetch-pack-assets.py` 下载；模板 SFX 与 demo/模板纹理随技能包提供。

## 环境要求

| 需要 | 用途 |
|---|---|
| Node.js 和 npm | Remotion 渲染与成片模板 |
| ffmpeg / ffprobe | 抽帧检查与最终验收 |
| [uv](https://docs.astral.sh/uv/) | 只在分析 BGM 节拍时用（跑一次性的 Python 脚本） |
| puppeteer | 只在抓取页面时用，采集脚本会按需安装 |
| Python 3.9+ | BGM 下载脚本（仅标准库） |
| `VEC_AI_API_KEY` | 换取 BGM 的公共资源包直链（平台内自动注入） |
| `ve-resources` 或 Node.js 18+ / npx | 素材下载脚本使用的 VisionEngine resources MCP |

Remotion 首次渲染时会自动下载自己的无头 Chrome。已在 macOS 上测试，Linux 参考下面的说明。

<details>
<summary><b>Linux 服务器 / CI 注意事项</b></summary>

在无显示器的 Linux 服务器上渲染（实测环境：2 核、Node 22）会遇到三个坑，各加一个参数就能解决：

1. **并发上限**：低核机器上 `remotion still/render` 会报 "Maximum for --concurrency is 2"。加 `--concurrency=1`。
2. **旧版 headless 被移除**：新版 Chrome/Chromium 删了旧 headless 模式，让 Remotion 指向系统 chromium 会启动失败。
   改用 chrome-headless-shell 二进制，不要用完整版 Chrome。
3. **CDN 访问不了**：remotion.media 访问不了时（国内常见），headless-shell 自动下载会失败。
   用 `--browser-executable=<本地 chrome-headless-shell 路径>` 指定本地二进制。

加上这三个参数后，内置模板即可正常渲染。

</details>

<details>
<summary><b>项目结构</b></summary>

```text
video-shotcraft/
├── SKILL.md                 # Agent 使用入口与核心制作规则
├── references/
│   ├── pipeline.md          # 完整制作流水线
│   ├── guided-free-creation.md # 共同创作的确认节点
│   ├── shots/               # 124 张镜头配方卡，按功能分 10 类
│   ├── sequences/           # 可复用的全片结构与桥段模板
│   ├── aesthetic-rules.md   # 视觉验收准则
│   ├── final-review.md      # 交付前独立终检清单
│   ├── music-beat-sync.md   # BGM 节奏分析与卡点方法
│   ├── sound-design.md      # 声音设计方法与判例
│   ├── sfx-sourcing.md      # Freesound 搜索、下载、分析与署名
│   └── asset-pack.md        # VisionEngine 公共资源包 BGM 下载
├── demos/                   # 镜头卡的 Remotion 参考实现（同类别目录）
├── gallery/                 # 镜头索引（api/library.json）与样片拉取脚本
├── template/                # 可直接运行的完整成片模板
└── assets/
    ├── lib/                 # 可复制使用的 Remotion 组件
    ├── scripts/             # 页面采集 + Freesound CLI + BGM 下载
    ├── brand/               # 标志、字标与品牌规范
    └── audio/
        └── bgm/             # 5 首 BGM 备选（从资源包下载）
```

5 首 BGM 不提交到 git；用 `assets/scripts/fetch-pack-assets.py` 下载
（见 [asset-pack.md](skill/references/asset-pack.md)）。Demo 纹理、模板纹理和模板音效随技能包提供。

完整工作流和实现要求见 [SKILL.md](skill/SKILL.md)、[制作流水线](skill/references/pipeline.md) 与
[视觉验收准则](skill/references/aesthetic-rules.md)。

</details>

## 音频与素材

音效直接从 [Freesound](https://freesound.org) 按需下载到当前视频工程，共享本地音效库已移除。
[选材指南](skill/references/sfx-sourcing.md) 包含搜索、CC0 / CC BY 筛选、MP3 预览下载、测量与来源/署名清单。
CLI 使用 Python 标准库，下载与分析另需 FFmpeg，无需 API key。
钉帧和混音见 [sound-design.md](skill/references/sound-design.md)。模板保留历史固定音频供原样预览与回归验证，
为新产品制作时从 Freesound 选音。5 首 BGM 通过 VisionEngine 公共资源包
`video-shotcraft` 分发：需要 BGM 时运行 `assets/scripts/fetch-pack-assets.py download`；需要
`VEC_AI_API_KEY`（平台自动注入），脚本幂等。只有平台管理员通过 ve-admin「公共资源包」页更新内容。
模板纹理/音效与 demo 纹理随技能包提供。

模板内的产品截图为演示素材。对外发布成片前，请替换为你自己产品的截图，并确认其中的数据、客户信息和个人信息
是否需要脱敏。

## 许可

- 代码与文档：[Apache-2.0](LICENSE)。
- Freesound 音效：逐文件许可记在项目来源清单中，CC BY 署名需随发布保留。
- BGM：见 [ATTRIBUTION.md](skill/assets/audio/ATTRIBUTION.md)；模板历史音频见 [模板来源记录](skill/template/public/audio/ATTRIBUTION.md)。
  5 首 BGM 通过 VisionEngine 公共资源包分发，模板纹理/音效随技能包提供；这些媒体**不**受代码的 Apache-2.0 覆盖。
  其中 `bgm-tech-house.mp3`（资源包）、`keyboard.mp3`、`riser-cine.mp3`、`sparkle.mp3`、`whoosh-big.mp3`、`pop.mp3`
  （随包模板 SFX）来源待复核，再分发前请先确认。
- [Remotion](https://www.remotion.dev/) 有自己的[许可协议](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md)：
  个人与小团队免费，公司可能需要付费许可。

## 致谢

本库中许多镜头配方源自对优秀官方产品宣传片动效语言的研究学习，包括 **ClickUp、Perplexity、Slack、Notion、
Figma、Framer、Bear、Raycast、Pitch、Miro、Superhuman、Loom** 等产品的宣传片。镜头卡记录的是从零重新实现的
动效技法（时序、缓动、编排），仓库中不包含上述影片的任何素材、画面或品牌资产。所有商标归各自所有者所有，
上述公司与本项目无关联，亦未对本项目背书。

Freesound 音效搜索与选材流程受到 **[vibe-motion/sound](https://github.com/vibe-motion/sound)** 的启发。
感谢作者分享结合声源描述、时长、下载量、评分人数与许可证筛选音效的方法。
Video Shotcraft 的搜索与下载 CLI 为独立实现。

也感谢 **[Remotion](https://www.remotion.dev/)**——驱动本库全部 demo 与模板的 React 视频框架；
**[Freesound](https://freesound.org)** 与音效贡献者；
**[Mixkit](https://mixkit.co/)** 提供的 BGM 与模板历史音频；游戏手感与动画社区的公开方法论，
多张镜头卡受其启发；以及 **Claude Code**——本库自身的构建、迭代与验收都由它完成，用的正是这个 skill 教的工作流。
