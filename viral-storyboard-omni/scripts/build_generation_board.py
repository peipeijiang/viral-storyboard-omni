#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


def run(command: list[str]) -> None:
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())


def normalize(ffmpeg: str, source: Path, destination: Path, width: int, height: int) -> None:
    run([
        ffmpeg, "-loglevel", "error", "-y", "-i", str(source), "-frames:v", "1",
        "-vf", f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}",
        "-q:v", "2", str(destination),
    ])


def signature(ffmpeg: str, source: Path) -> bytes:
    result = subprocess.run([
        ffmpeg, "-loglevel", "error", "-i", str(source), "-vf", "scale=16:16,format=gray",
        "-frames:v", "1", "-f", "rawvideo", "pipe:1",
    ], capture_output=True)
    if result.returncode != 0 or len(result.stdout) != 256:
        raise RuntimeError(result.stderr.decode(errors="replace").strip() or f"Cannot fingerprint {source}")
    return result.stdout


def perceptual_difference(left: bytes, right: bytes) -> float:
    return sum(abs(a - b) for a, b in zip(left, right)) / (255.0 * len(left))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the generation storyboard from six newly created frames, never from source-video frames."
    )
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("frames", type=Path, nargs=6, help="Six new 9:16 frames in story order")
    parser.add_argument("--frame-width", type=int, default=360)
    parser.add_argument("--frame-height", type=int, default=640)
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("Missing required executable: ffmpeg")
    run_dir = args.run_dir.expanduser().resolve()
    sources = [path.expanduser().resolve() for path in args.frames]
    missing = [str(path) for path in sources if not path.exists()]
    if missing:
        raise SystemExit("Missing generation frames:\n" + "\n".join(missing))

    source_analysis = run_dir / "source-analysis.json"
    source_paths: set[Path] = set()
    source_signatures: list[bytes] = []
    if source_analysis.exists():
        analysis = json.loads(source_analysis.read_text(encoding="utf-8"))
        for item in analysis.get("selected_keyframes") or []:
            raw = item.get("path")
            if raw:
                source_paths.add((run_dir / raw).resolve())
        source_signatures = [bytes.fromhex(raw) for raw in analysis.get("source_perceptual_signatures") or []]
    overlap = [str(path) for path in sources if path in source_paths]
    if overlap:
        raise SystemExit(
            "Generation references must be newly generated; source-analysis frames cannot be submitted:\n"
            + "\n".join(overlap)
        )
    perceptual_overlap = []
    if source_signatures:
        for path in sources:
            value = signature(ffmpeg, path)
            closest = min(perceptual_difference(value, source) for source in source_signatures)
            if closest < 0.025:
                perceptual_overlap.append(f"{path} (difference={closest:.4f})")
    if perceptual_overlap:
        raise SystemExit(
            "Generation references appear perceptually copied from source-video frames:\n"
            + "\n".join(perceptual_overlap)
        )

    frame_dir = run_dir / "generation_frames"
    generated_dir = run_dir / "generated_images"
    images_dir = run_dir / "images"
    for directory in (frame_dir, generated_dir, images_dir):
        directory.mkdir(parents=True, exist_ok=True)
    normalized: list[Path] = []
    for index, source in enumerate(sources, start=1):
        destination = frame_dir / f"frame-{index:02d}.jpg"
        normalize(ffmpeg, source, destination, args.frame_width, args.frame_height)
        normalized.append(destination)

    board = generated_dir / "variant-01.png"
    run([
        ffmpeg, "-loglevel", "error", "-y", "-framerate", "1", "-start_number", "1",
        "-i", str(frame_dir / "frame-%02d.jpg"),
        "-vf", "tile=3x2:padding=8:margin=8:color=white", "-frames:v", "1", str(board),
    ])
    shutil.copy2(normalized[0], images_dir / "hook-frame.jpg")
    shutil.copy2(normalized[-1], images_dir / "payoff-frame.jpg")
    manifest = {
        "schema_version": 2,
        "references": [
            {
                "index": 1,
                "role": "storyboard",
                "path": "generated_images/variant-01.png",
                "must_control": ["reading order", "action progression", "pacing"],
                "must_not_copy": ["grid", "gutters", "borders", "panel divisions"],
            },
            {
                "index": 2,
                "role": "hook",
                "path": "images/hook-frame.jpg",
                "must_control": ["opening identity", "scene", "camera side", "visual question"],
                "must_not_copy": ["text", "logo", "watermark"],
            },
            {
                "index": 3,
                "role": "payoff",
                "path": "images/payoff-frame.jpg",
                "must_control": ["final state", "proof", "reaction", "loop image"],
                "must_not_copy": ["text", "logo", "watermark"],
            },
        ],
        "generation_frames": [str(path.relative_to(run_dir)) for path in normalized],
        "source_frames_submitted": False,
    }
    (run_dir / "reference-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
