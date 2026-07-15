# PostPlus-Inspired Storyboard Method

Use a provider-agnostic request architecture before writing the provider payload.

## Core fields

- `viewer_question`: the one visual question that makes a viewer wait for the answer.
- `opening_mechanism`: the concrete object, expression, motion, or contradiction visible immediately.
- `product_reveal_timing`: when the trigger, transformation, proof, and payoff appear.
- `storyboard`: six visual beats that cover exactly 10 seconds.
- `reference_policy`: what each reference controls and what it must not copy.
- `continuity`: identities, room, wardrobe, object shape, color, count, and spatial relations that stay fixed.
- `forbidden_drift`: model-specific failure risks.
- `viral_dna`: abstract attention and causal mechanism extracted from the source.
- `creative_plan`: a new story shell that preserves the mechanism but changes identities, setting, props, actions, and composition.
- `shot_contracts`: per-shot intention, camera, blocking, state transition, audio, acceptance criteria, and local prohibitions.
- `continuity_ledger`: structured entity, prop, count, spatial, and global locks.

## Reference roles

1. **Storyboard** — controls reading order, composition, action progression, and pacing. It is never a literal frame and must not appear in the result.
2. **Hook** — locks the opening person, scene, camera side, object placement, and visual question.
3. **Payoff** — locks the final transformation, proof, reaction, and sell/loop image.

## Two-board and six-panel rule

Keep the source-analysis board separate from the generation board. Source frames are evidence for understanding only and must never be uploaded as Omni references. Generate six new frames from the creative plan, then assemble the generation board and derive its hook and payoff references.

Use a 3×2 board. Read the top row left-to-right, then the bottom row left-to-right. Keep the board free of text and panel numbers because video models may reproduce them. Put timing and narration in JSON, not inside the image.

For every shot specify dramatic function, subject intention, camera and lens, blocking, visible start/action/end state, environment anchors, audio cue, acceptance criteria, and local forbidden drift. Keep the common reference policy short; place narrative detail in the shot contracts.

## Prompt mapping

Compile the architecture into this order:

1. Target duration, ratio, realism, and native audio.
2. Reference roles and reading order.
3. Viewer question, opening mechanism, and reveal timing.
4. Six timecoded shot contracts.
5. Camera/visual grammar.
6. Continuity, safety, native audio, and forbidden drift.

Never ask the model to render the storyboard grid, captions, subtitles, platform UI, logos, or watermarks.
