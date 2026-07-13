#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


FRACTIONS = (0.05, 0.18, 0.32, 0.50, 0.70, 0.95)


def run(command: list[str]) -> str:
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return result.stdout


def require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise SystemExit(f"Missing required executable: {name}")
    return path


def probe_duration(ffprobe: str, video: Path) -> float:
    raw = run([
        ffprobe, "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(video),
    ]).strip()
    return float(raw)


def parse_times(raw: str, window: float) -> list[float]:
    if raw:
        values = [float(item.strip()) for item in raw.split(",") if item.strip()]
        if len(values) != 6:
            raise SystemExit("--times must contain exactly six comma-separated offsets")
    else:
        values = [round(window * fraction, 3) for fraction in FRACTIONS]
    if values != sorted(values) or values[0] < 0 or values[-1] > window:
        raise SystemExit("Frame offsets must be ascending and inside the selected window")
    return values


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract six coherent keyframes and build a 3x2 storyboard.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--window", type=float, default=10.0)
    parser.add_argument("--times", default="", help="Six offsets inside the window, e.g. 0.5,1.8,3.2,5,7,9.5")
    parser.add_argument("--frame-width", type=int, default=360)
    parser.add_argument("--frame-height", type=int, default=640)
    args = parser.parse_args()

    video = args.video.expanduser().resolve()
    if not video.exists():
        raise SystemExit(f"Video not found: {video}")
    if args.start < 0 or args.window <= 0:
        raise SystemExit("--start must be >= 0 and --window must be > 0")

    ffmpeg = require_tool("ffmpeg")
    ffprobe = require_tool("ffprobe")
    duration = probe_duration(ffprobe, video)
    if args.start >= duration:
        raise SystemExit(f"--start {args.start} is outside the {duration:.3f}s video")
    window = min(args.window, duration - args.start)
    if window < 2:
        raise SystemExit("Selected window must be at least 2 seconds")
    offsets = parse_times(args.times, window)

    output = args.output.expanduser().resolve()
    keyframes = output / "keyframes"
    generated = output / "generated_images"
    images = output / "images"
    for directory in (keyframes, generated, images):
        directory.mkdir(parents=True, exist_ok=True)

    for old in keyframes.glob("frame-*.jpg"):
        old.unlink()

    scale_filter = (
        f"scale={args.frame_width}:{args.frame_height}:force_original_aspect_ratio=increase,"
        f"crop={args.frame_width}:{args.frame_height}"
    )
    frame_paths: list[Path] = []
    for index, offset in enumerate(offsets, start=1):
        frame_path = keyframes / f"frame-{index:02d}.jpg"
        run([
            ffmpeg, "-loglevel", "error", "-y", "-ss", f"{args.start + offset:.3f}",
            "-i", str(video), "-frames:v", "1", "-vf", scale_filter, str(frame_path),
        ])
        frame_paths.append(frame_path)

    board = generated / "variant-01.png"
    run([
        ffmpeg, "-loglevel", "error", "-y", "-framerate", "1", "-start_number", "1",
        "-i", str(keyframes / "frame-%02d.jpg"),
        "-vf", "tile=3x2:padding=8:margin=8:color=white", "-frames:v", "1", str(board),
    ])
    shutil.copy2(frame_paths[0], images / "hook-frame.jpg")
    shutil.copy2(frame_paths[-1], images / "payoff-frame.jpg")

    manifest = {
        "source_video": str(video),
        "source_duration_seconds": round(duration, 3),
        "selected_start_seconds": args.start,
        "selected_window_seconds": round(window, 3),
        "frame_offsets_seconds": offsets,
        "frame_timestamps_seconds": [round(args.start + value, 3) for value in offsets],
        "storyboard": "generated_images/variant-01.png",
        "hook_reference": "images/hook-frame.jpg",
        "payoff_reference": "images/payoff-frame.jpg",
        "reading_order": "top row left-to-right, then bottom row left-to-right",
    }
    (output / "source.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
