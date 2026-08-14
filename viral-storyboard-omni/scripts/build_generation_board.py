#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


MODES = ("creative_adaptation", "faithful_replication")


def run(command: list[str]) -> None:
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())


def load(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"Cannot read JSON {path}: {error}") from error
    if not isinstance(value, dict):
        raise SystemExit(f"Expected JSON object: {path}")
    return value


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


def reference_contract(mode: str) -> list[dict[str, Any]]:
    common = [
        {
            "index": 1, "role": "storyboard", "classification": "binding",
            "path": "generated_images/variant-01.png",
            "must_control": ["reading order", "shot progression", "timing anchors"],
            "must_not_render": ["grid", "gutters", "borders", "panel divisions"],
        },
        {
            "index": 2, "role": "entry", "classification": "binding",
            "path": "images/entry-frame.jpg",
            "must_control": ["opening state", "scene", "camera side", "subject and prop placement"],
            "must_not_render": ["source captions", "logo", "watermark", "platform UI"],
        },
        {
            "index": 3, "role": "closure", "classification": "binding",
            "path": "images/closure-frame.jpg",
            "must_control": ["final state", "composition", "proof or closure", "subject and prop placement"],
            "must_not_render": ["source captions", "logo", "watermark", "platform UI"],
        },
    ]
    if mode == "creative_adaptation":
        common[0]["may_learn"] = ["abstract pacing", "relative beat order", "new product assembly progression"]
        common[0]["must_not_copy"] = ["source identities", "exact source compositions", "protected text"]
        common[1]["may_learn"] = ["opening product identity", "component appearance", "initial product state"]
        common[1]["must_not_copy"] = ["reference hands", "reference table", "captions", "logos", "watermarks"]
        common[2]["may_learn"] = ["final product identity", "completed geometry", "final product state"]
        common[2]["must_not_copy"] = ["reference hands", "reference table", "captions", "logos", "watermarks"]
    else:
        for item in common:
            item["may_learn"] = ["exact source staging permitted by the rights confirmation"]
            item["must_not_copy"] = ["unrequested text artifacts", "platform UI", "watermarks"]
    return common


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a six- or nine-frame generation board for creative or faithful replication.")
    parser.add_argument("run_dir", type=Path)
    parser.add_argument(
        "frames", type=Path, nargs="*",
        help="Creative mode: exactly six or nine newly created frames. Faithful mode: omit to use source keyframes directly.",
    )
    parser.add_argument("--mode", choices=MODES, required=True)
    parser.add_argument("--frame-width", type=int, default=360)
    parser.add_argument("--frame-height", type=int, default=640)
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("Missing required executable: ffmpeg")
    run_dir = args.run_dir.expanduser().resolve()
    analysis = load(run_dir / "source-analysis.json")
    transcript = load(run_dir / "transcript.json")
    if analysis.get("schema_version") != 3 or analysis.get("mode") != args.mode:
        raise SystemExit("source-analysis.json must be schema v3 and match --mode")
    if not analysis.get("source_rights_confirmed"):
        raise SystemExit("Source-rights confirmation is missing")
    if transcript.get("status") != "complete" or transcript.get("required") is not True:
        raise SystemExit("Mandatory local Whisper transcription did not complete")

    if args.mode == "faithful_replication" and not args.frames:
        raw_paths = [item.get("path") for item in analysis.get("selected_keyframes") or []]
        sources = [(run_dir / str(path)).resolve() for path in raw_paths if path]
    else:
        sources = [path.expanduser().resolve() for path in args.frames]
    if len(sources) not in {6, 9}:
        raise SystemExit("Exactly six or nine representative storyboard frames are required")
    missing = [str(path) for path in sources if not path.exists()]
    if missing:
        raise SystemExit("Missing generation frames:\n" + "\n".join(missing))

    source_paths = {
        (run_dir / str(item["path"])).resolve()
        for item in analysis.get("selected_keyframes") or [] if item.get("path")
    }
    source_signatures = [bytes.fromhex(raw) for raw in analysis.get("source_perceptual_signatures") or []]
    if args.mode == "creative_adaptation":
        overlap = [str(path) for path in sources if path in source_paths]
        if overlap:
            raise SystemExit("Creative mode cannot submit source-analysis frames:\n" + "\n".join(overlap))
        perceptual_overlap = []
        if source_signatures:
            for path in sources:
                closest = min(perceptual_difference(signature(ffmpeg, path), value) for value in source_signatures)
                if closest < 0.025:
                    perceptual_overlap.append(f"{path} (difference={closest:.4f})")
        if perceptual_overlap:
            raise SystemExit("Creative frames appear copied from source frames:\n" + "\n".join(perceptual_overlap))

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
    grid = "3x2" if len(normalized) == 6 else "3x3"
    run([
        ffmpeg, "-loglevel", "error", "-y", "-framerate", "1", "-start_number", "1",
        "-i", str(frame_dir / "frame-%02d.jpg"),
        "-vf", f"tile={grid}:padding=8:margin=8:color=white", "-frames:v", "1", str(board),
    ])
    shutil.copy2(normalized[0], images_dir / "entry-frame.jpg")
    shutil.copy2(normalized[-1], images_dir / "closure-frame.jpg")
    manifest = {
        "schema_version": 3,
        "mode": args.mode,
        "source_rights_confirmed": True,
        "reference_policy": "abstract-only" if args.mode == "creative_adaptation" else "faithful-binding",
        "references": reference_contract(args.mode),
        "excluded_references": ["analysis_images/source-board.png"] if args.mode == "creative_adaptation" else [],
        "generation_frames": [str(path.relative_to(run_dir)) for path in normalized],
        "storyboard_panel_count": len(normalized),
        "storyboard_grid": grid,
        "source_frames_submitted": args.mode == "faithful_replication",
    }
    (run_dir / "reference-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
