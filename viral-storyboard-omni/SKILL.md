---
name: viral-storyboard-omni
description: Convert a local viral reference video into a coherent six-panel keyframe storyboard, a PostPlus-inspired provider-agnostic story architecture, an English 10-second video prompt, and an LK888 omni_flash-10s render with QA. Use when Codex needs to recreate the core visual idea of a short video, build a storyboard directly from source frames, submit reference-to-video jobs to Omni Flash, or produce a validated vertical 10-second MP4 without relying on other skills.
---

# Viral Storyboard Omni

Turn one local reference video into a six-panel storyboard and a 10-second vertical `omni_flash-10s` result. Use only this folder's scripts and references; do not invoke or copy code from other skills.

## Requirements

- Require Python 3.10+, `ffmpeg`, `ffprobe`, and `curl`.
- Require `LK888_API_KEY` only for paid submission.
- Confirm that the user owns or may transform the source media. For private people or minors, require a legitimate, non-exploitative use and avoid identity-sensitive instructions.
- Treat temporary reference uploads as public-by-link for their short lifetime. Do not upload confidential frames.

## Workflow

### 1. Build a six-panel board

Run:

```bash
python scripts/build_storyboard.py VIDEO --output RUN_DIR --start 0 --window 10
```

The script creates:

- `generated_images/variant-01.png`: 3×2 storyboard, read left-to-right then top-to-bottom.
- `images/hook-frame.jpg`: Reference 2, opening lock.
- `images/payoff-frame.jpg`: Reference 3, payoff lock.
- `keyframes/frame-01.jpg` through `frame-06.jpg`.
- `source.json`: extraction provenance.

Use `--times a,b,c,d,e,f` when the automatic six positions miss the best action states. Times are offsets inside the selected window. Prefer one coherent micro-story; do not mix different people or rooms unless the creative explicitly requires it.

Inspect the board visually before continuing. Reject it if identity, room, product, or action continuity breaks across panels.

### 2. Write the story architecture

Read [references/postplus-method.md](references/postplus-method.md) and [references/architecture-schema.md](references/architecture-schema.md). Write `RUN_DIR/architecture.json` in English.

Encode:

- one `viewer_question`;
- one `opening_mechanism` visible in the first 1.5 seconds;
- exactly six contiguous beats covering 0.0–10.0 seconds;
- explicit roles for Storyboard, Hook, and Payoff references;
- reveal timing, visual grammar, continuity locks, native audio, safety, and forbidden drift.

Preserve the source's abstract creative mechanism, not logos, watermarks, exact captions, or unsupported product claims. For a visual-first source, keep dialogue short and let the physical payoff carry the clip.

### 3. Compile and validate the English prompt

Run:

```bash
python scripts/compile_package.py RUN_DIR/architecture.json --run-dir RUN_DIR
```

This deterministically writes `request-architecture.json` and `ugc_prompts.json`. Fix every validation error before submission. Never manually bypass missing reference files, non-contiguous timing, a duration other than 10 seconds, or an aspect ratio other than 9:16.

### 4. Preview the paid request

Run without `--submit`:

```bash
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env
```

The preview contains local reference paths, the exact model, prompt, and parameters. Confirm:

- `model=omni_flash-10s`;
- `aspect_ratio=9:16`;
- Image 1 is the board, Image 2 the hook, Image 3 the payoff;
- the prompt says never to render the grid itself;
- the prompt contains no platform UI, captions, logos, or watermarks.

### 5. Submit only with explicit authorization

After the user explicitly authorizes the paid generation, run:

```bash
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env --submit
```

The script queries balance, uploads references, submits one task, polls to a final state, downloads `videos/variant-01.mp4`, records the reference chain and reports before/after balance. Do not silently switch models or providers. If the task fails, report the exact task ID, state, provider error, and whether a refund is shown.

### 6. QA the render

Run:

```bash
python scripts/qa_video.py RUN_DIR/videos/variant-01.mp4 --output-dir RUN_DIR/qa --strict
```

Inspect `qa/contact-sheet.jpg` for:

- board order reflected as continuous motion, without showing the board;
- hook visible immediately;
- payoff visible before 10 seconds;
- stable person, room, wardrobe, object shape, and count;
- no grid, panel number, caption, UI, logo, or watermark residue.

Technical QA must pass 720×1280, H.264 video, an audio stream, and 9.5–10.5 seconds. Visual QA remains a human/agent judgment; do not claim it passed without viewing the contact sheet.

## Security and failure rules

- Store API keys only in environment variables or a permission-restricted env file. Never write keys into JSON, prompts, logs, README, or Git history.
- Keep `--submit` opt-in. A dry run must not upload frames or create a paid task.
- Stop on insufficient balance, missing references, malformed API responses, failed safety review, or a final failed task.
- Retry transient network calls, but do not automatically retry a paid failed generation unless the provider confirms a refund and the user authorizes one retry.
- Keep all output provenance: local references, temporary URLs, task ID, model parameters, final status, result URL, and local MP4 path.

## References

- Read [references/postplus-method.md](references/postplus-method.md) before authoring a new architecture.
- Read [references/architecture-schema.md](references/architecture-schema.md) for the exact input contract.
- Read [references/lk888-api.md](references/lk888-api.md) only when debugging provider behavior.
