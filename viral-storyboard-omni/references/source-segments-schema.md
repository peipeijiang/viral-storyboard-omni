# Source Segments v3

Faithful replication requires a complete source shot/action table. Cut on visual edits, camera changes, action-state changes, speaker changes, or meaningful rhythm transitions. Do not cut only at uniform time intervals.

```json
{
  "schema_version": 3,
  "mode": "faithful_replication",
  "source_video": "/absolute/path/to/source.mp4",
  "segments": [
    {
      "id": "segment-01",
      "start": 0.0,
      "end": 1.4,
      "function": "stop-scroll product entry",
      "visual": "Literal visible content without interpretation",
      "framing_composition": "Shot size, subject placement, negative space, foreground/background",
      "camera": "Angle, lens feel, motion, stability, axis",
      "subject_action": "Body, hands, gaze, expression, and action trajectory",
      "blocking": "Exact positions and movement paths",
      "product_prop_relationship": "Product appearance, orientation, count, contact, and trajectory",
      "lighting_color": "Direction, softness, temperature, contrast, palette",
      "edit_rhythm": "Cut/hold speed and transition into next segment",
      "sound_music": "Room tone, music, effects, onsets, and sync points",
      "speech_text": "Exact Whisper-aligned words, or 'none' after Whisper confirms silence",
      "speech_timing": {"start": 0.2, "end": 1.1, "speaker": "subject-a"},
      "emotional_state": "Visible performance state",
      "production_purpose": "Why this segment exists in the viewer experience",
      "start_state": "Observable state at segment start",
      "end_state": "Observable state at segment end",
      "state_transition": {
        "operation": "preview|reset|add|remove|replace|transform|hold",
        "visible_before": ["identifiable visible parts/entities"],
        "entering": ["new parts/entities and entry direction"],
        "leaving": ["parts/entities that disappear"],
        "visible_after": ["identifiable visible parts/entities"],
        "permanence_rule": "Which accepted parts must remain in all subsequent states"
      },
      "component_events": [
        {
          "component_id": "front-facade-module",
          "event": "install",
          "installation_index": 1,
          "first_visible": 4.2,
          "persists_after": true
        }
      ],
      "must_keep": ["binding facts for faithful replication"],
      "may_change": ["only user-authorized changes"],
      "forbidden_changes": ["unrequested additions, omissions, substitutions, or restaging"],
      "evidence_frames": ["analysis/keyframes/frame-01.jpg"]
    }
  ]
}
```

Rules:

- Segments must be chronological, contiguous, and cover 0.0–10.0 seconds.
- Describe every meaningful segment even when six representative storyboard frames cannot show them all.
- Align all speech to mandatory Whisper output; manually correct obvious proper-noun errors while preserving the raw transcript.
- For silence, write `speech_text: "none"`; never omit the field.
- `must_keep` is positive and concrete. `forbidden_changes` names predictable model drift.
- `may_change` must be empty unless the user explicitly authorized a change.
- Inspect the literal opening frames at native frame cadence. A sub-second completed-result preview must not be lost because six representative samples begin later.
- Identify every intentional reset explicitly. Do not confuse a result-preview-to-empty reset with reverse assembly.
- For a monotonically additive build, `visible_after` must be a strict superset of `visible_before` after the reset; `leaving` must remain empty, and entering direction/permanence must be written into the director contract.
- Across all `component_events`, each physical `component_id` may have exactly one `install` event. Re-entry or a second lock-in is a duplicate-install failure even if the component remained visible. Consolidate overlapping names that refer to one visible module before writing events.
