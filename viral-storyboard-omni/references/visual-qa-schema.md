# Visual QA v2

Run `qa_video.py` once without `--strict`, inspect the generated contact sheet and evidence frames, then write `qa/visual-assessment.json`:

```json
{
  "schema_version": 2,
  "pass": false,
  "primary_failure": "payoff",
  "recommended_change": "Make the empty-table payoff fully visible from 8.2 seconds",
  "scores": {
    "hook": {"score": 5, "evidence": "The contradiction is visible at 0.5s"},
    "story_completion": {"score": 4, "evidence": "All six actions appear in order"},
    "payoff": {"score": 2, "evidence": "The final state is still obscured at 9.5s"},
    "continuity": {"score": 4, "evidence": "Subject and scene remain stable"},
    "physics": {"score": 4, "evidence": "Object motion is plausible"},
    "reference_leakage": {"score": 5, "evidence": "No grid, border, text, UI, logo, or watermark"},
    "viral_readability": {"score": 4, "evidence": "The story remains understandable without sound"},
    "originality": {"score": 5, "evidence": "Characters, setting, props, and compositions differ from the source"}
  }
}
```

Scores are integers from 0 to 5. `pass` must be true only when every score is at least 4. Every score requires visible, timestamped evidence where applicable. On failure, choose one `primary_failure`; `plan_retake.py` converts it into exactly one mutable variable.
