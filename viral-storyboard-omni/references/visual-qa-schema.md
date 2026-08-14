# Mode-Specific Visual QA v3

Write `qa/visual-assessment.json` after inspecting the generated video, contact sheet, evidence frames, source video/segments/transcript, and all submitted references.

```json
{
  "schema_version": 3,
  "mode": "faithful_replication",
  "pass": false,
  "primary_failure": "scene_object_fidelity",
  "affected_shots": ["shot-03", "shot-04"],
  "recommended_revision_tier": "reference-contract",
  "recommended_change": "Restore the product vent geometry and one-device count in shots 3-4",
  "scores": {
    "shot_order_fidelity": {"score": 5, "evidence": "All source segments appear in order at matching timestamps"},
    "timing_rhythm_fidelity": {"score": 4, "evidence": "Cuts differ by less than 0.2s"},
    "camera_framing_fidelity": {"score": 4, "evidence": "Framing and camera axis match source"},
    "action_blocking_fidelity": {"score": 4, "evidence": "Hand and product trajectories align"},
    "scene_object_fidelity": {"score": 2, "evidence": "Product vent shape changes at 5.0s"},
    "dialogue_audio_fidelity": {"score": 4, "evidence": "Exact wording and timing are preserved"},
    "identity_product_continuity": {"score": 3, "evidence": "Product geometry drifts in shot 4"},
    "unauthorized_change": {"score": 5, "evidence": "No unapproved story or wardrobe changes"},
    "physics": {"score": 4, "evidence": "Handling motion is plausible"},
    "technical_cleanliness": {"score": 5, "evidence": "No grid, UI, watermark, or visual artifact"}
  }
}
```

Faithful mode requires exactly these rubrics:

- `shot_order_fidelity`
- `timing_rhythm_fidelity`
- `camera_framing_fidelity`
- `action_blocking_fidelity`
- `scene_object_fidelity`
- `dialogue_audio_fidelity`
- `identity_product_continuity`
- `unauthorized_change`
- `physics`
- `technical_cleanliness`

Creative mode requires:

- `entry_signal`
- `mechanism_delivery`
- `value_delivery`
- `continuity`
- `physics`
- `reference_leakage`
- `silent_readability`
- `originality`
- `audio_dialogue`

Scores are integers from 0 to 5. `pass` is true only when every required rubric is at least 4. Every score requires timestamped or otherwise specific evidence. When failed, name the primary failure, all affected shots, the recommended change, and the lowest sufficient revision tier.
