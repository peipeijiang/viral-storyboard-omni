---
name: viral-storyboard-omni
description: "Analyze and recreate a local short-form video in one of two explicit modes: creative adaptation that extracts generalized Viral DNA and builds a new visual shell, or faithful replication that reconstructs every source segment with binding keyframes and only user-authorized changes. Uses mandatory local Whisper transcription, six-frame storyboard references, director-grade shot contracts, consistency and forbidden constraints, Omni Flash 10-second compilation/submission, mode-specific visual QA, and root-cause revision planning. Use for viral-video analysis, creative remakes, faithful video replication, six-panel storyboards, prompt reconstruction, Omni Flash generation, or replication QA."
---

# Viral Storyboard Omni

Convert a rights-cleared reference video into either an original mechanism-level adaptation or a source-aligned faithful reconstruction. Do not start source analysis until the mode gate is resolved.

## 0. Mandatory mode gate

If the user has not explicitly selected a mode, pause and ask exactly this decision before analyzing or generating:

> Which mode should I use?
> 1. **Creative adaptation** — extract the source's abstract attention/retention mechanism, then replace identities, setting, props, exact composition, dialogue, and protected elements with a new creative shell.
> 2. **Faithful replication** — reconstruct the source shot order, timing, framing, camera movement, blocking, actions, object relationships, lighting, edit rhythm, and speech timing as closely as the model permits; change only elements you explicitly authorize.

Also confirm that the user owns or may analyze and transform/reproduce the source. Record one canonical mode token throughout the run:

- `creative_adaptation`
- `faithful_replication`

Never silently infer the mode. Do not mix creative and faithful policies inside one run.

## Requirements and safety

- Require Python 3.10+, `ffmpeg`, `ffprobe`, and `curl`.
- Require completed local Whisper ASR for every run, including videos believed to be silent. The script may auto-discover `whisper-cli` and a local ggml model, but it must never skip ASR or download a model from the network.
- Require `LK888_API_KEY` only for paid submission.
- Treat temporary uploads as public-by-link. Never upload confidential frames.
- Keep API keys only in environment variables or permission-restricted env files.
- Use the integrated storyboard and prompt principles in [references/integrated-storyboard-prompt-method.md](references/integrated-storyboard-prompt-method.md).

## 1. Analyze the source with mandatory Whisper

After the user selects the mode and confirms rights, run:

```bash
python scripts/build_storyboard.py VIDEO --output RUN_DIR \
  --mode MODE --confirm-source-rights --start 0 --window 10
```

Optionally supply explicit local ASR paths:

```bash
python scripts/build_storyboard.py VIDEO --output RUN_DIR \
  --mode MODE --confirm-source-rights \
  --whisper-cli /path/to/whisper-cli --whisper-model /path/to/ggml-model.bin
```

Successful analysis always writes schema v3 artifacts:

- `analysis_images/source-board.png`;
- `analysis/keyframes/frame-01.jpg` through `frame-06.jpg`;
- `source-analysis.json`;
- `transcript.json` with `status=complete` and `required=true`.

Stop if local Whisper fails. Inspect the source board together with the complete transcript; neither replaces the other.

## 2. Describe every source segment

Read [references/source-segments-schema.md](references/source-segments-schema.md). Inspect the video, representative frames, cut/action boundaries, and Whisper timestamps. Write `RUN_DIR/source-segments.json` for faithful mode; writing it for creative mode is recommended as analysis evidence.

Describe every meaningful source segment, not only six storyboard panels. For each segment record:

- exact start/end and function;
- visual content and framing/composition;
- camera/lens/movement;
- subject action, hand/pose/gaze/blocking;
- product/prop relationship and object trajectory;
- lighting/color and environment anchors;
- edit rhythm and transition;
- sound/music plus exact transcript line and timing;
- emotional state and production purpose;
- start/end state;
- `must_keep`, user-authorized `may_change`, and `forbidden_changes`.

Before abstracting the mechanism, perform a frame-by-frame **state-transition audit**:

- inspect the literal first frames separately from later representative sampling;
- identify whether the opening is a result preview, process start, contradiction, empty state, or another state;
- record every intentional reset/cut and its exact timing;
- represent each segment's visible entity/part set as `state_before → additions/removals → state_after`;
- maintain a component-event ledger with a stable component ID, first-visible time, one installation interval, persistence requirement, and total installation count;
- test whether progression is additive, subtractive, reversible, cyclical, alternating, or discontinuous;
- for additive assembly, require `state_after ⊃ state_before` after any explicitly identified opening reset, and flag every disappearing, replaced, hidden, or mutated installed part;
- also require every physical component's `installation_count == 1`. A component descending or locking into place twice is a failure even when the visible state never becomes simpler;
- resolve semantically overlapping labels before prompting. If “front frame,” “window frame,” “glazing,” and “final facade” visually describe one physical module, consolidate them into one stable component ID and one installation event.

Do not summarize an additive falling-parts build merely as “floating self-assembly.” Preserve entry direction, initial visibility, permanence of installed parts, reset behavior, and whether the completed result appears before the process.

Make the segment table contiguous over 0.0–10.0 seconds in faithful mode. A six-frame board is a compact visual reference, not a substitute for the full segment descriptions.

## 3. Extract generalized Viral DNA

Read [references/viral-dna-schema.md](references/viral-dna-schema.md). Write `RUN_DIR/viral-dna.json` in both modes.

Do not force every video into Hook → Conflict → Escalation → Payoff → Loop. Instead classify the video archetype and extract this adaptable attention-mechanism profile:

- `entry_signal` — first stop-scroll stimulus; equivalent to a hook only when appropriate;
- `viewer_contract` — the promise, question, utility, emotion, or sensory expectation;
- `progression_engine` — narrative, procedural, cumulative, comparative, rhythmic, episodic, or flat progression;
- `value_delivery` — reveal, proof, instruction, transformation, emotion, spectacle, ambience, CTA, or distributed value;
- `temporal_pattern` — cadence, density, pauses, cut rhythm, and intensity curve;
- `closure_strategy` — payoff, loop, summary, CTA, open end, or intentionally none;
- `core_mechanism` — the abstract causal reason attention is retained;
- `retention_devices` and timestamped evidence.

Represent `tension` and `escalation` as optional mechanisms with `present: true|false`; explain them when present and justify their absence when not. Keep the familiar Hook/Conflict/Escalation/Payoff/Loop mapping only as an optional human-readable `legacy_mapping`.

In creative mode, also write `RUN_DIR/creative-plan.json` using the schema in the same reference. Preserve only the abstract mechanism and timing principle; create a substantially new visual and narrative shell.

In faithful mode, Viral DNA is descriptive evidence. It must not authorize creative mutation.

## 4. Build the generation storyboard

The storyboard normally contains six representative 9:16 visual anchors in chronological order. For a user-requested multi-product sequential build, use a 3×3 nine-panel board when six anchors would collapse distinct start/completion states or obscure unique installation events. The panel count does not force the same number of shots or narrative functions.

Choose the storyboard construction path from the available evidence:

- **Existing product/reference frames available:** select six product-native frames and assemble them into the 3×2 board. Do not regenerate accurate product imagery merely to make a storyboard. This is the preferred path for reference-capable video models because it avoids an extra product-drift stage.
- **A genuinely new visual story must be invented:** follow the PostPlus-style contract to generate one complete 3×2 storyboard image, or one 3×3 image for an approved multi-product sequential build, in a single image-generation task; then split it into independent panels for panel-level identity, geometry, state-chain, and composition QA before submission. Do not issue separate generation tasks for every panel unless the full-board attempt cannot maintain readable panels.

In either path, the submitted storyboard is one composite reference, while the independent panels remain auditable generation anchors. Never treat a storyboard grid as a literal continuous video frame.

### Creative adaptation

Generate six new frames, or nine for an approved multi-product sequential build, from `creative-plan.json`. Maintain entity design, wardrobe, environment, camera side, product geometry, prop count, and state chaining. Then run:

```bash
python scripts/build_generation_board.py RUN_DIR \
  FRAME_1 FRAME_2 FRAME_3 FRAME_4 FRAME_5 FRAME_6 \
  --mode creative_adaptation
```

The script rejects source keyframes and perceptually copied source frames.

### Faithful replication

Use the six extracted source keyframes directly as the binding storyboard anchors unless the user supplies better source-aligned frames:

```bash
python scripts/build_generation_board.py RUN_DIR --mode faithful_replication
```

This mode deliberately permits rights-confirmed source frames. The reference manifest classifies every reference as `binding`, `inspiration-only`, or `excluded` and records `must_control`, `may_learn`, `must_not_copy`, and `must_not_render` responsibilities.

Both paths write:

- `generated_images/variant-01.png`;
- `generation_frames/frame-01.jpg` through `frame-06.jpg`;
- `images/entry-frame.jpg` and `images/closure-frame.jpg`;
- `reference-manifest.json`.

Inspect the board before directing. Reject inconsistent identity, product geometry, room, lighting, object count, camera axis, action state, or unauthorized changes.

For assembly videos, additionally reject a board when two panels imply two installation events for the same physical component. Track `new_this_panel` separately from `already_installed`; each stable component ID may appear in `new_this_panel` exactly once across the board.

## 5. Write the director contract

Read [references/architecture-schema.md](references/architecture-schema.md) and [references/integrated-storyboard-prompt-method.md](references/integrated-storyboard-prompt-method.md). Write `RUN_DIR/architecture.json` in English with schema version 3 and the selected mode.

Use 1–12 contiguous shot contracts covering exactly 0.0–10.0 seconds. Use one contract per source-aligned shot/action unit; do not invent dramatic labels. Each shot must define:

- source segment IDs and functional purpose;
- camera size/angle/movement/lens;
- blocking and visible start/action/end state;
- effects, rhythm, and transition;
- environment/product/prop anchors;
- audio cue and exact spoken words/timing when present;
- `must_keep`, `may_change`, acceptance criteria, and local `forbidden` terms.

Build a continuity ledger with stable entity IDs, immutable identity/wardrobe features, product geometry, prop IDs/counts, spatial rules, and global locks. Chain every end state to the next start state.

For cumulative assembly, include a component-event ledger in the director contract or explicit shot actions. `already_installed` components stay visible and never descend again; `new_this_shot` contains only components whose unique installation occurs in that shot. Every component ID belongs to exactly one `new_this_shot` set. Visually overlapping subassemblies must be clearly distinguished or merged into one installation module.

A completed product may translate, rotate, or change apparent scale as one rigid aggregate for staging, provided every internal relative transform remains locked and the motion is explicitly classified as `whole-product movement`, not installation. It must not create a second descent, snap, assembly, morph, or lock event for any component ID. When several products build sequentially, the active product may face front in a close foreground position, completed products may retreat intact into staggered depth, and a final camera pull-back may reveal the group after all installation events are complete.

For faithful replication, `authorized_mutations` is the sole allowlist for changes. Everything else evidenced in `source-segments.json` is binding.

## 6. Compile and inspect the prompt

Run:

```bash
python scripts/compile_package.py RUN_DIR/architecture.json --run-dir RUN_DIR
```

The compiler checks mode consistency, rights confirmation, mandatory Whisper completion, generalized Viral DNA, full source segments for faithful mode, creative originality for creative mode, reference roles, source-frame policy, timing, state chains, continuity, and all files.

It compiles the prompt in this order:

1. technical specification and selected mode;
2. reference classification and responsibilities;
3. attention mechanism;
4. timecoded shot contracts with action/camera/effects/rhythm/transition;
5. explicit `KEEP CONSISTENT THROUGHOUT` block;
6. native audio and speech contract;
7. explicit global and shot-local `FORBIDDEN` blocks.

The compiler writes `request-architecture.json`, `ugc_prompts.json`, and `project-state.json`. Fix validation errors instead of bypassing schema, ASR, rights, duration, ratio, reference, or mode gates.

## 7. Preview and paid submission

Preview without upload or payment:

```bash
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env
```

Verify `model=omni_flash-10s`, `aspect_ratio=9:16`, the selected workflow mode, all three references, and the compiled consistency/forbidden constraints.

Submit only after explicit paid-generation authorization:

```bash
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env --submit
```

If the provider returns an evidenced one-reference channel limit, preserve the complete local three-reference contract but, only after fresh explicit paid-generation authorization, submit the composite storyboard alone:

```bash
python scripts/submit_omni.py RUN_DIR --env-file /path/to/.env --submit \
  --reference-mode storyboard-only
```

The storyboard-only fallback is permitted only when the board itself contains binding opening and closing panels. Record the provider error that justified the fallback; never silently reduce references.

Never automatically retry a paid create request. Resume interrupted polling with `--submit --resume-task TASK_ID`.

## 8. Mode-specific technical and multimodal QA

Generate evidence:

```bash
python scripts/qa_video.py RUN_DIR/videos/variant-01.mp4 \
  --run-dir RUN_DIR --output-dir RUN_DIR/qa
```

Read [references/visual-qa-schema.md](references/visual-qa-schema.md), inspect all evidence frames and source/generation references, then write `qa/visual-assessment.json`.

- Creative mode scores entry signal, mechanism delivery, value delivery, continuity, physics, reference leakage, silent readability, originality, and audio/dialogue.
- Faithful mode scores shot order, timing/rhythm, camera/framing, action/blocking, scene/object fidelity, dialogue/audio, identity/product continuity, unauthorized change, physics, and technical cleanliness.

Validate:

```bash
python scripts/qa_video.py RUN_DIR/videos/variant-01.mp4 \
  --run-dir RUN_DIR --output-dir RUN_DIR/qa \
  --visual-assessment RUN_DIR/qa/visual-assessment.json --strict
```

Do not claim success unless every rubric is at least 4/5 and technical QA passes.

For cumulative assembly, sample densely enough to audit both state monotonicity and installation-event uniqueness. Record every visible component entry. Fail `mechanism_delivery` and `continuity` if the same physical component enters, descends, snaps in, or is installed more than once—even if it never disappeared between installations.

## 9. Root-cause revision planning

Single-variable retakes are prohibited because visual failures are often coupled across prompts, references, shots, timing, and continuity. When QA fails, run:

```bash
python scripts/plan_revision.py RUN_DIR/qa/qa.json \
  --architecture RUN_DIR/architecture.json --output RUN_DIR/revision-plan.json
```

Fix every field required by the evidenced root cause while preserving unrelated accepted elements. Escalate through these scopes only as needed: prompt → reference contract → affected shots → storyboard/reference chain → source analysis/segmentation. A revision plan never authorizes paid resubmission.

## Failure and provenance rules

- Stop on unresolved mode, unconfirmed rights, incomplete local Whisper ASR, missing segment descriptions, invalid contracts, malformed API responses, insufficient balance, safety failure, or provider failure.
- Retry transient reads/uploads/status checks, but never automatically retry a paid create request.
- Preserve source analysis, transcript, source segments, Viral DNA, creative plan when applicable, generation frames, reference manifest, contracts, prompts, task state, QA evidence, assessment, and revision plan.
- Record task ID, provider state/error, refund evidence, result URL, local MP4 path, and balance delta.
