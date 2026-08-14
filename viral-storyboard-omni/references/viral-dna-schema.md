# Generalized Viral DNA v3

Create `viral-dna.json` after inspecting the source video, source board, full segment descriptions, and mandatory local Whisper transcript. This schema models attention mechanics across narrative and non-narrative videos; it does not require conflict, escalation, payoff, or a loop.

```json
{
  "schema_version": 3,
  "video_archetype": "demonstration",
  "source_summary": "Literal source behavior in one paragraph",
  "entry_signal": "The first stop-scroll visual, audio, motion, statement, or sensory change",
  "viewer_contract": "The question, promise, utility, emotion, spectacle, or experience the viewer expects",
  "progression_engine": "Procedural steps accumulate visible proof",
  "value_delivery": "Distributed useful proof plus a final completed demonstration",
  "temporal_pattern": "Fast entry, readable mid-section steps, brief proof hold",
  "core_mechanism": "The abstract causal mechanism that sustains attention",
  "retention_devices": ["open information gap", "visible progress", "pattern interruption"],
  "tension": {
    "present": false,
    "type": "none",
    "description": "No narrative obstacle; retention comes from procedural progress",
    "evidence": ["0.0-10.0: continuous task completion"]
  },
  "escalation": {
    "present": true,
    "curve": "cumulative proof rather than dramatic danger",
    "beats": ["3.0s first proof", "6.0s stronger proof", "9.0s final state"],
    "evidence": ["3.0-9.0: results accumulate"]
  },
  "closure_strategy": {
    "type": "summary",
    "rationale": "The completed state confirms the viewer contract"
  },
  "evidence": [
    {"time": "0.0-1.0", "supports": "entry_signal", "observation": "Immediate visible action"},
    {"time": "8.5-10.0", "supports": "value_delivery", "observation": "Completed result held clearly"}
  ],
  "legacy_mapping": {
    "hook": "optional human-readable mapping",
    "conflict": "not present",
    "escalation": "cumulative proof",
    "payoff": "completed result",
    "loop": "not present",
    "rhythm": "same as temporal_pattern"
  },
  "transcript_used": true
}
```

Allowed `video_archetype` values: `narrative`, `tutorial`, `demonstration`, `transformation`, `comparison`, `reveal`, `testimonial`, `talking-head`, `showcase`, `montage`, `performance`, `comedy`, `reaction`, `ambient-loop`, `hybrid`, `other`.

Rules:

- Do not invent tension or escalation simply to fit a narrative template.
- `tension.present` and `escalation.present` are mandatory booleans; explain absence as carefully as presence.
- `closure_strategy.type` may be `payoff`, `loop`, `summary`, `cta`, `open-end`, or `none`.
- Evidence must include timestamps and visible/audible observations.
- `transcript_used` must be true because Whisper is mandatory.

## Creative plan v3

Create `creative-plan.json` only for `creative_adaptation`:

```json
{
  "schema_version": 3,
  "mode": "creative_adaptation",
  "variant_title": "New title",
  "new_premise": "A substantially new story or demonstration shell",
  "new_setting": "A new location and layout",
  "new_characters": ["new character A"],
  "new_props": ["new trigger prop", "new proof prop"],
  "new_value_delivery": "A new concrete ending or distributed value pattern",
  "preserved_mechanisms": ["Closely restate the Viral DNA core mechanism"],
  "authorized_inspirations": ["abstract beat order", "timing principle"],
  "mechanism_mapping": {
    "entry_signal": "New implementation",
    "viewer_contract": "New implementation",
    "progression_engine": "New implementation",
    "value_delivery": "New implementation",
    "closure_strategy": "New implementation"
  },
  "similarity_guard": {
    "copy_identity": false,
    "copy_exact_composition": false,
    "copy_caption": false,
    "use_source_frames": false
  }
}
```

Change identities, setting, props, specific actions, exact composition, dialogue, protected text, logos, UI, and watermarks. Similar names or superficial substitutions do not constitute a new shell.
