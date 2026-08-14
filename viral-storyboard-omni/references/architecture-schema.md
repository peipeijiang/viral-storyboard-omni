# Director Architecture v3

Write all generation-facing fields in English. The architecture supports both modes and 1–12 source-aligned shots while retaining a six-frame visual reference board.

```json
{
  "schema_version": 3,
  "mode": "faithful_replication",
  "title": "Source-aligned reconstruction",
  "reference_policy": "All three rights-confirmed source-derived references are binding",
  "authorized_mutations": ["replace the background wall color with warm gray"],
  "shot_contracts": [
    {
      "id": "shot-01",
      "source_segment_ids": ["segment-01"],
      "start": 0.0,
      "end": 1.4,
      "function": "entry demonstration",
      "subject_intent": "The visible playable intention",
      "camera": {
        "shot_size": "medium close-up",
        "angle": "eye level",
        "movement": "slight handheld drift matching source",
        "lens": "28mm equivalent"
      },
      "blocking": "Exact subject, hand, product, and background positions",
      "state_id_before": "state-00",
      "state_id_after": "state-01",
      "action_start_state": "Visible state before the action",
      "action": "One concrete physical action and trajectory",
      "action_end_state": "Visible state after the action",
      "effects": "Natural motion blur only; no invented effect",
      "rhythm": "Fast entry then a readable hold",
      "transition": "Hard cut matching the source at 1.4s",
      "environment_anchors": ["same camera side", "same room geometry", "same product scale"],
      "audio_cue": "Room tone plus synchronized handling sound",
      "spoken": {
        "text": "Exact source line",
        "start": 0.2,
        "end": 1.2,
        "speaker": "subject-a",
        "delivery": "match source pace and emotion"
      },
      "must_keep": ["shot timing", "framing", "hand trajectory", "product geometry"],
      "may_change": ["background wall color only"],
      "acceptance_criteria": ["The end state matches source segment-01"],
      "forbidden": ["no new prop", "no camera-axis reversal", "no paraphrased speech"]
    }
  ],
  "continuity_ledger": {
    "entities": [
      {"id": "subject-a", "type": "character", "immutable": ["identity", "hair", "wardrobe", "scale"]}
    ],
    "props": [
      {"id": "product-a", "count": 1, "appearance": "exact shape, color, controls, display, and proportions", "introduced_at": "shot-01", "removed_at": null}
    ],
    "spatial_rules": ["subject-a stays camera-left of product-a unless the source crosses"],
    "global_locks": ["same identity", "same product geometry", "same room layout", "same lighting direction"]
  },
  "consistency_locks": [
    "identity and wardrobe",
    "product shape, color, scale, buttons, vents, display, and count",
    "room geometry and camera axis",
    "speech wording, speaker, timing, and delivery"
  ],
  "visual_grammar": "Phone-camera realism, source-aligned framing, believable physics",
  "safety": ["lawful and physically safe action"],
  "native_audio": "Preserve source-aligned room tone, synchronized sounds, and exact speech timing",
  "forbidden_drift": [
    "no identity, wardrobe, product geometry, count, layout, lighting, timing, speech, logo, UI, or watermark drift"
  ]
}
```

## Mode rules

For `creative_adaptation`:

- `authorized_mutations` must be an empty list; the creative plan defines the new shell.
- Source segment IDs may point to abstract mechanism evidence.
- All six storyboard frames must be newly created.
- Exact source identities, compositions, captions, and protected elements are forbidden.

For `faithful_replication`:

- `authorized_mutations` is the only global change allowlist.
- Every `may_change` item must be traceable to that allowlist.
- Every source segment must be represented by one or more shot contracts.
- Preserve shot order, timing, framing, camera motion, blocking, action trajectory, object relationship, edit rhythm, sound, and speech unless explicitly authorized otherwise.

## Shot rules

- Supply 1–12 contiguous shots covering exactly `0.0–10.0`.
- Do not force narrative names such as Hook, Conflict, Escalation, or Payoff.
- Define action, camera, effects, rhythm, and transition for every shot.
- Give every shot a visible start state, action, and end state.
- Chain state IDs exactly across adjacent shots.
- Put positive consistency instructions in `must_keep` and local prohibitions in `forbidden`.
- Keep dialogue short enough to complete inside its timestamped window.
