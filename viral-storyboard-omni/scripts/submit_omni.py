#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import ssl
import stat
import subprocess
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


MODEL = "omni_flash-10s"
ASPECT_RATIO = "9:16"
DEFAULT_BASE_URL = "https://api.lk888.ai/api"


def ssl_context() -> ssl.SSLContext:
    cafile = os.environ.get("SSL_CERT_FILE", "").strip()
    if not cafile:
        try:
            import certifi  # type: ignore
            cafile = certifi.where()
        except ImportError:
            cafile = ""
    return ssl.create_default_context(cafile=cafile or None)


def load_env_file(path: Path | None) -> None:
    if not path:
        return
    if not path.exists():
        raise SystemExit(f"Environment file not found: {path}")
    if os.name == "posix" and stat.S_IMODE(path.stat().st_mode) & 0o077:
        raise SystemExit(f"Environment file must not be readable by group/others (use chmod 600): {path}")
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise RuntimeError(f"Expected JSON object: {path}")
    return value


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def api_request(
    api_key: str,
    method: str,
    endpoint: str,
    base_url: str,
    payload: dict[str, Any] | None = None,
    params: dict[str, Any] | None = None,
    retries: int = 3,
) -> dict[str, Any]:
    url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(
        url,
        data=body,
        method=method,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=120, context=ssl_context()) as response:
                data = json.loads(response.read().decode("utf-8"))
            if data.get("code") not in (None, 200):
                raise RuntimeError(f"API error: {json.dumps(data, ensure_ascii=False)}")
            return data
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"HTTP {error.code}: {detail[:1000]}") from error
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            last_error = error
            if attempt < retries:
                time.sleep(3 * attempt)
    raise RuntimeError(f"Network request failed: {last_error}")


def upload_litterbox(path: Path) -> str:
    if not shutil.which("curl"):
        raise RuntimeError("curl is required for temporary reference uploads")
    base = [
        "curl", "-fsS", "--http1.1", "-F", "reqtype=fileupload", "-F", "time=1h",
        "-F", f"fileToUpload=@{path}", "https://litterbox.catbox.moe/resources/internals/api.php",
    ]
    attempts = [base, ["curl", "--noproxy", "*", *base[1:]]]
    errors: list[str] = []
    for command in attempts:
        result = subprocess.run(command, capture_output=True, text=True, timeout=180)
        url = result.stdout.strip()
        if result.returncode == 0 and url.startswith("https://"):
            return url
        errors.append(result.stderr.strip() or result.stdout.strip())

    # Litterbox intermittently returns HTTP 500 for otherwise valid PNG files.
    # Preserve the original storyboard locally, but upload a high-quality JPEG
    # derivative when that happens so the three-reference contract stays intact.
    if path.suffix.lower() == ".png" and shutil.which("ffmpeg"):
        temporary_name = ""
        try:
            with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as temporary:
                temporary_name = temporary.name
            conversion = subprocess.run(
                [
                    "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-i", str(path), "-frames:v", "1", "-q:v", "2", temporary_name,
                ],
                capture_output=True,
                text=True,
                timeout=180,
            )
            if conversion.returncode == 0:
                fallback = [
                    "curl", "-fsS", "--http1.1", "-F", "reqtype=fileupload", "-F", "time=1h",
                    "-F", f"fileToUpload=@{temporary_name}",
                    "https://litterbox.catbox.moe/resources/internals/api.php",
                ]
                result = subprocess.run(fallback, capture_output=True, text=True, timeout=180)
                url = result.stdout.strip()
                if result.returncode == 0 and url.startswith("https://"):
                    return url
                errors.append(result.stderr.strip() or result.stdout.strip())
            else:
                errors.append(conversion.stderr.strip() or "PNG-to-JPEG fallback conversion failed")
        finally:
            if temporary_name:
                Path(temporary_name).unlink(missing_ok=True)

    # Keep a second public-by-link upload service as a last-resort transport.
    # Catbox occasionally returns sustained 5xx responses for every file in a
    # batch; tmpfiles.org returns a landing URL whose /dl/ form is the raw file.
    fallback = subprocess.run(
        ["curl", "-fsS", "-F", f"file=@{path}", "https://tmpfiles.org/api/v1/upload"],
        capture_output=True,
        text=True,
        timeout=180,
    )
    if fallback.returncode == 0:
        try:
            payload = json.loads(fallback.stdout)
            landing_url = payload["data"]["url"]
            if landing_url.startswith("https://tmpfiles.org/"):
                landing = subprocess.run(
                    ["curl", "-fsSL", landing_url],
                    capture_output=True,
                    text=True,
                    timeout=180,
                )
                match = re.search(r'href="(https://tmpfiles\.org/dl/[^"]+)"', landing.stdout)
                if landing.returncode == 0 and match:
                    return match.group(1)
        except (KeyError, TypeError, json.JSONDecodeError):
            pass
    errors.append(fallback.stderr.strip() or fallback.stdout.strip())
    raise RuntimeError("Reference upload failed: " + " | ".join(errors))


def extract_data(response: dict[str, Any]) -> dict[str, Any]:
    value = response.get("data")
    return value if isinstance(value, dict) else response


def task_id_from(response: dict[str, Any]) -> str:
    data = extract_data(response)
    for key in ("task_id", "id", "任务id", "任务ID"):
        if data.get(key):
            return str(data[key])
    raise RuntimeError(f"Create response has no task ID: {json.dumps(response, ensure_ascii=False)}")


def balance_value(response: dict[str, Any]) -> float | None:
    data = extract_data(response)
    value = data.get("balance")
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def download(url: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=300, context=ssl_context()) as response, path.open("wb") as output:
        shutil.copyfileobj(response, output)


def main() -> None:
    parser = argparse.ArgumentParser(description="Preview or submit a fixed 10-second LK888 Omni Flash task.")
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--env-file", type=Path, default=None)
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--poll-seconds", type=int, default=10)
    parser.add_argument("--timeout-seconds", type=int, default=1800)
    parser.add_argument("--submit", action="store_true", help="Create a paid task. Without this flag, only validate and preview.")
    parser.add_argument("--resume-task", default="", help="Resume polling an existing task ID without uploading or creating another task.")
    parser.add_argument(
        "--reference-mode",
        choices=("full-chain", "storyboard-only"),
        default="full-chain",
        help=(
            "Reference upload policy. full-chain uploads storyboard, entry, and closure. "
            "storyboard-only uploads only the composite storyboard for provider channels limited to one reference image."
        ),
    )
    args = parser.parse_args()

    run_dir = args.run_dir.expanduser().resolve()
    load_env_file(args.env_file.expanduser().resolve() if args.env_file else None)
    package = load_json(run_dir / "ugc_prompts.json")
    if package.get("schema_version") != 3:
        raise SystemExit("Package must use viral-storyboard-omni schema_version 3")
    mode = str(package.get("workflow_mode") or "")
    if mode not in {"creative_adaptation", "faithful_replication"}:
        raise SystemExit("Package workflow_mode is invalid")
    if package.get("model") != MODEL or package.get("aspect_ratio") != ASPECT_RATIO or package.get("duration_seconds") != 10:
        raise SystemExit("Package must target omni_flash-10s, 9:16, and exactly 10 seconds")
    variants = package.get("variants") or []
    if len(variants) != 1:
        raise SystemExit("This skill submits exactly one variant per run")
    variant = variants[0]
    reference_manifest = load_json(run_dir / str(variant.get("reference_manifest") or "reference-manifest.json"))
    if reference_manifest.get("schema_version") != 3 or reference_manifest.get("mode") != mode:
        raise SystemExit("Reference manifest must be schema v3 and match workflow_mode")
    expected_source = mode == "faithful_replication"
    if reference_manifest.get("source_frames_submitted") is not expected_source:
        raise SystemExit("Reference source-frame policy does not match workflow_mode")
    reference_items = reference_manifest.get("references") or []
    roles = [str(item.get("role") or "") for item in reference_items if isinstance(item, dict)]
    if roles != ["storyboard", "entry", "closure"]:
        raise SystemExit("Reference manifest roles must be storyboard, entry, closure")
    references = [run_dir / str(item.get("path") or "") for item in reference_items]
    if len(references) != 3:
        raise SystemExit("Expected exactly three references: storyboard, entry, closure")
    missing = [str(path) for path in references if not path.exists()]
    if missing:
        raise SystemExit("Missing references:\n" + "\n".join(missing))
    selected_references = references if args.reference_mode == "full-chain" else references[:1]
    selected_roles = roles if args.reference_mode == "full-chain" else roles[:1]

    preview = {
        "paid_submission": bool(args.submit),
        "workflow_mode": mode,
        "reference_mode": args.reference_mode,
        "model": MODEL,
        "prompt": variant.get("video_prompt"),
        "params": {"aspect_ratio": ASPECT_RATIO, "images": [str(path) for path in selected_references]},
        "count": 1,
    }
    write_json(run_dir / "submission-preview.json", preview)
    if not args.submit:
        if args.resume_task:
            raise SystemExit("--resume-task requires --submit because it accesses the authenticated provider status API")
        print(json.dumps(preview, ensure_ascii=False, indent=2))
        return

    api_key = os.environ.get("LK888_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Missing LK888_API_KEY")
    state_path = run_dir / "videos" / "video_generation_result.json"
    project_state_path = run_dir / "project-state.json"
    current_balance = balance_value(api_request(api_key, "GET", "/v1/skills/balance", args.base_url))
    if args.resume_task:
        task_id = args.resume_task.strip()
        existing = load_json(state_path) if state_path.exists() else {}
        state = dict(existing)
        state.update({"task_id": task_id, "model": MODEL, "status": "resuming"})
        before = state.get("balance_before")
        print(f"[resume] task={task_id} current_balance={current_balance}", flush=True)
    else:
        if state_path.exists():
            existing = load_json(state_path)
            existing_status = str(existing.get("status") or "").lower()
            if existing.get("task_id") and existing_status not in {"success", "failed", "error", "cancelled", "canceled", "expired"}:
                raise SystemExit(
                    f"Existing unfinished task {existing['task_id']} found. Resume it with "
                    f"--submit --resume-task {existing['task_id']} instead of creating a duplicate."
                )
        before = current_balance
        if before is not None and before <= 0:
            raise SystemExit(f"Insufficient LK888 balance: {before}")
        print(f"[balance] before={before}", flush=True)
        uploads = []
        for index, path in enumerate(selected_references, start=1):
            print(f"[upload] Image {index}: {path.name}", flush=True)
            uploads.append({"role": selected_roles[index - 1], "path": str(path), "url": upload_litterbox(path)})
        payload = {
            "model": MODEL,
            "prompt": variant.get("video_prompt"),
            "params": {"aspect_ratio": ASPECT_RATIO, "images": [item["url"] for item in uploads]},
            "count": 1,
        }
        # Never retry a paid create POST: the provider may accept it even if the response times out.
        create_response = api_request(
            api_key, "POST", "/v1/media/generate", args.base_url, payload=payload, retries=1
        )
        task_id = task_id_from(create_response)
        state = {
            "task_id": task_id,
            "model": MODEL,
            "params": payload["params"],
            "reference_chain": uploads,
            "reference_mode": args.reference_mode,
            "prompt": payload["prompt"],
            "balance_before": before,
            "create_response": create_response,
            "status": "submitted",
        }
        if project_state_path.exists():
            project_state = load_json(project_state_path)
            project_state.update({"stage": "submitted", "latest_task_id": task_id, "next_action": "poll provider task"})
            write_json(project_state_path, project_state)
        print(f"[create] task={task_id}", flush=True)
    write_json(state_path, state)

    deadline = time.monotonic() + max(args.timeout_seconds, 30)
    while True:
        if time.monotonic() >= deadline:
            state.update({"status": "poll_timeout", "poll_timeout_seconds": args.timeout_seconds})
            write_json(state_path, state)
            raise RuntimeError(
                f"Polling timed out for task {task_id}; the provider task may still be running. "
                f"Resume without creating a new task using --submit --resume-task {task_id}."
            )
        raw = api_request(
            api_key, "GET", "/v1/skills/task-status", args.base_url, params={"task_id": task_id}
        )
        status = extract_data(raw)
        current = str(status.get("state") or status.get("status_group") or status.get("status") or "").lower()
        final = bool(status.get("is_final"))
        print(f"[poll] task={task_id} state={current} progress={status.get('progress', '')} final={final}", flush=True)
        state.update({"status_response": raw, "status": current})
        write_json(state_path, state)
        if final or current in {"success", "completed", "succeeded", "failed", "error", "cancelled", "canceled", "expired"}:
            if current in {"failed", "error", "cancelled", "canceled", "expired"} or status.get("error"):
                after = balance_value(api_request(api_key, "GET", "/v1/skills/balance", args.base_url))
                state.update({
                    "status": "failed",
                    "balance_after": after,
                    "estimated_balance_delta": round(float(before) - after, 4) if before is not None and after is not None else None,
                    "provider_error": status.get("error"),
                })
                write_json(state_path, state)
                if project_state_path.exists():
                    project_state = load_json(project_state_path)
                    project_state.update({"stage": "generation_failed", "latest_task_id": task_id, "next_action": "diagnose provider failure"})
                    write_json(project_state_path, project_state)
                raise RuntimeError(f"Task {task_id} failed: {json.dumps(status, ensure_ascii=False)}")
            result_url = status.get("result_url") or status.get("url")
            if not result_url:
                raise RuntimeError(f"Task {task_id} completed without result URL")
            output = run_dir / "videos" / "variant-01.mp4"
            download(str(result_url), output)
            after_response = api_request(api_key, "GET", "/v1/skills/balance", args.base_url)
            after = balance_value(after_response)
            state.update({
                "status": "success",
                "result_url": result_url,
                "output_path": str(output),
                "balance_after": after,
                "estimated_balance_delta": round(float(before) - after, 4) if before is not None and after is not None else None,
            })
            write_json(state_path, state)
            if project_state_path.exists():
                project_state = load_json(project_state_path)
                project_state.update({
                    "stage": "generated", "latest_task_id": task_id,
                    "latest_take": str(output), "next_action": "run technical and visual QA",
                })
                write_json(project_state_path, project_state)
            print(json.dumps({key: state.get(key) for key in ("task_id", "status", "output_path", "balance_before", "balance_after", "estimated_balance_delta")}, indent=2))
            return
        time.sleep(max(args.poll_seconds, 3))


if __name__ == "__main__":
    main()
