# Viral Storyboard Omni

> Turn a selected segment from a local viral reference video into a six-panel storyboard, a structured English prompt, and an optional 10-second vertical Omni Flash render.

[![Validate](https://github.com/peipeijiang/viral-storyboard-omni/actions/workflows/validate.yml/badge.svg)](https://github.com/peipeijiang/viral-storyboard-omni/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

**[English](#what-it-does)** · **[中文](#中文说明)**

Viral Storyboard Omni is a self-contained Codex Skill for reference-video recreation. It samples a chosen source window into a 3×2 keyframe board, compiles a manually authored PostPlus-inspired story architecture into an English `omni_flash-10s` request, submits through LK888 only after explicit authorization, and produces technical plus contact-sheet QA artifacts.

It does not depend on any other Skill.

## What it does

- Samples six ordered keyframes from a source window; the agent or user confirms that the window is narratively coherent.
- Builds three explicit references: Storyboard, Hook, and Payoff.
- Enforces six contiguous beats covering exactly 10 seconds.
- Compiles a single English prompt with continuity, audio, safety, and drift controls.
- Keeps paid submission opt-in and records balance, task ID, references, status, and estimated balance delta.
- Verifies 720×1280 H.264 output, audio presence, and duration; the generated ten-frame sheet still requires visual review.

```mermaid
flowchart LR
    A[Reference video] --> B[Six keyframes]
    B --> C[3x2 storyboard]
    C --> D[Story architecture]
    D --> E[English Omni prompt]
    E --> F{Explicit submit?}
    F -- No --> G[Local request preview]
    F -- Yes --> H[LK888 omni_flash-10s]
    H --> I[10s vertical MP4]
    I --> J[Technical and visual QA]
```

## Install

```bash
git clone https://github.com/peipeijiang/viral-storyboard-omni.git
cp -R viral-storyboard-omni/viral-storyboard-omni ~/.codex/skills/
```

Requirements: Python 3.10+, FFmpeg (`ffmpeg` and `ffprobe`), and `curl`. Set `LK888_API_KEY` only when submitting a paid render.

## Use with Codex

Install the Skill, restart or reload Codex if it is already running, then ask:

```text
Use $viral-storyboard-omni to turn this reference video into a six-panel storyboard and preview a 10-second Omni Flash request. Do not submit yet.
```

## Quick start

Build the reference chain:

```bash
python ~/.codex/skills/viral-storyboard-omni/scripts/build_storyboard.py \
  reference.mp4 --output runs/demo --start 0 --window 10
```

The default sample positions are 5%, 18%, 32%, 50%, 70%, and 95% of the selected window. Frames are center-cropped to 360×640; use `--times` or choose another window if the first/last samples are not the best hook/payoff or if center cropping loses important content.

Inspect `runs/demo/generated_images/variant-01.png`, then create `runs/demo/architecture.json` using the bundled schema and compile it:

```bash
python ~/.codex/skills/viral-storyboard-omni/scripts/compile_package.py \
  runs/demo/architecture.json --run-dir runs/demo
```

Preview without uploading or spending:

```bash
python ~/.codex/skills/viral-storyboard-omni/scripts/submit_omni.py runs/demo
```

Submit one paid `omni_flash-10s` job only after approval:

```bash
export LK888_API_KEY="YOUR_KEY"
python ~/.codex/skills/viral-storyboard-omni/scripts/submit_omni.py \
  runs/demo --submit
```

References are uploaded to Litterbox as public-by-link files with a requested one-hour lifetime before LK888 submission. Do not use private or confidential frames.

If polling is interrupted or times out, resume the existing task instead of creating another paid request:

```bash
python ~/.codex/skills/viral-storyboard-omni/scripts/submit_omni.py \
  runs/demo --submit --resume-task TASK_ID
```

QA the downloaded video:

```bash
python ~/.codex/skills/viral-storyboard-omni/scripts/qa_video.py \
  runs/demo/videos/variant-01.mp4 --output-dir runs/demo/qa --strict
```

## Reference contract

| Image | Role | Controls |
|---|---|---|
| Image 1 | Storyboard | Shot order, composition, action progression, pacing |
| Image 2 | Hook | Opening person, scene, camera side, object placement |
| Image 3 | Payoff | Final transformation, reaction, proof, loop frame |

The prompt explicitly forbids rendering the storyboard grid, panel numbers, captions, platform UI, logos, and watermarks.

## Safety and cost controls

- Dry run is the default; `--submit` is required for a paid task.
- API keys stay in environment variables or env files restricted to the current user (`chmod 600`).
- Temporary reference uploads use Litterbox with a requested one-hour lifetime and remain public-by-link during that period.
- The paid create POST is never automatically retried; unfinished task IDs must be resumed explicitly.
- Confirm rights to transform the source media and use non-exploitative references.

## Test

```bash
python -m py_compile viral-storyboard-omni/scripts/*.py
python -m unittest discover -s tests -v
```

## 中文说明

Viral Storyboard Omni 是一个完全独立的 Codex Skill，用于把本地爆款参考视频转成：六格关键帧故事板、PostPlus 风格故事架构、英文 10 秒视频提示词，以及 LK888 `omni_flash-10s` 竖屏成片。

核心流程：

1. 从用户或 Agent 选定的同一段微剧情中按固定比例抽取六张关键帧，并人工确认连贯性。
2. 生成“故事板 + 开场锁定帧 + 结尾锁定帧”三张参考图。
3. 编译严格覆盖 0–10 秒的六段英文故事板提示词。
4. 默认只生成提交预览；明确添加 `--submit` 才会产生付费任务。
5. 下载视频后自动检查 720×1280、H.264、音轨和时长，再人工查看十帧质检图。

运行依赖只有 Python、FFmpeg、curl 和提交时需要的 `LK888_API_KEY`，不依赖 `short-video-replicator`、`seedance-viral-forge`、`product-ugc-pipeline` 或其他 Skill。

## License

[MIT](LICENSE)
