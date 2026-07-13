#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


def run(command: list[str]) -> str:
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return result.stdout


def main() -> None:
    parser = argparse.ArgumentParser(description="Run technical QA and build a ten-frame contact sheet.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    video = args.video.expanduser().resolve()
    if not video.exists():
        raise SystemExit(f"Video not found: {video}")
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise SystemExit(f"Missing required executable: {tool}")
    output_dir = args.output_dir.expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    probe = json.loads(run([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,size:stream=index,codec_name,codec_type,width,height,r_frame_rate",
        "-of", "json", str(video),
    ]))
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
        "ffmpeg", "-loglevel", "error", "-y", "-i", str(video),
        "-vf", "fps=1,scale=240:426,tile=5x2:padding=6:margin=6:color=white",
        "-frames:v", "1", str(contact_sheet),
    ])
    report = {
        "video": str(video),
        "duration_seconds": duration,
        "video_stream": video_stream,
        "audio_stream": audio_stream,
        "checks": checks,
        "technical_pass": all(checks.values()),
        "contact_sheet": str(contact_sheet),
        "visual_review_required": [
            "storyboard order becomes continuous motion without showing the board",
            "hook is immediate and payoff lands before the ending",
            "person, scene, wardrobe, product shape and object count remain stable",
            "no grid, panel number, caption, UI, logo or watermark residue",
        ],
    }
    write_path = output_dir / "qa.json"
    write_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if args.strict and not report["technical_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
