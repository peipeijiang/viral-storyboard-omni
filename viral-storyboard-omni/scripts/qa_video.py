#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


CREATIVE_RUBRICS = (
    "entry_signal", "mechanism_delivery", "value_delivery", "continuity", "physics",
    "reference_leakage", "silent_readability", "originality", "audio_dialogue",
)

FAITHFUL_RUBRICS = (
    "shot_order_fidelity", "timing_rhythm_fidelity", "camera_framing_fidelity",
    "action_blocking_fidelity", "scene_object_fidelity", "dialogue_audio_fidelity",
    "identity_product_continuity", "unauthorized_change", "physics", "technical_cleanliness",
)


def run(command: list[str], binary: bool = False) -> str | bytes:
    result = subprocess.run(command, capture_output=True, text=not binary)
    if result.returncode != 0:
        stderr = result.stderr if isinstance(result.stderr, str) else result.stderr.decode(errors="replace")
        stdout = result.stdout if isinstance(result.stdout, str) else result.stdout.decode(errors="replace")
        raise RuntimeError(stderr.strip() or stdout.strip())
    return result.stdout


def signature(ffmpeg: str, source: Path, timestamp: float | None = None) -> bytes:
    command = [ffmpeg, "-loglevel", "error"]
    if timestamp is not None:
        command.extend(["-ss", f"{timestamp:.3f}"])
    command.extend([
        "-i", str(source), "-vf", "scale=16:16,format=gray", "-frames:v", "1",
        "-f", "rawvideo", "pipe:1",
    ])
    value = bytes(run(command, binary=True))
    if len(value) != 256:
        raise RuntimeError(f"Could not calculate signature for {source}")
    return value


def similarity(left: bytes, right: bytes) -> float:
    difference = sum(abs(a - b) for a, b in zip(left, right)) / (255.0 * len(left))
    return round(max(0.0, 1.0 - difference), 4)


def validate_visual_assessment(path: Path, mode: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or value.get("schema_version") != 3 or value.get("mode") != mode:
        raise SystemExit("Visual assessment must be schema v3 and match the workflow mode")
    scores = value.get("scores")
    if not isinstance(scores, dict):
        raise SystemExit("Visual assessment scores must be an object")
    rubrics = CREATIVE_RUBRICS if mode == "creative_adaptation" else FAITHFUL_RUBRICS
    for rubric in rubrics:
        item = scores.get(rubric)
        if not isinstance(item, dict):
            raise SystemExit(f"Missing visual score: {rubric}")
        score = item.get("score")
        if not isinstance(score, int) or not 0 <= score <= 5:
            raise SystemExit(f"Visual score {rubric} must be an integer from 0 to 5")
        if not str(item.get("evidence") or "").strip():
            raise SystemExit(f"Visual score {rubric} requires evidence")
    if value.get("pass") != all(scores[key]["score"] >= 4 for key in rubrics):
        raise SystemExit("Visual assessment pass must equal whether every rubric score is at least 4")
    if not value.get("pass") and not str(value.get("primary_failure") or "").strip():
        raise SystemExit("A failed visual assessment requires primary_failure")
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description="Run technical evidence extraction and validated multimodal visual QA.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--run-dir", type=Path, default=None)
    parser.add_argument("--visual-assessment", type=Path, default=None)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    video = args.video.expanduser().resolve()
    if not video.exists():
        raise SystemExit(f"Video not found: {video}")
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise SystemExit("ffmpeg and ffprobe are required")
    output_dir = args.output_dir.expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    run_dir = args.run_dir.expanduser().resolve() if args.run_dir else video.parent.parent
    project_state_path = run_dir / "project-state.json"
    if not project_state_path.exists():
        raise SystemExit("project-state.json is required to determine QA mode")
    project_state = json.loads(project_state_path.read_text(encoding="utf-8"))
    mode = str(project_state.get("mode") or "")
    if mode not in {"creative_adaptation", "faithful_replication"}:
        raise SystemExit("project-state.json has no valid workflow mode")
    rubrics = CREATIVE_RUBRICS if mode == "creative_adaptation" else FAITHFUL_RUBRICS

    probe = json.loads(str(run([
        ffprobe, "-v", "error", "-show_entries",
        "format=duration,size:stream=index,codec_name,codec_type,width,height,r_frame_rate",
        "-of", "json", str(video),
    ])))
    streams: list[dict[str, Any]] = probe.get("streams") or []
    video_stream = next((stream for stream in streams if stream.get("codec_type") == "video"), {})
    audio_stream = next((stream for stream in streams if stream.get("codec_type") == "audio"), {})
    duration = float((probe.get("format") or {}).get("duration") or 0)
    checks = {
        "duration_9_5_to_10_5_seconds": 9.5 <= duration <= 10.5,
        "vertical_720x1280": video_stream.get("width") == 720 and video_stream.get("height") == 1280,
        "h264_video": video_stream.get("codec_name") == "h264",
        "audio_stream_present": bool(audio_stream),
    }
    contact_sheet = output_dir / "contact-sheet.jpg"
    run([
        ffmpeg, "-loglevel", "error", "-y", "-i", str(video),
        "-vf", "fps=1,scale=240:426,tile=5x2:padding=6:margin=6:color=white",
        "-frames:v", "1", str(contact_sheet),
    ])
    evidence_dir = output_dir / "evidence_frames"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    timestamps = [min(duration - 0.05, value) for value in (0.5, 1.5, 3.0, 4.5, 6.0, 7.5, 8.5, 9.5)]
    for index, timestamp in enumerate(timestamps, start=1):
        run([
            ffmpeg, "-loglevel", "error", "-y", "-ss", f"{timestamp:.3f}", "-i", str(video),
            "-frames:v", "1", "-q:v", "2", str(evidence_dir / f"frame-{index:02d}-{timestamp:.1f}s.jpg"),
        ])

    reference_alignment: dict[str, Any] = {}
    entry = run_dir / "images" / "entry-frame.jpg"
    closure = run_dir / "images" / "closure-frame.jpg"
    if entry.exists():
        reference_alignment["entry_similarity_at_0_5s"] = similarity(signature(ffmpeg, entry), signature(ffmpeg, video, 0.5))
    if closure.exists():
        reference_alignment["closure_similarity_at_9_5s"] = similarity(
            signature(ffmpeg, closure), signature(ffmpeg, video, min(9.5, max(0.0, duration - 0.05)))
        )
    temporal_signatures = [signature(ffmpeg, video, timestamp) for timestamp in timestamps]
    temporal_similarities = [
        similarity(left, right) for left, right in zip(temporal_signatures, temporal_signatures[1:])
    ]
    evidence = {
        "schema_version": 3,
        "mode": mode,
        "video": str(video),
        "contact_sheet": str(contact_sheet),
        "evidence_frames": [str(path) for path in sorted(evidence_dir.glob("*.jpg"))],
        "reference_alignment": reference_alignment,
        "adjacent_frame_similarity": temporal_similarities,
        "review_instructions": {
            "rubrics": list(rubrics),
            "score_range": "0-5; pass requires every rubric >= 4",
            "evidence_required": True,
        },
    }
    (output_dir / "qa-evidence.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")

    assessment = None
    if args.visual_assessment:
        assessment = validate_visual_assessment(args.visual_assessment.expanduser().resolve(), mode)
    report = {
        "schema_version": 3,
        "mode": mode,
        "video": str(video),
        "duration_seconds": duration,
        "video_stream": video_stream,
        "audio_stream": audio_stream,
        "checks": checks,
        "technical_pass": all(checks.values()),
        "visual_status": "complete" if assessment else "pending_multimodal_review",
        "visual_assessment": assessment,
        "overall_pass": all(checks.values()) and bool(assessment and assessment.get("pass")),
        "qa_evidence": str(output_dir / "qa-evidence.json"),
    }
    (output_dir / "qa.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if project_state_path.exists():
        project_state.update({
            "stage": "qa_passed" if report["overall_pass"] else "qa_failed" if assessment else "qa_evidence_ready",
            "accepted_take": str(video) if report["overall_pass"] else None,
            "next_action": "complete" if report["overall_pass"] else "write visual assessment" if not assessment else "create root-cause revision plan",
        })
        project_state_path.write_text(json.dumps(project_state, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.strict and not report["overall_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
