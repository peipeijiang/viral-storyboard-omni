# Viral DNA and Creative Plan v2

Create both files after inspecting `analysis_images/source-board.png`, `source-analysis.json`, and `transcript.json`.

## `viral-dna.json`

```json
{
  "schema_version": 2,
  "source_summary": "Literal source story in one paragraph",
  "viewer_question": "Why the viewer waits",
  "hook": "The first visual contradiction",
  "conflict": "The obstacle or uncertainty",
  "escalation": ["first escalation", "larger escalation"],
  "payoff": "The final proof, reveal, or reversal",
  "loop": "How the ending can reconnect to the opening",
  "rhythm": "Timing and intensity curve",
  "core_mechanism": "The abstract causal attention mechanism",
  "preserve": ["causal structure", "emotional curve", "timing principle"],
  "mutate": ["characters", "setting", "props", "specific actions", "composition"],
  "originality_rules": [
    "Do not copy source identity",
    "Do not copy exact composition, captions, logos, or watermark"
  ],
  "transcript_used": true
}
```

Use an empty `loop` only when no defensible loop exists. Set `transcript_used` according to actual ASR availability.

## `creative-plan.json`

```json
{
  "schema_version": 2,
  "variant_title": "New title",
  "new_premise": "A substantially new story shell",
  "new_setting": "New location",
  "new_characters": ["new character A", "new character B"],
  "new_props": ["new trigger prop", "new payoff prop"],
  "new_payoff": "New visual ending",
  "preserved_mechanisms": ["Copy or closely state the viral DNA core mechanism"],
  "mechanism_mapping": {
    "hook": "New implementation of the hook",
    "conflict": "New implementation of the conflict",
    "escalation": "New implementation of escalation",
    "payoff": "New implementation of payoff"
  },
  "similarity_guard": {
    "copy_identity": false,
    "copy_exact_composition": false,
    "copy_caption": false
  }
}
```

Generate six new 9:16 frames from this plan. Never reuse the source-analysis frames as generation references.
