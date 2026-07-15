#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


MODEL = "omni_flash-10s"
ASPECT_RATIO = "9:16"
DURATION = 10.0
FUNCTIONS = ("hook", "setup", "trigger", "escalation", "climax", "payoff")


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"Cannot read JSON {path}: {error}") from error
    if not isinstance(value, dict):
        raise SystemExit(f"Expected a JSON object: {path}")
    return value


def text(data: dict[str, Any], key: str, context: str = "") -> str:
    value = str(data.get(key) or "").strip()
    if not value:
        raise SystemExit(f"Missing non-empty field: {context}{key}")
    return value


def items(data: dict[str, Any], key: str, context: str = "") -> list[Any]:
    value = data.get(key)
    if not isinstance(value, list) or not value:
        raise SystemExit(f"Missing non-empty list: {context}{key}")
    return value


def join(values: list[Any]) -> str:
    return "; ".join(str(value).strip().rstrip(".;") for value in values if str(value).strip())


def validate_viral_dna(data: dict[str, Any]) -> None:
    if data.get("schema_version") != 2:
        raise SystemExit("viral-dna.json must use schema_version 2")
    for key in ("source_summary", "viewer_question", "hook", "conflict", "payoff", "core_mechanism", "rhythm"):
        text(data, key, "viral_dna.")
    items(data, "escalation", "viral_dna.")
    items(data, "preserve", "viral_dna.")
    items(data, "mutate", "viral_dna.")
    rules = items(data, "originality_rules", "viral_dna.")
    if not any("identity" in str(rule).lower() or "composition" in str(rule).lower() for rule in rules):
        raise SystemExit("viral_dna.originality_rules must explicitly prevent identity or exact-composition copying")


def validate_creative_plan(data: dict[str, Any], dna: dict[str, Any]) -> None:
    if data.get("schema_version") != 2:
        raise SystemExit("creative-plan.json must use schema_version 2")
    for key in ("variant_title", "new_premise", "new_setting", "new_payoff"):
        text(data, key, "creative_plan.")
    items(data, "new_characters", "creative_plan.")
    items(data, "new_props", "creative_plan.")
    mapping = data.get("mechanism_mapping")
    if not isinstance(mapping, dict):
        raise SystemExit("creative_plan.mechanism_mapping must be an object")
    for key in ("hook", "conflict", "escalation", "payoff"):
        text(mapping, key, "creative_plan.mechanism_mapping.")
    guard = data.get("similarity_guard")
    if not isinstance(guard, dict):
        raise SystemExit("creative_plan.similarity_guard must be an object")
    for key in ("copy_identity", "copy_exact_composition", "copy_caption"):
        if guard.get(key) is not False:
            raise SystemExit(f"creative_plan.similarity_guard.{key} must be false")
    preserved = {str(value).strip().lower() for value in items(data, "preserved_mechanisms", "creative_plan.")}
    if not preserved:
        raise SystemExit("creative_plan.preserved_mechanisms cannot be empty")
    if not any(str(value).strip().lower() in text(dna, "core_mechanism").lower() or
               text(dna, "core_mechanism").lower() in str(value).strip().lower() for value in preserved):
        raise SystemExit("creative_plan must explicitly preserve the viral DNA core mechanism")


def validate_continuity(data: dict[str, Any]) -> dict[str, Any]:
    continuity = data.get("continuity_ledger")
    if not isinstance(continuity, dict):
        raise SystemExit("architecture.continuity_ledger must be an object")
    entities = items(continuity, "entities", "continuity_ledger.")
    props = items(continuity, "props", "continuity_ledger.")
    items(continuity, "spatial_rules", "continuity_ledger.")
    items(continuity, "global_locks", "continuity_ledger.")
    ids: set[str] = set()
    for group_name, group in (("entities", entities), ("props", props)):
        for index, value in enumerate(group, start=1):
            if not isinstance(value, dict):
                raise SystemExit(f"continuity_ledger.{group_name}[{index}] must be an object")
            identifier = text(value, "id", f"continuity_ledger.{group_name}[{index}].")
            if identifier in ids:
                raise SystemExit(f"Duplicate continuity id: {identifier}")
            ids.add(identifier)
            if group_name == "entities":
                items(value, "immutable", f"continuity_ledger.entities[{index}].")
            else:
                if not isinstance(value.get("count"), int) or int(value["count"]) < 0:
                    raise SystemExit(f"continuity_ledger.props[{index}].count must be a non-negative integer")
                text(value, "appearance", f"continuity_ledger.props[{index}].")
    return continuity


def validate_shots(data: dict[str, Any]) -> list[dict[str, Any]]:
    raw_shots = items(data, "shot_contracts", "architecture.")
    if len(raw_shots) != 6:
        raise SystemExit("architecture.shot_contracts must contain exactly six shots")
    normalized: list[dict[str, Any]] = []
    expected_start = 0.0
    previous_state_after: str | None = None
    for index, raw in enumerate(raw_shots, start=1):
        if not isinstance(raw, dict):
            raise SystemExit(f"shot_contracts[{index}] must be an object")
        start = float(raw.get("start"))
        end = float(raw.get("end"))
        if abs(start - expected_start) > 0.001 or end <= start:
            raise SystemExit(f"Shot {index} must be contiguous and have positive duration")
        expected_function = FUNCTIONS[index - 1]
        if text(raw, "dramatic_function", f"shot_contracts[{index}].").lower() != expected_function:
            raise SystemExit(f"Shot {index} dramatic_function must be {expected_function}")
        camera = raw.get("camera")
        if not isinstance(camera, dict):
            raise SystemExit(f"shot_contracts[{index}].camera must be an object")
        for key in ("shot_size", "angle", "movement", "lens"):
            text(camera, key, f"shot_contracts[{index}].camera.")
        for key in ("subject_intent", "blocking", "state_id_before", "state_id_after", "action_start_state", "action", "action_end_state", "audio_cue"):
            text(raw, key, f"shot_contracts[{index}].")
        if previous_state_after is not None and raw["state_id_before"] != previous_state_after:
            raise SystemExit(
                f"Shot {index} state_id_before must equal the previous state_id_after ({previous_state_after})"
            )
        for key in ("environment_anchors", "acceptance_criteria", "forbidden"):
            items(raw, key, f"shot_contracts[{index}].")
        normalized.append({**raw, "start": start, "end": end, "spoken": str(raw.get("spoken") or "").strip()})
        expected_start = end
        previous_state_after = str(raw["state_id_after"])
    if abs(expected_start - DURATION) > 0.001:
        raise SystemExit(f"Final shot must end at {DURATION:.1f}s")
    return normalized


def validate_references(manifest: dict[str, Any], run_dir: Path) -> list[Path]:
    if manifest.get("schema_version") != 2 or manifest.get("source_frames_submitted") is not False:
        raise SystemExit("reference-manifest.json must be schema v2 and prohibit source-frame submission")
    references = manifest.get("references")
    if not isinstance(references, list) or len(references) != 3:
        raise SystemExit("reference-manifest.json must contain exactly three references")
    roles = [str(item.get("role") or "") for item in references if isinstance(item, dict)]
    if roles != ["storyboard", "hook", "payoff"]:
        raise SystemExit("Reference roles must be storyboard, hook, payoff in that order")
    paths = [(run_dir / text(item, "path", "reference.")).resolve() for item in references]
    missing = [str(path) for path in paths if not path.exists()]
    if missing:
        raise SystemExit("Missing reference files:\n" + "\n".join(missing))
    return paths


def shot_sentence(shot: dict[str, Any]) -> str:
    camera = shot["camera"]
    sentence = (
        f"{shot['start']:.1f}-{shot['end']:.1f}s {shot['dramatic_function'].upper()}: "
        f"Intent: {shot['subject_intent']}. State {shot['state_id_before']}: {shot['action_start_state']}. "
        f"Action: {shot['action']}. End state: {shot['action_end_state']}. "
        f"Blocking: {shot['blocking']}. Camera: {camera['shot_size']}, {camera['angle']}, "
        f"{camera['movement']}, {camera['lens']} lens. Anchors: {join(shot['environment_anchors'])}. "
        f"Audio: {shot['audio_cue']}. Acceptance: {join(shot['acceptance_criteria'])}. "
        f"Do not: {join(shot['forbidden'])}."
    )
    if shot.get("spoken"):
        sentence += f" The only spoken words are exactly: \"{shot['spoken']}\"."
    return sentence


def build_prompt(
    architecture: dict[str, Any], dna: dict[str, Any], creative: dict[str, Any],
    manifest: dict[str, Any], shots: list[dict[str, Any]], continuity: dict[str, Any],
) -> str:
    roles = []
    for reference in manifest["references"]:
        roles.append(
            f"Image {reference['index']} is the {reference['role']} reference; it controls "
            f"{join(reference['must_control'])}; never copy {join(reference['must_not_copy'])}"
        )
    entity_locks = [f"{item['id']}: {join(item['immutable'])}" for item in continuity["entities"]]
    prop_locks = [f"{item['id']}: count {item['count']}, {item['appearance']}" for item in continuity["props"]]
    return " ".join([
        "Create one continuous 10-second vertical 9:16 photorealistic candid short-form video with native audio.",
        "REFERENCE ROLES: " + ". ".join(roles) + ". Never display the storyboard grid itself.",
        f"ORIGINALITY: Preserve only this abstract mechanism: {dna['core_mechanism']}. "
        f"Use the new premise: {creative['new_premise'].rstrip('.')}. Do not reproduce source identity, exact composition, captions, logos, or watermark.",
        f"VIEWER QUESTION: {architecture['viewer_question'].rstrip('?')}?",
        f"OPENING MECHANISM: {architecture['opening_mechanism'].rstrip('.')}.",
        f"REVEAL TIMING: {architecture['reveal_timing'].rstrip('.')}.",
        "SHOT CONTRACTS: " + " ".join(shot_sentence(shot) for shot in shots),
        f"VISUAL GRAMMAR: {architecture['visual_grammar'].rstrip('.')}.",
        "CONTINUITY: Entities: " + "; ".join(entity_locks) + ". Props: " + "; ".join(prop_locks)
        + f". Spatial rules: {join(continuity['spatial_rules'])}. Global locks: {join(continuity['global_locks'])}.",
        f"SAFETY: {join(architecture['safety'])}.",
        f"NATIVE AUDIO: {architecture['native_audio'].rstrip('.')}.",
        f"AVOID: {join(architecture['forbidden_drift'])}; captions; subtitles; readable text; logos; packaging copy; "
        "social-media UI; app UI; watermarks; grid; gutters; panel labels.",
    ])


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate v2 creative contracts and compile an Omni Flash package.")
    parser.add_argument("architecture", type=Path)
    parser.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()
    run_dir = args.run_dir.expanduser().resolve()
    architecture = load_json(args.architecture.expanduser().resolve())
    dna = load_json(run_dir / "viral-dna.json")
    creative = load_json(run_dir / "creative-plan.json")
    manifest = load_json(run_dir / "reference-manifest.json")
    if architecture.get("schema_version") != 2:
        raise SystemExit("architecture.json must use schema_version 2")
    validate_viral_dna(dna)
    validate_creative_plan(creative, dna)
    references = validate_references(manifest, run_dir)
    continuity = validate_continuity(architecture)
    shots = validate_shots(architecture)
    for key in ("title", "viewer_question", "opening_mechanism", "reveal_timing", "reference_policy", "visual_grammar", "native_audio"):
        text(architecture, key, "architecture.")
    for key in ("safety", "forbidden_drift"):
        items(architecture, key, "architecture.")

    prompt = build_prompt(architecture, dna, creative, manifest, shots, continuity)
    architecture_record = dict(architecture)
    architecture_record.update({
        "workflow": "viral-storyboard-omni-v2",
        "model": MODEL,
        "aspect_ratio": ASPECT_RATIO,
        "duration_seconds": 10,
        "reference_chain": [str(path.relative_to(run_dir)) for path in references],
        "viral_dna": "viral-dna.json",
        "creative_plan": "creative-plan.json",
    })
    package = {
        "schema_version": 2,
        "batch_label": "viral-dna-shot-contract-omni-flash-10s",
        "model": MODEL,
        "aspect_ratio": ASPECT_RATIO,
        "duration_seconds": 10,
        "variants": [{
            "variant_id": 1,
            "title": architecture["title"],
            "reference_images": [str(path.relative_to(run_dir)) for path in references[1:]],
            "reference_manifest": "reference-manifest.json",
            "viral_dna": dna,
            "creative_plan": creative,
            "shot_contracts": shots,
            "continuity_ledger": continuity,
            "forbidden_drift": architecture["forbidden_drift"],
            "video_prompt": prompt,
        }],
    }
    project_state = {
        "schema_version": 2,
        "stage": "compiled",
        "model": MODEL,
        "accepted_take": None,
        "latest_task_id": None,
        "continuity_ledger": continuity,
        "active_shot_contracts": [shot["id"] for shot in shots],
        "next_action": "preview paid request",
    }
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "request-architecture.json").write_text(json.dumps(architecture_record, ensure_ascii=False, indent=2), encoding="utf-8")
    (run_dir / "ugc_prompts.json").write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
    (run_dir / "project-state.json").write_text(json.dumps(project_state, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": "valid", "schema_version": 2, "model": MODEL, "aspect_ratio": ASPECT_RATIO,
        "duration_seconds": 10, "references": 3, "shots": 6,
        "package": str(run_dir / "ugc_prompts.json"),
    }, indent=2))


if __name__ == "__main__":
    main()
