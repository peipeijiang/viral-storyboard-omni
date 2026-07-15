---
name: viral-storyboard-omni
description: Analyze a local viral reference video with semantic keyframes and optional local whisper.cpp ASR, extract its viral DNA, create an original six-frame generation storyboard, compile director-grade shot contracts and continuity locks, submit an LK888 omni_flash-10s render, and run evidence-based visual QA with single-variable retakes. Use for viral short-video recreation, core-idea adaptation, six-panel storyboards, Omni Flash 10-second generation, batch creative variation, or QA/retry workflows without depending on other skills.
---

# Viral Storyboard Omni

Turn one local reference video into an original, validated 10-second vertical video. Preserve the abstract attention mechanism, not source identities or exact compositions. Use only this folder's scripts and references; do not invoke or copy code from other skills.

## Requirements and safety

- Require Python 3.10+, `ffmpeg`, `ffprobe`, and `curl`.
- Use local `whisper.cpp` when `WHISPER_CPP_BIN` and `WHISPER_CPP_MODEL` are configured. Allow analysis without ASR only when speech is irrelevant or unavailable.
- Require `LK888_API_KEY` only for paid submission.
- Confirm that the user owns or may transform the source media.
- Treat temporary uploads as public-by-link. Never upload confidential frames.
- Keep API keys only in environment variables or permission-restricted env files.

## 1. Analyze the source video

Run:

```bash
python scripts/build_storyboard.py VIDEO --output RUN_DIR --start 0 --window 10 --asr auto
```

For mandatory local ASR:

```bash
python scripts/build_storyboard.py VIDEO --output RUN_DIR --asr required \
  --whisper-cli /path/to/whisper-cli --whisper-model /path/to/model.bin
```

The script samples candidates, computes grayscale motion and novelty, selects six semantic roles, and writes:

- `analysis_images/source-board.png`;
- `analysis/keyframes/frame-01.jpg` through `frame-06.jpg`;
- `source-analysis.json`;
- `transcript.json`.

Inspect the analysis board and transcript. These source frames are evidence only. Never use them as generation references.

## 2. Extract viral DNA and design a new story shell

Read [references/viral-dna-schema.md](references/viral-dna-schema.md). Write in English:

- `RUN_DIR/viral-dna.json` — Hook, conflict, escalation, payoff, loop, rhythm, core mechanism, preserve/mutate split, and originality rules.
- `RUN_DIR/creative-plan.json` — New premise, setting, characters, props, payoff, mechanism mapping, and similarity guard.

Preserve causal structure, attention mechanism, emotional curve, and timing principle. Change identities, setting, props, specific actions, composition, dialogue, and protected elements. Do not merely rename source elements while retaining the same images.

## 3. Generate and assemble a new six-frame board

Generate six separate 9:16 images from `creative-plan.json`, one for each function:

1. Hook
2. Setup
3. Trigger
4. Escalation
5. Climax
6. Payoff

Keep entity design, wardrobe, environment, camera side, prop appearance, and spatial relationships consistent. Then run:

```bash
python scripts/build_generation_board.py RUN_DIR FRAME_1 FRAME_2 FRAME_3 FRAME_4 FRAME_5 FRAME_6
```

The script rejects known source-analysis frames and writes:

- `generated_images/variant-01.png`;
- `generation_frames/frame-01.jpg` through `frame-06.jpg`;
- `images/hook-frame.jpg`;
- `images/payoff-frame.jpg`;
- `reference-manifest.json` with explicit Storyboard, Hook, and Payoff roles.

Inspect the board before continuing. Reject inconsistent identities, room, lighting, object shape/count, camera axis, or action state.

## 4. Write director-grade shot contracts

Read [references/postplus-method.md](references/postplus-method.md) and [references/architecture-schema.md](references/architecture-schema.md). Write `RUN_DIR/architecture.json` in English with schema version 2.

Use exactly six contiguous contracts covering 0.0–10.0 seconds in this order: Hook, Setup, Trigger, Escalation, Climax, Payoff. Every contract must define intention, camera/lens, blocking, visible start/action/end state, anchors, audio, acceptance criteria, and local prohibitions.

Build a structured continuity ledger with stable entity IDs, immutable features, prop IDs/counts, spatial rules, and global locks. Ensure every action end state agrees with the next action start state.

## 5. Compile and validate

Run:

```bash
python scripts/compile_package.py RUN_DIR/architecture.json --run-dir RUN_DIR
```

The compiler validates Viral DNA, creative originality, reference roles, six shot contracts, continuity, timing, and files. It writes:

- `request-architecture.json`;
- `ugc_prompts.json`;
- `project-state.json`.

Fix every validation error. Do not bypass schema version, source-frame separation, reference order, 10-second duration, or 9:16 ratio.

## 6. Preview and submit

Preview without uploads or payment:

```bash
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env
```

Confirm `model=omni_flash-10s`, `aspect_ratio=9:16`, three new references, no source-analysis frames, and no instructions to render grids, captions, logos, UI, or watermarks.

Submit only after explicit paid-generation authorization:

```bash
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env --submit
```

The script checks balance, uploads references, creates one task without retrying the paid POST, polls, downloads the MP4, and updates project state. Resume interrupted polling with `--submit --resume-task TASK_ID`; do not create a duplicate task.

## 7. Run technical and multimodal visual QA

First generate deterministic evidence:

```bash
python scripts/qa_video.py RUN_DIR/videos/variant-01.mp4 \
  --run-dir RUN_DIR --output-dir RUN_DIR/qa
```

Inspect `qa/contact-sheet.jpg`, all `qa/evidence_frames`, the generation board, Hook, Payoff, and source-analysis board. Read [references/visual-qa-schema.md](references/visual-qa-schema.md), then write `qa/visual-assessment.json` with evidence-backed scores for:

- Hook;
- story completion;
- Payoff;
- continuity;
- physics;
- reference leakage;
- silent viral readability;
- originality relative to the source.

Validate the complete QA:

```bash
python scripts/qa_video.py RUN_DIR/videos/variant-01.mp4 \
  --run-dir RUN_DIR --output-dir RUN_DIR/qa \
  --visual-assessment RUN_DIR/qa/visual-assessment.json --strict
```

Do not claim visual success unless every rubric score is at least 4/5 and technical QA passes.

## 8. Create a single-variable retake

When QA fails, run:

```bash
python scripts/plan_retake.py RUN_DIR/qa/qa.json \
  --architecture RUN_DIR/architecture.json --output RUN_DIR/retake-plan.json
```

Modify only the one variable named in `retake-plan.json`; keep the creative plan, accepted visual elements, other shot contracts, and continuity locks unchanged. Recompile and preview. A retake plan does not authorize a paid resubmission; obtain explicit authorization again.

## Failure and provenance rules

- Stop on missing references, invalid contracts, malformed API responses, insufficient balance, safety failure, or failed provider task.
- Retry transient reads/uploads/status checks, but never automatically retry a paid create request.
- Preserve source analysis, transcript, Viral DNA, creative plan, generation frames, reference manifest, contracts, prompts, task state, QA evidence, assessment, and retake plan.
- Record exact task ID, provider state/error, refund evidence, result URL, local MP4 path, and balance delta.
