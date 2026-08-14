#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any


ROLE_TARGETS = (
    ("entry", 0.05),
    ("context", 0.20),
    ("development-a", 0.36),
    ("development-b", 0.54),
    ("value", 0.74),
    ("closure", 0.94),
)

MODES = ("creative_adaptation", "faithful_replication")


def run(command: list[str], binary: bool = False) -> str | bytes:
    result = subprocess.run(command, capture_output=True, text=not binary)
    if result.returncode != 0:
        stderr = result.stderr if isinstance(result.stderr, str) else result.stderr.decode(errors="replace")
        stdout = result.stdout if isinstance(result.stdout, str) else result.stdout.decode(errors="replace")
        raise RuntimeError(stderr.strip() or stdout.strip())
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
    ])
    return float(str(raw).strip())


def frame_signature(ffmpeg: str, frame: Path) -> bytes:
    raw = run([
        ffmpeg, "-loglevel", "error", "-i", str(frame), "-vf", "scale=16:16,format=gray",
        "-frames:v", "1", "-f", "rawvideo", "pipe:1",
    ], binary=True)
    value = bytes(raw)
    if len(value) != 256:
        raise RuntimeError(f"Could not calculate frame signature: {frame}")
    return value


def difference(left: bytes, right: bytes) -> float:
    return sum(abs(a - b) for a, b in zip(left, right)) / (255.0 * len(left))


def extract_candidates(
    ffmpeg: str, video: Path, output: Path, start: float, window: float, fps: float,
    width: int, height: int,
) -> list[dict[str, Any]]:
    candidate_dir = output / "analysis" / "candidates"
    candidate_dir.mkdir(parents=True, exist_ok=True)
    for old in candidate_dir.glob("candidate-*.jpg"):
        old.unlink()
    scale_filter = (
        f"fps={fps},scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height}"
    )
    run([
        ffmpeg, "-loglevel", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{window:.3f}",
        "-i", str(video), "-vf", scale_filter, "-q:v", "2", str(candidate_dir / "candidate-%04d.jpg"),
    ])
    paths = sorted(candidate_dir.glob("candidate-*.jpg"))
    if len(paths) < 6:
        raise SystemExit("The selected window produced fewer than six candidate frames")
    signatures = [frame_signature(ffmpeg, path) for path in paths]
    result: list[dict[str, Any]] = []
    for index, (path, signature) in enumerate(zip(paths, signatures)):
        offset = min(index / fps, window)
        previous = signatures[index - 1] if index else signature
        following = signatures[index + 1] if index + 1 < len(signatures) else signature
        motion = (difference(previous, signature) + difference(signature, following)) / 2
        novelty = difference(previous, signature) if index else 0.0
        result.append({
            "path": path,
            "offset": round(offset, 3),
            "timestamp": round(start + offset, 3),
            "motion_score": round(motion, 5),
            "novelty_score": round(novelty, 5),
            "signature": signature,
        })
    return result


def select_roles(candidates: list[dict[str, Any]], window: float, min_gap: float) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    fractions = [fraction for _, fraction in ROLE_TARGETS]
    for role_index, (role, fraction) in enumerate(ROLE_TARGETS):
        target = window * fraction
        lower = 0.0 if role_index == 0 else window * (fractions[role_index - 1] + fraction) / 2
        upper = window if role_index + 1 == len(fractions) else window * (fraction + fractions[role_index + 1]) / 2
        radius = max(target - lower, upper - target, min_gap)
        eligible = [
            item for item in candidates
            if lower <= float(item["offset"]) <= upper
            and all(abs(float(item["offset"]) - float(chosen["offset"])) >= min_gap for chosen in selected)
        ]
        if not eligible:
            eligible = [
                item for item in candidates
                if float(item["offset"]) > (float(selected[-1]["offset"]) if selected else -1.0)
                and all(abs(float(item["offset"]) - float(chosen["offset"])) >= min_gap for chosen in selected)
            ]
        if not eligible:
            raise SystemExit("Could not choose six distinct semantic keyframes; reduce --min-gap")
        def score(item: dict[str, Any]) -> float:
            position = max(0.0, 1.0 - abs(float(item["offset"]) - target) / max(radius, 0.001))
            return position * 0.50 + float(item["motion_score"]) * 0.30 + float(item["novelty_score"]) * 0.20
        winner = max(eligible, key=score)
        selected.append({**winner, "role": role, "selection_score": round(score(winner), 5)})
    return selected


def find_whisper_cli(explicit: str) -> str | None:
    candidates = [
        explicit,
        os.environ.get("WHISPER_CPP_BIN", ""),
        "whisper-cli",
        "/opt/homebrew/bin/whisper-cli",
        "/usr/local/bin/whisper-cli",
    ]
    for candidate in candidates:
        if not candidate:
            continue
        path = shutil.which(candidate) or (candidate if Path(candidate).exists() else None)
        if path:
            return str(path)
    return None


def find_whisper_model(explicit: str) -> str | None:
    candidates = [explicit, os.environ.get("WHISPER_CPP_MODEL", "")]
    cache = Path.home() / ".cache" / "whisper.cpp"
    candidates.extend(str(cache / name) for name in (
        "ggml-large-v3-turbo.bin", "ggml-large-v3.bin", "ggml-medium.bin",
        "ggml-small.bin", "ggml-base.bin",
    ))
    candidates.extend((
        "/opt/homebrew/share/whisper-cpp/models/ggml-base.bin",
        "/usr/local/share/whisper-cpp/models/ggml-base.bin",
    ))
    for candidate in candidates:
        if candidate and Path(candidate).expanduser().is_file():
            return str(Path(candidate).expanduser().resolve())
    return None


def transcribe(
    ffmpeg: str, video: Path, output: Path, start: float, window: float,
    whisper_cli: str, whisper_model: str, language: str,
) -> dict[str, Any]:
    transcript_path = output / "transcript.json"
    cli = find_whisper_cli(whisper_cli)
    model = find_whisper_model(whisper_model)
    if not cli or not model:
        raise SystemExit(
            "Mandatory local Whisper ASR is unavailable. Install whisper-cli and a local ggml model, "
            "or set WHISPER_CPP_BIN and WHISPER_CPP_MODEL. Network model downloads are not used."
        )
    with tempfile.TemporaryDirectory(prefix="viral-omni-asr-") as temp:
        wav = Path(temp) / "audio.wav"
        prefix = Path(temp) / "transcript"
        run([
            ffmpeg, "-loglevel", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{window:.3f}",
            "-i", str(video), "-vn", "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", str(wav),
        ])
        command = [cli, "-m", str(Path(model).expanduser()), "-f", str(wav), "-oj", "-of", str(prefix)]
        if language and language != "auto":
            command.extend(["-l", language])
        run(command)
        raw_path = Path(str(prefix) + ".json")
        raw = json.loads(raw_path.read_text(encoding="utf-8"))
    segments = []
    for item in raw.get("transcription") or raw.get("segments") or []:
        offsets = item.get("offsets") or {}
        start_ms = offsets.get("from", item.get("start", 0))
        end_ms = offsets.get("to", item.get("end", 0))
        if isinstance(start_ms, float) and start_ms < 1000:
            start_ms *= 1000
            end_ms *= 1000
        segments.append({
            "start": round(float(start_ms) / 1000, 3),
            "end": round(float(end_ms) / 1000, 3),
            "text": str(item.get("text") or "").strip(),
        })
    value = {
        "status": "complete", "required": True, "engine": "whisper.cpp", "model": str(Path(model).expanduser()),
        "language": raw.get("result", {}).get("language") or language,
        "segments": segments, "text": " ".join(item["text"] for item in segments).strip(),
    }
    transcript_path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a reference video with mandatory local Whisper and build a six-frame evidence board.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mode", choices=MODES, required=True)
    parser.add_argument(
        "--confirm-source-rights", action="store_true",
        help="Confirm that the source may be analyzed and transformed/reproduced for this workflow.",
    )
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--window", type=float, default=10.0)
    parser.add_argument("--candidate-fps", type=float, default=3.0)
    parser.add_argument("--min-gap", type=float, default=0.65)
    parser.add_argument("--frame-width", type=int, default=360)
    parser.add_argument("--frame-height", type=int, default=640)
    parser.add_argument("--whisper-cli", default="")
    parser.add_argument("--whisper-model", default="")
    parser.add_argument("--language", default="auto")
    args = parser.parse_args()

    if not args.confirm_source_rights:
        raise SystemExit("Source-rights confirmation is required: add --confirm-source-rights after user confirmation")

    video = args.video.expanduser().resolve()
    if not video.exists():
        raise SystemExit(f"Video not found: {video}")
    if args.start < 0 or args.window <= 0 or args.candidate_fps <= 0 or args.min_gap < 0:
        raise SystemExit("Invalid start, window, candidate FPS, or minimum gap")
    ffmpeg = require_tool("ffmpeg")
    ffprobe = require_tool("ffprobe")
    duration = probe_duration(ffprobe, video)
    if args.start >= duration:
        raise SystemExit(f"--start {args.start} is outside the {duration:.3f}s video")
    window = min(args.window, duration - args.start)
    if window < 2:
        raise SystemExit("Selected window must be at least 2 seconds")

    output = args.output.expanduser().resolve()
    analysis_frames = output / "analysis" / "keyframes"
    analysis_images = output / "analysis_images"
    analysis_frames.mkdir(parents=True, exist_ok=True)
    analysis_images.mkdir(parents=True, exist_ok=True)
    candidates = extract_candidates(
        ffmpeg, video, output, args.start, window, args.candidate_fps,
        args.frame_width, args.frame_height,
    )
    selected = select_roles(candidates, window, args.min_gap)
    for old in analysis_frames.glob("frame-*.jpg"):
        old.unlink()
    for index, item in enumerate(selected, start=1):
        destination = analysis_frames / f"frame-{index:02d}.jpg"
        shutil.copy2(item["path"], destination)
        item["path"] = str(destination.relative_to(output))
        item.pop("signature", None)
    board = analysis_images / "source-board.png"
    run([
        ffmpeg, "-loglevel", "error", "-y", "-framerate", "1", "-start_number", "1",
        "-i", str(analysis_frames / "frame-%02d.jpg"),
        "-vf", "tile=3x2:padding=8:margin=8:color=white", "-frames:v", "1", str(board),
    ])
    transcript = transcribe(
        ffmpeg, video, output, args.start, window,
        args.whisper_cli, args.whisper_model, args.language,
    )
    manifest = {
        "schema_version": 3,
        "mode": args.mode,
        "source_rights_confirmed": True,
        "source_video": str(video),
        "source_duration_seconds": round(duration, 3),
        "selected_start_seconds": args.start,
        "selected_window_seconds": round(window, 3),
        "selection_method": "six representative temporal anchors plus grayscale motion and novelty scoring",
        "candidate_fps": args.candidate_fps,
        "selected_keyframes": selected,
        "source_perceptual_signatures": [item["signature"].hex() for item in candidates],
        "analysis_storyboard": str(board.relative_to(output)),
        "generation_references_created": False,
        "source_frames_may_be_generation_references": args.mode == "faithful_replication",
        "source_frames_must_not_be_submitted": args.mode == "creative_adaptation",
        "transcript": "transcript.json",
        "asr_status": transcript["status"],
        "asr_required": True,
        "next_required_artifact": "source-segments.json",
    }
    (output / "source-analysis.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
