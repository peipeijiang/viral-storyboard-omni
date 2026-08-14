# Integrated Storyboard and Prompt Method

This local method distills applicable patterns from four installed skill collections so the workflow remains self-contained:

- `Codex-Skills/cinematic-storyboard-sheet`: timestamp, shot number, action, camera/lens/movement, lighting/color, optional dialogue, identity and costume continuity.
- `seedance-storyboard-skill`: gated story development, character/scene anchors, action-camera-effects-rhythm-transition per shot, and storyboard approval before video generation.
- `postplus-skills`: task-driven frame extraction, source shot tables, provider-agnostic request architecture, reference classification, binding strength, `mayLearn`/`mustNotCopy`, and prompt preflight QA.
- `AI-Prompts`: timestamped shot prompts, explicit reference role binding, technical specification first, character/scene anchors, start/end state chaining, and negative declarations.

## Storyboard method

1. Resolve creative versus faithful mode before analysis.
2. Run mandatory local Whisper and preserve its timestamped transcript.
3. Inspect the literal first frames at native cadence before representative sampling so a sub-second result preview, empty-state reset, or opening contradiction cannot be missed.
4. Segment by cuts, action states, camera changes, object-set changes, entry direction, or audio/speaker changes; never use uniform sampling as the only segmentation method.
5. Audit state transitions: result preview, reset, add, remove, replace, transform, or hold. For additive builds, verify that every post-reset state is a strict superset of the previous state and that installed parts remain permanent.
6. Describe all source segments using the full shot table.
7. Select six representative visual anchors that preserve the true opening state, any reset, progression states, value delivery, and closure. These roles are descriptive, not a forced dramatic arc.
8. If accurate product/reference frames already exist, use those product-native frames directly and assemble the 3×2 board; do not regenerate them.
9. If a new visual story is required, use one PostPlus-style full-board generation task for the complete 3×2 storyboard, then split the board into six independent panels for panel-level QA. Use six separate image-generation tasks only as a fallback when a full-board attempt cannot maintain panel integrity.
10. For cumulative assembly, assign stable component IDs and distinguish `already_installed` from `new_this_panel`. Each component may be new in one panel only. A later panel may preserve it but must never depict it descending or installing again. Merge overlapping labels such as front frame/final facade when they represent one physical module.
11. Faithful mode may directly use six rights-cleared source frames. Creative mode may use product-native frames as binding product references while excluding the source-video frames.
12. Approve the board and every split panel for identity, product geometry, scene, camera axis, lighting, object count, entry direction, state permanence, unique installation events, state chain, and authorized changes.

## Reference contract

Classify every image as:

- `binding` — output must follow its assigned visual facts;
- `inspiration-only` — learn only explicitly named abstractions;
- `excluded` — may inform analysis but must never be submitted.

For every submitted reference write:

- `must_control`;
- `may_learn`;
- `must_not_copy`;
- `must_not_render`.

Product and identity references default to binding. A storyboard controls temporal reading order and progression but its grid/gutters must never appear.

## Director contract

For every shot include:

- timestamp and source segment IDs;
- function and visible intent;
- framing, composition, camera angle/lens/movement;
- blocking and product/prop relationship;
- action start state, trajectory, and end state;
- effects, rhythm, transition;
- lighting/color and environment anchors;
- sound/music, exact speech, speaker, delivery, and timing;
- positive `must_keep`, allowed `may_change`, acceptance criteria, and local `forbidden` terms.

## Prompt compilation order

1. Technical format: 10 seconds, 9:16, realism, native audio.
2. Selected mode and its governing rule.
3. Reference classifications and responsibilities.
4. Generalized attention mechanism.
5. Timecoded shot contracts.
6. `KEEP CONSISTENT THROUGHOUT` block for identity, wardrobe, product geometry/count, scene layout, camera axis, lighting, spatial relationships, audio identity, and dialogue timing.
7. Native audio and exact spoken-line contract.
8. `FORBIDDEN THROUGHOUT` plus shot-local prohibitions.

Use observable positive instructions before negative constraints. Negatives must target known failure modes: identity drift, product redesign, prop multiplication, warped hands, camera-axis reversal, unplanned cuts, timing drift, invented text/dialogue, paraphrase, subtitles, logos, UI, watermarks, and visible storyboard grids.

## Preflight questions

- Is the mode explicit and consistent in every artifact?
- Did local Whisper complete, and does every spoken line fit its window?
- Does each reference have exactly one clear responsibility?
- Are source frames excluded in creative mode and deliberately binding in faithful mode?
- Does every segment map to a shot contract?
- Does every action start where the previous action ended?
- Are positive consistency locks explicit rather than implied?
- Are forbidden terms specific to the likely drift?
- Does faithful mode change only allowlisted elements?
- Does creative mode preserve the mechanism while avoiding source identity and exact composition?
