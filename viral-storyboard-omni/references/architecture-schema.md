# Architecture v2 Contract

Write all creative fields in English. `compile_package.py` validates every field.

```json
{
  "schema_version": 2,
  "title": "New variant title",
  "viewer_question": "The visual question answered by the final payoff",
  "opening_mechanism": "A concrete contradiction visible before 1.5 seconds",
  "reveal_timing": "Trigger by 3s, escalation through 8s, payoff before 10s",
  "reference_policy": "Use only the new generation board, hook, and payoff references",
  "shot_contracts": [
    {
      "id": "shot-01",
      "start": 0.0,
      "end": 1.5,
      "dramatic_function": "hook",
      "subject_intent": "A visible, playable intention",
      "camera": {
        "shot_size": "medium wide",
        "angle": "eye level",
        "movement": "gentle handheld hold",
        "lens": "28mm equivalent"
      },
      "blocking": "Exact subject and prop positions",
      "state_id_before": "state-00",
      "state_id_after": "state-01",
      "action_start_state": "Visible state before the action",
      "action": "One concrete physical action",
      "action_end_state": "Visible state after the action",
      "environment_anchors": ["stable room anchor", "stable camera side"],
      "audio_cue": "One synchronized sound cue",
      "spoken": "",
      "acceptance_criteria": ["The hook is readable without audio"],
      "forbidden": ["Do not reveal the payoff"]
    }
  ],
  "continuity_ledger": {
    "entities": [
      {"id": "subject-a", "type": "character", "immutable": ["appearance", "wardrobe", "scale"]}
    ],
    "props": [
      {"id": "trigger-prop", "count": 1, "appearance": "stable shape and color", "introduced_at": "shot-01", "removed_at": null}
    ],
    "spatial_rules": ["subject-a remains camera-left"],
    "global_locks": ["same room", "same lighting", "same camera axis"]
  },
  "visual_grammar": "Phone-camera realism, believable physics, readable staging",
  "safety": ["Use lawful and physically safe action"],
  "native_audio": "Room tone and synchronized action sounds; no extra speech",
  "forbidden_drift": ["No identity, location, object-count, text, logo, UI, or watermark drift"]
}
```

## Shot rules

- Supply exactly six contiguous shots covering `0.0–10.0`.
- Use dramatic functions in this exact order: `hook`, `setup`, `trigger`, `escalation`, `climax`, `payoff`.
- Give every shot a visible start state, physical action, and visible end state.
- Chain state IDs exactly: each shot's `state_id_before` must equal the previous shot's `state_id_after`.
- Put camera, blocking, sound, acceptance criteria, and local negative constraints inside each shot.
- Keep dialogue short enough to complete within its shot.
- Make state changes consistent with the continuity ledger.
