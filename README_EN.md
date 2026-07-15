# Viral Storyboard Omni

[中文](./README.md) · [English](./README_EN.md)

[![Validate](https://github.com/peipeijiang/viral-storyboard-omni/actions/workflows/validate.yml/badge.svg)](https://github.com/peipeijiang/viral-storyboard-omni/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/)

A self-contained Codex Skill that analyzes a local viral short video, extracts its transferable creative mechanism, builds a new six-frame generation storyboard, compiles director-grade shot contracts and continuity constraints, previews or submits an `omni_flash-10s` request, and evaluates the result with technical and visual QA.

The workflow recreates the attention mechanism, causal structure, emotional curve, and pacing principle—not the source identities, setting, or exact compositions. **Source-analysis frames are evidence only and are never submitted as generation references.**

## Pipeline

```mermaid
flowchart LR
    A["Local reference video"] --> B["Semantic keyframes + local ASR"]
    B --> C["Viral DNA"]
    C --> D["Original creative plan"]
    D --> E["Six original 9:16 frames"]
    E --> F["Generation storyboard"]
    F --> G["Shot contracts + continuity ledger"]
    G --> H["Omni Flash 10s preview / submit"]
    H --> I["Technical + visual QA"]
    I --> J["Single-variable retake"]
```

## Core capabilities

| Capability | Purpose | Main artifacts |
|---|---|---|
| Semantic video analysis | Select six narrative moments using motion, novelty, and semantic roles instead of fixed-interval screenshots | `source-analysis.json`, source board |
| Local speech recognition | Run `whisper.cpp` locally to recover dialogue and timing cues without uploading the video to an ASR service | `transcript.json` |
| Viral DNA extraction | Separate the hook, conflict, escalation, payoff, loop, rhythm, and preserve/mutate boundary | `viral-dna.json` |
| Original story redesign | Change characters, setting, props, actions, dialogue, and composition while retaining the abstract mechanism | `creative-plan.json` |
| New six-frame storyboard | Assemble six original vertical images and reject any source frame through perceptual fingerprints | `variant-01.png`, three references |
| Shot contracts and continuity | Define camera, blocking, visible state transitions, anchors, audio, acceptance criteria, and cross-shot state | `architecture.json` |
| Safe preview and submission | Compile a fixed 9:16, 10-second, three-reference `omni_flash-10s` request; preview by default | prompts, project state, MP4 |
| Visual QA and retakes | Score technical validity, story completion, continuity, physics, leakage, readability, and originality | QA, assessment, retake plan |

## Installation

```bash
git clone https://github.com/peipeijiang/viral-storyboard-omni.git /tmp/viral-storyboard-omni
cp -R /tmp/viral-storyboard-omni/viral-storyboard-omni ~/.codex/skills/
```

For Codex Switcher, copy to `~/.codex-switcher/skills/` instead. Reload the Codex Skill list after installation or updates.

Requirements are Python 3.10+, `ffmpeg`, `ffprobe`, and `curl`. Optional local ASR uses `whisper.cpp`:

```bash
brew install ffmpeg whisper-cpp
mkdir -p ~/.cache/whisper.cpp
curl -L https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-base.bin \
  -o ~/.cache/whisper.cpp/ggml-base.bin

export WHISPER_CPP_BIN="$(command -v whisper-cli)"
export WHISPER_CPP_MODEL="$HOME/.cache/whisper.cpp/ggml-base.bin"
```

`LK888_API_KEY` is required only for a paid render submission.

## Use with Codex

```text
Use $viral-storyboard-omni to analyze this local reference video, extract its viral DNA, design a completely new six-frame storyboard, and preview a 10-second Omni Flash request. Do not submit yet.
```

See the [complete Skill instructions](./viral-storyboard-omni/SKILL.md) for the authoritative agent workflow.

## CLI quick start

Run the commands from the Skill directory:

```bash
cd viral-storyboard-omni
```

### 1. Analyze the source

```bash
python scripts/build_storyboard.py /path/to/reference.mp4 \
  --output /path/to/run --start 0 --window 10 --asr auto
```

To require local ASR:

```bash
python scripts/build_storyboard.py /path/to/reference.mp4 \
  --output /path/to/run --asr required \
  --whisper-cli "$WHISPER_CPP_BIN" \
  --whisper-model "$WHISPER_CPP_MODEL"
```

Review the source board and transcript. They are analysis evidence only and must never become generation references.

### 2. Extract the mechanism and redesign the story

Follow the [Viral DNA schema](./viral-storyboard-omni/references/viral-dna-schema.md) to create:

- `viral-dna.json` for the core mechanism, beats, rhythm, preserve/mutate split, and originality rules;
- `creative-plan.json` for the new premise, setting, characters, props, actions, payoff, mechanism mapping, and similarity guard.

### 3. Build a new generation storyboard

Use an available image-generation service to create six original 9:16 images for Hook, Setup, Trigger, Escalation, Climax, and Payoff. Then assemble them:

```bash
python scripts/build_generation_board.py /path/to/run \
  frame-01.png frame-02.png frame-03.png \
  frame-04.png frame-05.png frame-06.png
```

The script checks source-frame fingerprints and writes the storyboard, Hook, Payoff, and the ordered three-reference manifest. Regenerate inconsistent identities, wardrobe, spaces, props, camera axes, or action states before continuing.

### 4. Write contracts and compile

Create `architecture.json` using the [PostPlus method](./viral-storyboard-omni/references/postplus-method.md) and [architecture schema](./viral-storyboard-omni/references/architecture-schema.md). Six contiguous contracts must cover exactly 0–10 seconds, and every action end state must agree with the next action start state.

```bash
python scripts/compile_package.py /path/to/run/architecture.json \
  --run-dir /path/to/run
```

### 5. Preview or submit

Preview locally without uploading or spending:

```bash
python scripts/submit_omni.py /path/to/run --env-file /path/to/.env
```

Add `--submit` only after explicit paid-generation authorization:

```bash
python scripts/submit_omni.py /path/to/run \
  --env-file /path/to/.env --submit
```

If polling is interrupted, resume the existing task with `--resume-task TASK_ID`; never create a duplicate paid request.

### 6. QA and retake

Generate deterministic technical evidence and a contact sheet:

```bash
python scripts/qa_video.py /path/to/run/videos/variant-01.mp4 \
  --run-dir /path/to/run --output-dir /path/to/run/qa
```

Create `qa/visual-assessment.json` using the [visual QA schema](./viral-storyboard-omni/references/visual-qa-schema.md), then validate it in strict mode:

```bash
python scripts/qa_video.py /path/to/run/videos/variant-01.mp4 \
  --run-dir /path/to/run --output-dir /path/to/run/qa \
  --visual-assessment /path/to/run/qa/visual-assessment.json --strict
```

If QA fails, produce a single-variable retake plan. This does not authorize another paid request:

```bash
python scripts/plan_retake.py /path/to/run/qa/qa.json \
  --architecture /path/to/run/architecture.json \
  --output /path/to/run/retake-plan.json
```

## Reference contract

| Order | Reference | Controls |
|---|---|---|
| Image 1 | Storyboard | Shot order, action progression, composition, and pacing |
| Image 2 | Hook | Opening identity, environment, camera side, and object placement |
| Image 3 | Payoff | Final transformation, reaction, proof, and loop transition |

All three images come from the newly generated board. Source frames, captions, logos, watermarks, platform UI, and the storyboard grid must not appear in the final video.

## Safety and cost controls

- Preview is the default; `--submit` is the only paid-request switch.
- Keep API keys in environment variables or user-only (`chmod 600`) env files, never in Git.
- Temporary reference uploads are public-by-link; do not process confidential media.
- A paid create request is never retried automatically. Reuse the task ID to resume polling.
- Confirm the right to analyze and transform the source, and avoid protected identities, trademarks, or distinctive visual assets.

## Project layout

```text
.
├── README.md
├── README_EN.md
├── LICENSE
├── tests/
└── viral-storyboard-omni/
    ├── SKILL.md
    ├── scripts/
    └── references/
```

## Tests

```bash
python -m py_compile viral-storyboard-omni/scripts/*.py
```

The repository still contains early v1 unit-test fixtures. They should not be treated as the v2 acceptance suite until their interfaces are migrated.

## Method influences

This project draws on the video-understanding and workflow ideas in [Claude Video](https://github.com/bradautomates/claude-video), the directing, continuity, and retake concepts in [Seedance 2.0](https://github.com/Emily2040/seedance-2.0), and a PostPlus-inspired six-panel/reference-role method. This repository is an independent implementation and has no runtime dependency on those repositories or any other Skill.

## License

[MIT](./LICENSE)
