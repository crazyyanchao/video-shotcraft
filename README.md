<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="skill/assets/brand/logo-mark-reverse.svg">
  <source media="(prefers-color-scheme: light)" srcset="skill/assets/brand/logo-mark.svg">
  <img alt="video-shotcraft logo" src="skill/assets/brand/logo-mark.svg" width="96" height="96">
</picture>

# video-shotcraft

**English** | [中文](README_CN.md)

[![Gallery](https://img.shields.io/badge/Gallery-live%20previews-d3923c)](https://vincentwei1021.github.io/video-shotcraft/)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-skill-d97757)](skill/SKILL.md)
[![Codex](https://img.shields.io/badge/Codex-skill-10a37f)](skill/SKILL.md)

[**▶ Browse all 150 shots in the Gallery**](https://vincentwei1021.github.io/video-shotcraft/)

</div>

## What it does

Tell Claude Code or Codex "make a promo for my product". The agent captures your real pages, picks shots
from a library of tuned motion recipes, storyboards the film, animates it with
[Remotion](https://www.remotion.dev/), cuts it to the beat, adds sound design, checks every frame and hands you
a finished MP4 plus the Remotion project it came from — so every frame stays editable in code.

It is not a video generator. Every frame is drawn by code from your own screenshots and copy, so the result is
sharp, on-brand and fully editable.

## Install

Built and tuned for Claude Code and Codex. The simplest way is to hand your agent the link:

```text
Install this skill for me: https://github.com/Vincentwei1021/video-shotcraft
```

Or with the [skills](https://skills.sh/) CLI:

```bash
npx skills add Vincentwei1021/video-shotcraft
```

Or by hand:

```bash
git clone https://github.com/Vincentwei1021/video-shotcraft.git
cd video-shotcraft/skill
ln -s "$(pwd)" ~/.claude/skills/video-shotcraft   # Claude Code
ln -s "$(pwd)" ~/.codex/skills/video-shotcraft    # Codex
```

In mainland China, clone from the AtomGit mirror if GitHub is slow:
`git clone https://atomgit.com/VincentWei/video-shotcraft.git`.

### Fetch the BGM

The skill ships with its page textures, template SFX and brand SVGs. Only the
**5 BGM options (each larger than 3MB)** are distributed through the
**VisionEngine public resource pack `video-shotcraft`**. When you need BGM, fetch
them (the script is idempotent and uses the VisionEngine resources MCP):

```bash
export VEC_AI_API_KEY=sk-or-v1-...   # auto-injected in VECONLINE / VECSKILL
cd ~/.claude/skills/video-shotcraft   # or ~/.codex/skills/video-shotcraft
python3 assets/scripts/fetch-pack-assets.py download
```

No other key is needed; resource pack reads are not billed. See the
[asset pack reference](skill/references/asset-pack.md) for `list` / `verify`,
path layout and troubleshooting. Your own product screenshots are still captured
per the production pipeline, not downloaded from this pack.

> This `slim/production-only` branch (fork: `crazyyanchao/video-shotcraft`) ships
> without the 5 BGM tracks (textures and template SFX are bundled); install from
> that fork/branch or copy `skill/` directly. The upstream
> `Vincentwei1021/video-shotcraft` still bundles all media.

## Use

Just describe the film. No command needed.

| Say | What happens |
|---|---|
| `Use video-shotcraft to make a promo for my product.` | The agent introduces the Ink Press template and asks whether to use it, then captures your pages and builds the film |
| `Make a launch film for this repo with the Ink Press template.` | The fastest path: your screenshots, copy and logo dropped into a validated template |
| `Use the deck-deal-flyin and row-embed shot cards to present this feature.` | You pick the shots by name (copy names straight from the Gallery) |
| `Design a product close-up inspired by spotlight-hero-card.` | One shot, adapted to your product |

## Shot library

124 recipe cards in 10 categories, 150 shots in total. Search, filter and copy card names in the
[Gallery](https://vincentwei1021.github.io/video-shotcraft/).

| Category | Shots | Category | Shots |
|---|---|---|---|
| Opening & Brand | 11 | Camera | 13 |
| Transitions | 19 | Typography | 25 |
| UI Entrance | 22 | Interaction | 13 |
| Data | 9 | Light & Emphasis | 23 |
| Rhythm | 8 | Outro | 7 |

Each card lives in `references/shots/<category>/<card>.md`, with its Remotion implementation in
`demos/<category>/<card>/` (see [demos/README.md](skill/demos/README.md) for how to wire one into your project).

## What you get

| Output | Details |
|---|---|
| Final film | `MP4`, 1920×1080, 30 fps, h264, with music and sound design |
| Remotion project | The full source of your film: every shot is a React component you or the agent can change |
| Shot cards + demo source | 124 recipes with tuned TSX implementations you can copy into any Remotion project |
| Production method | Capture, visual direction, storyboarding, sound design, beat sync and final QA in [references/](skill/references/pipeline.md) |

Also in the box: reusable Remotion components (2.5D page camera, captions, flash cuts, digit rolls),
Freesound SFX search/download tools, and the page-capture script. The 5 BGM tracks (>3MB each)
live in the VisionEngine public resource pack and are fetched by
`assets/scripts/fetch-pack-assets.py`; template SFX and demo/template textures ship with the skill.

## Requirements

| Needs | For |
|---|---|
| Node.js and npm | Remotion rendering and the template |
| ffmpeg / ffprobe | Frame checks and final QA |
| [uv](https://docs.astral.sh/uv/) | Only for BGM beat analysis (runs a one-off Python script) |
| puppeteer | Only for page capture; the capture script installs it on demand |
| Python 3.9+ | BGM download script (standard library only) |
| `VEC_AI_API_KEY` | VisionEngine public resource pack URLs for BGM (auto-injected on the platform) |
| `ve-resources` or Node.js 18+ / npx | VisionEngine resources MCP server used by the download script |

Remotion downloads its own headless Chrome on first render. Tested on macOS; Linux works with the notes below.

<details>
<summary><b>Headless Linux / CI notes</b></summary>

Rendering on a headless Linux box (tested: 2 cores, Node 22) hits three walls:

1. **Concurrency cap.** `remotion still/render` fails with "Maximum for --concurrency is 2" on low-core
   machines. Pass `--concurrency=1`.
2. **Old headless removal.** Recent Chrome/Chromium dropped the old headless mode, so pointing Remotion at
   system Chromium fails to launch. Use a chrome-headless-shell binary instead of full Chrome.
3. **Blocked CDN.** If remotion.media is unreachable (common in mainland China), the automatic headless-shell
   download fails. Pass `--browser-executable=<path-to-local chrome-headless-shell>`.

With these three flags, frame renders from the bundled template work.

</details>

<details>
<summary><b>Repository structure</b></summary>

```text
video-shotcraft/
├── SKILL.md                 # Agent entry point and core production rules
├── references/
│   ├── pipeline.md          # End-to-end production workflow
│   ├── guided-free-creation.md # Co-creation checkpoints
│   ├── shots/               # 124 shot recipe cards in 10 functional categories
│   ├── sequences/           # Reusable full-video structures and sequence patterns
│   ├── aesthetic-rules.md   # Visual QA criteria
│   ├── final-review.md      # Independent pre-delivery review checklist
│   ├── music-beat-sync.md   # BGM analysis and beat-sync methodology
│   ├── sound-design.md      # Sound-design guidance and examples
│   ├── sfx-sourcing.md      # Freesound search, download, analysis and credits
│   └── asset-pack.md        # VisionEngine public resource pack fetch for BGM
├── demos/                   # Remotion reference implementations (same categories)
├── gallery/                 # Shot index (api/library.json) + media fetch script
├── template/                # Runnable complete video template
└── assets/
    ├── lib/                 # Reusable Remotion components
    ├── scripts/             # Page capture + Freesound CLI + BGM download
    ├── brand/               # Logo, wordmark, brand rules
    └── audio/
        └── bgm/             # 5 BGM options (fetched from the resource pack)
```

The 5 BGM tracks are not committed to git; fetch them with
`assets/scripts/fetch-pack-assets.py` (see [asset-pack.md](skill/references/asset-pack.md)).
Demo textures, template textures and template SFX ship with the skill.

For the full workflow see [SKILL.md](skill/SKILL.md), the [production pipeline](skill/references/pipeline.md) and the
[visual QA criteria](skill/references/aesthetic-rules.md).

</details>

## Audio and assets

SFX come directly from [Freesound](https://freesound.org), downloaded into each video's project.
The shared SFX library has been removed. The [sourcing guide](skill/references/sfx-sourcing.md) covers search,
CC0 / CC BY filtering, MP3 preview downloads, measurements and source/credit manifests. The Python CLI
uses the standard library; downloading and analysis require FFmpeg. No API key is needed.
[Sound design](skill/references/sound-design.md) covers timing and mixing. The template retains its fixed
historical audio for playback and regression checks; new product videos source their SFX from Freesound.
The 5 BGM options are fetched from the **VisionEngine public resource
pack `video-shotcraft`** with `assets/scripts/fetch-pack-assets.py` (see
[asset-pack.md](skill/references/asset-pack.md)). Run `download` when you need BGM; the script needs
`VEC_AI_API_KEY` (auto-injected on the platform) and is idempotent. Only platform admins update the pack,
via the ve-admin resource-pack page. Template textures/SFX and demo textures ship with the skill.

Product screenshots bundled with the template are demonstration assets. Replace them with screenshots of your
product before publishing, and check whether any product, customer or personal data needs to be anonymized.

## License

- Code and docs: [Apache-2.0](LICENSE).
- Freesound audio: each file under its recorded license; retain the project manifest and publish required CC BY credits.
- BGM: see [ATTRIBUTION.md](skill/assets/audio/ATTRIBUTION.md). Historical template audio: see [template credits](skill/template/public/audio/ATTRIBUTION.md).
  The 5 BGM tracks are distributed via the VisionEngine public resource pack, and the template textures/SFX
  ship with the skill; none of these bundled media are **covered by the Apache-2.0 code license**. Some files
  are unverified: `bgm-tech-house.mp3` (pack), `keyboard.mp3`, `riser-cine.mp3`, `sparkle.mp3`,
  `whoosh-big.mp3`, `pop.mp3` (bundled template SFX) — review before redistribution.
- [Remotion](https://www.remotion.dev/) has its own
  [license](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md): free for individuals and small
  teams, companies may need a paid license.

## Acknowledgements

Many recipes were distilled by studying the motion language of outstanding official product films, including
promos from **ClickUp, Perplexity, Slack, Notion, Figma, Framer, Bear, Raycast, Pitch, Miro, Superhuman and
Loom**. The cards document techniques (timing, easing, choreography) re-implemented from scratch; no footage,
artwork or brand assets from these films are included. All trademarks belong to their owners, and none of these
companies are affiliated with or endorse this project.

The Freesound sourcing workflow was inspired by **[vibe-motion/sound](https://github.com/vibe-motion/sound)**.
Thanks to its authors for sharing the approach of selecting sounds by source descriptions, duration,
download counts, rating counts and licenses. Video Shotcraft's search/download CLI is independently implemented.

Thanks also to **[Remotion](https://www.remotion.dev/)**, which powers every demo and template here;
**[Freesound](https://freesound.org)** and its contributors for project SFX;
**[Mixkit](https://mixkit.co/)** for BGM and historical template audio; the game-feel
and animation communities whose published principles inform several cards; and **Claude Code**, with which this
library was built, iterated and QA'd using the same workflow the skill teaches.
