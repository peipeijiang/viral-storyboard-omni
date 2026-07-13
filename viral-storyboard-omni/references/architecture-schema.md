# Architecture Input Contract

Write every creative field in English because it is compiled directly into the video-model prompt.

```json
{
  "title": "Rainbow Reaction Loop",
  "viewer_question": "What happens when the colorful object touches the water",
  "opening_mechanism": "A bright object fills the foreground while the subject watches uncertainly",
  "product_reveal_timing": "Trigger at 2.5 seconds, transformation from 4 to 8 seconds, final surprise after 8 seconds",
  "reference_policy": "Preserve the same fictional subject, room, wardrobe, object and camera side from the supplied references. The source frames lock visual identity but do not authorize logos, captions or watermarks.",
  "storyboard": [
    {"start": 0.0, "end": 1.5, "visual": "Describe panel 1 as one physical shot", "spoken": ""},
    {"start": 1.5, "end": 2.5, "visual": "Describe panel 2", "spoken": "Ready?"},
    {"start": 2.5, "end": 4.0, "visual": "Describe panel 3", "spoken": ""},
    {"start": 4.0, "end": 6.0, "visual": "Describe panel 4", "spoken": "Wow, look at that!"},
    {"start": 6.0, "end": 8.2, "visual": "Describe panel 5", "spoken": ""},
    {"start": 8.2, "end": 10.0, "visual": "Describe panel 6 and the final payoff", "spoken": ""}
  ],
  "visual_grammar": "Authentic phone-camera realism, gentle handheld micro-movement, natural light and believable physics",
  "continuity": [
    "Keep one subject, one room, one wardrobe and one trigger object",
    "Preserve object shape, color and count"
  ],
  "safety": [
    "Use only lawful, non-exploitative content",
    "Keep every depicted action physically safe"
  ],
  "native_audio": "Natural room tone, physical action sounds, and only the exact short spoken lines assigned to beats; no additional speech",
  "forbidden_drift": [
    "Do not change the subject or room",
    "Do not multiply or redesign the trigger object",
    "Do not introduce the payoff object before the final beat"
  ]
}
```

Validation rules:

- Use exactly six beats.
- Make beats contiguous from `0.0` to `10.0`.
- Assign each spoken line to one beat only.
- Keep dialogue short enough to finish naturally within its beat.
- Describe visible physical actions, not abstract feelings or editing intentions.
