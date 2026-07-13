#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


MODEL = "omni_flash-10s"
ASPECT_RATIO = "9:16"
DURATION = 10.0


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"Cannot read JSON {path}: {error}") from error
    if not isinstance(value, dict):
        raise SystemExit("Architecture root must be a JSON object")
    return value


def require_text(data: dict[str, Any], key: str) -> str:
    value = str(data.get(key) or "").strip()
    if not value:
        raise SystemExit(f"Missing non-empty field: {key}")
    return value


def require_list(data: dict[str, Any], key: str) -> list[Any]:
    value = data.get(key)
    if not isinstance(value, list) or not value:
        raise SystemExit(f"Missing non-empty list: {key}")
    return value


def validate_beats(beats: list[Any]) -> list[dict[str, Any]]:
    if len(beats) != 6:
        raise SystemExit("Architecture must contain exactly six storyboard beats")
    normalized: list[dict[str, Any]] = []
    expected_start = 0.0
    for index, raw in enumerate(beats, start=1):
        if not isinstance(raw, dict):
            raise SystemExit(f"Beat {index} must be an object")
        start = float(raw.get("start"))
        end = float(raw.get("end"))
        visual = str(raw.get("visual") or "").strip()
        spoken = str(raw.get("spoken") or "").strip()
        if abs(start - expected_start) > 0.001:
            raise SystemExit(f"Beat {index} must start at {expected_start:.3f}, got {start:.3f}")
        if end <= start:
            raise SystemExit(f"Beat {index} end must be after start")
        if not visual:
            raise SystemExit(f"Beat {index} visual is empty")
        normalized.append({"start": start, "end": end, "visual": visual, "spoken": spoken})
        expected_start = end
    if abs(expected_start - DURATION) > 0.001:
        raise SystemExit(f"Final beat must end at {DURATION:.1f}s, got {expected_start:.3f}s")
    return normalized


def join_items(items: list[Any]) -> str:
    return "; ".join(str(item).strip().rstrip(".;") for item in items if str(item).strip())


def build_prompt(data: dict[str, Any], beats: list[dict[str, Any]]) -> str:
    reference_policy = require_text(data, "reference_policy")
    visual_grammar = require_text(data, "visual_grammar")
    audio = require_text(data, "native_audio")
    continuity = join_items(require_list(data, "continuity"))
    safety = join_items(require_list(data, "safety"))
    avoid = join_items(require_list(data, "forbidden_drift"))
    timing_parts = []
    for beat in beats:
        line = f"{beat['start']:.1f}-{beat['end']:.1f}s: {beat['visual'].rstrip('.')}"
        if beat["spoken"]:
            line += f" The only spoken words in this beat are exactly: \"{beat['spoken']}\""
        timing_parts.append(line + ".")
    timing = " ".join(timing_parts)
    return (
        "Create one continuous 10-second vertical 9:16 photorealistic candid short-form video with native audio. "
        "REFERENCE POLICY: [Image 1] is the complete six-panel storyboard and controls reading order, composition, action progression, subject continuity and payoff. Read it left-to-right across the top row, then left-to-right across the bottom row. It is not a literal first or last frame; never display the grid, gutters, borders, labels or panel divisions in the video. "
        "[Image 2] is the opening hook reference. [Image 3] is the final payoff reference. "
        f"{reference_policy.rstrip('.')} "
        f"VIEWER QUESTION: {require_text(data, 'viewer_question').rstrip('.')}? "
        f"OPENING MECHANISM: {require_text(data, 'opening_mechanism').rstrip('.')}. "
        f"REVEAL TIMING: {require_text(data, 'product_reveal_timing').rstrip('.')}. "
        f"STORYBOARD TIMING: {timing} "
        f"VISUAL GRAMMAR: {visual_grammar.rstrip('.')}. "
        f"CONTINUITY: {continuity}. "
        f"SAFETY: {safety}. "
        f"NATIVE AUDIO: {audio.rstrip('.')}. "
        f"AVOID: {avoid}; captions; subtitles; readable text; logos; packaging copy; social-media UI; app UI; watermarks; displaying the storyboard sheet."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile a PostPlus-style architecture into an Omni Flash package.")
    parser.add_argument("architecture", type=Path)
    parser.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()

    architecture_path = args.architecture.expanduser().resolve()
    run_dir = args.run_dir.expanduser().resolve()
    data = load_json(architecture_path)
    beats = validate_beats(require_list(data, "storyboard"))

    required_files = [
        run_dir / "generated_images" / "variant-01.png",
        run_dir / "images" / "hook-frame.jpg",
        run_dir / "images" / "payoff-frame.jpg",
    ]
    missing = [str(path) for path in required_files if not path.exists()]
    if missing:
        raise SystemExit("Missing reference files:\n" + "\n".join(missing))

    prompt = build_prompt(data, beats)
    title = require_text(data, "title")
    architecture_record = dict(data)
    architecture_record.update({
        "workflow": "PostPlus-inspired storyboard architecture adapted to LK888 omni_flash-10s",
        "model": MODEL,
        "aspect_ratio": ASPECT_RATIO,
        "duration_seconds": 10,
        "reference_chain": [
            "generated_images/variant-01.png",
            "images/hook-frame.jpg",
            "images/payoff-frame.jpg",
        ],
    })
    package = {
        "batch_label": "postplus-keyframe-storyboard-omni-flash-10s",
        "model": MODEL,
        "aspect_ratio": ASPECT_RATIO,
        "duration_seconds": 10,
        "variants": [{
            "variant_id": 1,
            "title": title,
            "reference_images": ["images/hook-frame.jpg", "images/payoff-frame.jpg"],
            "reference_scope": require_text(data, "reference_policy"),
            "viewer_question": require_text(data, "viewer_question"),
            "opening_mechanism": require_text(data, "opening_mechanism"),
            "product_reveal_timing": require_text(data, "product_reveal_timing"),
            "forbidden_drift": require_list(data, "forbidden_drift"),
            "storyboard_10s": [
                {
                    "time": f"{beat['start']:.1f}-{beat['end']:.1f}s",
                    "visual": beat["visual"],
                    "spoken": beat["spoken"],
                }
                for beat in beats
            ],
            "video_prompt": prompt,
        }],
    }
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "request-architecture.json").write_text(
        json.dumps(architecture_record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (run_dir / "ugc_prompts.json").write_text(
        json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({
        "status": "valid",
        "model": MODEL,
        "aspect_ratio": ASPECT_RATIO,
        "duration_seconds": 10,
        "references": 3,
        "beats": 6,
        "package": str(run_dir / "ugc_prompts.json"),
    }, indent=2))


if __name__ == "__main__":
    main()
