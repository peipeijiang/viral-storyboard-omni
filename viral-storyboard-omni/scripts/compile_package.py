#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


MODEL = "omni_flash-10s"
ASPECT_RATIO = "9:16"
DURATION = 10.0
MODES = ("creative_adaptation", "faithful_replication")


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


def items(data: dict[str, Any], key: str, context: str = "", allow_empty: bool = False) -> list[Any]:
    value = data.get(key)
    if not isinstance(value, list) or (not value and not allow_empty):
        qualifier = "list" if allow_empty else "non-empty list"
        raise SystemExit(f"Missing {qualifier}: {context}{key}")
    return value


def join(values: list[Any]) -> str:
    return "; ".join(str(value).strip().rstrip(".;") for value in values if str(value).strip())


def validate_source_gate(run_dir: Path, mode: str) -> None:
    analysis = load_json(run_dir / "source-analysis.json")
    transcript = load_json(run_dir / "transcript.json")
    if analysis.get("schema_version") != 3 or analysis.get("mode") != mode:
        raise SystemExit("source-analysis.json must be schema v3 and match architecture.mode")
    if analysis.get("source_rights_confirmed") is not True:
        raise SystemExit("Source-rights confirmation is required")
    if analysis.get("asr_required") is not True or analysis.get("asr_status") != "complete":
        raise SystemExit("source-analysis.json must record completed mandatory ASR")
    if transcript.get("status") != "complete" or transcript.get("required") is not True:
        raise SystemExit("transcript.json must come from a completed mandatory local Whisper run")


def validate_attention_profile(data: dict[str, Any]) -> None:
    if data.get("schema_version") != 3:
        raise SystemExit("viral-dna.json must use schema_version 3")
    archetypes = {
        "narrative", "tutorial", "demonstration", "transformation", "comparison",
        "reveal", "testimonial", "talking-head", "showcase", "montage", "performance",
        "comedy", "reaction", "ambient-loop", "hybrid", "other",
    }
    if text(data, "video_archetype", "viral_dna.").lower() not in archetypes:
        raise SystemExit("viral_dna.video_archetype is unsupported")
    for key in (
        "source_summary", "entry_signal", "viewer_contract", "progression_engine",
        "value_delivery", "temporal_pattern", "core_mechanism",
    ):
        text(data, key, "viral_dna.")
    items(data, "retention_devices", "viral_dna.")
    items(data, "evidence", "viral_dna.")
    for key in ("tension", "escalation", "closure_strategy"):
        value = data.get(key)
        if not isinstance(value, dict):
            raise SystemExit(f"viral_dna.{key} must be an object")
    if not isinstance(data["tension"].get("present"), bool):
        raise SystemExit("viral_dna.tension.present must be boolean")
    if not isinstance(data["escalation"].get("present"), bool):
        raise SystemExit("viral_dna.escalation.present must be boolean")
    text(data["closure_strategy"], "type", "viral_dna.closure_strategy.")
    text(data["closure_strategy"], "rationale", "viral_dna.closure_strategy.")
    if data.get("transcript_used") is not True:
        raise SystemExit("viral_dna.transcript_used must be true because local Whisper is mandatory")


def validate_creative_plan(data: dict[str, Any], dna: dict[str, Any]) -> None:
    if data.get("schema_version") != 3 or data.get("mode") != "creative_adaptation":
        raise SystemExit("creative-plan.json must be schema v3 creative_adaptation")
    for key in ("variant_title", "new_premise", "new_setting", "new_value_delivery"):
        text(data, key, "creative_plan.")
    for key in ("new_characters", "new_props", "preserved_mechanisms", "authorized_inspirations"):
        items(data, key, "creative_plan.", allow_empty=key in {"new_characters", "new_props"})
    guard = data.get("similarity_guard")
    if not isinstance(guard, dict):
        raise SystemExit("creative_plan.similarity_guard must be an object")
    for key in ("copy_identity", "copy_exact_composition", "copy_caption", "use_source_frames"):
        if guard.get(key) is not False:
            raise SystemExit(f"creative_plan.similarity_guard.{key} must be false")
    core = text(dna, "core_mechanism").lower()
    preserved = [str(value).strip().lower() for value in data["preserved_mechanisms"]]
    if not any(value in core or core in value for value in preserved):
        raise SystemExit("creative_plan must explicitly preserve the Viral DNA core mechanism")


def validate_source_segments(data: dict[str, Any]) -> None:
    if data.get("schema_version") != 3 or data.get("mode") != "faithful_replication":
        raise SystemExit("source-segments.json must be schema v3 faithful_replication")
    segments = items(data, "segments", "source_segments.")
    expected = 0.0
    for index, segment in enumerate(segments, start=1):
        if not isinstance(segment, dict):
            raise SystemExit(f"source_segments.segments[{index}] must be an object")
        start = float(segment.get("start"))
        end = float(segment.get("end"))
        if abs(start - expected) > 0.001 or end <= start:
            raise SystemExit(f"Source segment {index} must be contiguous and have positive duration")
        for key in (
            "function", "visual", "framing_composition", "camera", "subject_action",
            "blocking", "product_prop_relationship", "lighting_color", "edit_rhythm",
            "sound_music", "speech_text", "emotional_state", "production_purpose",
            "start_state", "end_state",
        ):
            text(segment, key, f"source_segments.segments[{index}].")
        speech_timing = segment.get("speech_timing")
        if not isinstance(speech_timing, dict):
            raise SystemExit(f"source_segments.segments[{index}].speech_timing must be an object")
        text(speech_timing, "speaker", f"source_segments.segments[{index}].speech_timing.")
        if str(segment["speech_text"]).strip().lower() != "none":
            speech_start = float(speech_timing.get("start"))
            speech_end = float(speech_timing.get("end"))
            if speech_start < start or speech_end > end or speech_end <= speech_start:
                raise SystemExit(f"Source segment {index} speech timing must fit inside the segment")
        for key in ("must_keep", "may_change", "forbidden_changes"):
            items(segment, key, f"source_segments.segments[{index}].", allow_empty=key == "may_change")
        expected = end
    if abs(expected - DURATION) > 0.001:
        raise SystemExit("source-segments.json must cover exactly 0.0-10.0 seconds")


def validate_continuity(data: dict[str, Any]) -> dict[str, Any]:
    continuity = data.get("continuity_ledger")
    if not isinstance(continuity, dict):
        raise SystemExit("architecture.continuity_ledger must be an object")
    entities = items(continuity, "entities", "continuity_ledger.", allow_empty=True)
    props = items(continuity, "props", "continuity_ledger.", allow_empty=True)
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
    if not 1 <= len(raw_shots) <= 12:
        raise SystemExit("architecture.shot_contracts must contain 1-12 source-aligned shots")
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
        camera = raw.get("camera")
        if not isinstance(camera, dict):
            raise SystemExit(f"shot_contracts[{index}].camera must be an object")
        for key in ("shot_size", "angle", "movement", "lens"):
            text(camera, key, f"shot_contracts[{index}].camera.")
        for key in (
            "id", "function", "subject_intent", "blocking", "state_id_before", "state_id_after",
            "action_start_state", "action", "action_end_state", "effects", "rhythm", "transition",
            "audio_cue",
        ):
            text(raw, key, f"shot_contracts[{index}].")
        if previous_state_after is not None and raw["state_id_before"] != previous_state_after:
            raise SystemExit(f"Shot {index} state_id_before must equal previous state_id_after")
        for key in (
            "source_segment_ids", "environment_anchors", "acceptance_criteria", "must_keep", "forbidden",
        ):
            items(raw, key, f"shot_contracts[{index}].")
        items(raw, "may_change", f"shot_contracts[{index}].", allow_empty=True)
        spoken = raw.get("spoken")
        if spoken not in (None, "") and not isinstance(spoken, (str, dict)):
            raise SystemExit(f"shot_contracts[{index}].spoken must be a string, object, or empty")
        if isinstance(spoken, dict):
            for key in ("text", "speaker", "delivery"):
                text(spoken, key, f"shot_contracts[{index}].spoken.")
            spoken_start = float(spoken.get("start"))
            spoken_end = float(spoken.get("end"))
            if spoken_start < start or spoken_end > end or spoken_end <= spoken_start:
                raise SystemExit(f"Shot {index} spoken timing must fit inside the shot")
        normalized.append({**raw, "start": start, "end": end})
        expected_start = end
        previous_state_after = str(raw["state_id_after"])
    if abs(expected_start - DURATION) > 0.001:
        raise SystemExit(f"Final shot must end at {DURATION:.1f}s")
    return normalized


def validate_component_events(data: dict[str, Any], shots: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Validate one-time installation events for cumulative assembly videos."""
    ledger = items(data, "component_event_ledger", "architecture.")
    shot_ids = {shot["id"] for shot in shots}
    component_ids: set[str] = set()
    aliases: set[str] = set()
    installed_by_shot: dict[str, set[str]] = {shot["id"]: set() for shot in shots}
    normalized: list[dict[str, Any]] = []

    for index, raw in enumerate(ledger, start=1):
        if not isinstance(raw, dict):
            raise SystemExit(f"component_event_ledger[{index}] must be an object")
        component_id = text(raw, "component_id", f"component_event_ledger[{index}].")
        label = text(raw, "label", f"component_event_ledger[{index}].")
        install_shot = text(raw, "install_shot", f"component_event_ledger[{index}].")
        if component_id in component_ids:
            raise SystemExit(f"Duplicate component installation event: {component_id}")
        if install_shot not in shot_ids:
            raise SystemExit(f"Unknown install_shot for {component_id}: {install_shot}")
        if raw.get("installation_count") != 1:
            raise SystemExit(f"{component_id}.installation_count must equal exactly 1")
        raw_aliases = items(raw, "aliases", f"component_event_ledger[{index}].")
        normalized_aliases: list[str] = []
        for alias in raw_aliases:
            key = str(alias).strip().lower()
            if not key:
                raise SystemExit(f"Empty alias in component_event_ledger[{index}]")
            if key in aliases:
                raise SystemExit(f"Component alias assigned to multiple physical modules: {alias}")
            aliases.add(key)
            normalized_aliases.append(str(alias).strip())
        component_ids.add(component_id)
        installed_by_shot[install_shot].add(component_id)
        normalized.append({
            **raw,
            "component_id": component_id,
            "label": label,
            "install_shot": install_shot,
            "aliases": normalized_aliases,
        })

    installed_so_far: set[str] = set()
    for index, shot in enumerate(shots, start=1):
        new_ids = {str(value).strip() for value in items(
            shot, "new_component_ids", f"shot_contracts[{index}].", allow_empty=True
        ) if str(value).strip()}
        already_ids = {str(value).strip() for value in items(
            shot, "already_installed_ids", f"shot_contracts[{index}].", allow_empty=True
        ) if str(value).strip()}
        unknown = (new_ids | already_ids) - component_ids
        if unknown:
            raise SystemExit(f"Shot {shot['id']} references unknown component ids: {', '.join(sorted(unknown))}")
        if new_ids != installed_by_shot[shot["id"]]:
            raise SystemExit(
                f"Shot {shot['id']} new_component_ids must exactly match its ledger install events"
            )
        if already_ids != installed_so_far:
            raise SystemExit(
                f"Shot {shot['id']} already_installed_ids must exactly equal all prior installed components"
            )
        if new_ids & installed_so_far:
            raise SystemExit(f"Shot {shot['id']} attempts to reinstall a component")
        installed_so_far.update(new_ids)
    if installed_so_far != component_ids:
        raise SystemExit("Every component ledger item must be installed exactly once")
    return normalized


def validate_faithful_alignment(
    source_segments: dict[str, Any], shots: list[dict[str, Any]], authorized_mutations: list[Any],
) -> None:
    authorized = {str(value).strip().lower() for value in authorized_mutations if str(value).strip()}
    segments = source_segments["segments"]
    source_ids = {text(segment, "id", "source_segment.") for segment in segments}
    referenced_ids = {
        str(value).strip()
        for shot in shots for value in shot["source_segment_ids"] if str(value).strip()
    }
    missing = sorted(source_ids - referenced_ids)
    unknown = sorted(referenced_ids - source_ids)
    if missing:
        raise SystemExit("Faithful architecture does not cover source segments: " + ", ".join(missing))
    if unknown:
        raise SystemExit("Faithful architecture references unknown source segments: " + ", ".join(unknown))
    declared_changes: list[str] = []
    for segment in segments:
        declared_changes.extend(str(value).strip() for value in segment["may_change"] if str(value).strip())
    for shot in shots:
        declared_changes.extend(str(value).strip() for value in shot["may_change"] if str(value).strip())
    unauthorized = sorted({value for value in declared_changes if value.lower() not in authorized})
    if unauthorized:
        raise SystemExit(
            "Faithful may_change entries must exactly match architecture.authorized_mutations: "
            + ", ".join(unauthorized)
        )


def validate_references(manifest: dict[str, Any], run_dir: Path, mode: str) -> list[Path]:
    if manifest.get("schema_version") != 3 or manifest.get("mode") != mode:
        raise SystemExit("reference-manifest.json must be schema v3 and match architecture.mode")
    expected_source = mode == "faithful_replication"
    if manifest.get("source_frames_submitted") is not expected_source:
        raise SystemExit("reference-manifest source-frame policy does not match the selected mode")
    references = manifest.get("references")
    if not isinstance(references, list) or len(references) != 3:
        raise SystemExit("reference-manifest.json must contain exactly three references")
    roles = [str(item.get("role") or "") for item in references if isinstance(item, dict)]
    if roles != ["storyboard", "entry", "closure"]:
        raise SystemExit("Reference roles must be storyboard, entry, closure in that order")
    for index, item in enumerate(references, start=1):
        if item.get("classification") not in {"binding", "inspiration-only", "excluded"}:
            raise SystemExit(f"Reference {index} requires an explicit classification")
        for key in ("must_control", "must_not_render", "may_learn", "must_not_copy"):
            items(item, key, f"reference[{index}].")
    paths = [(run_dir / text(item, "path", "reference.")).resolve() for item in references]
    missing = [str(path) for path in paths if not path.exists()]
    if missing:
        raise SystemExit("Missing reference files:\n" + "\n".join(missing))
    return paths


def spoken_sentence(value: Any) -> str:
    if not value:
        return "No spoken words."
    if isinstance(value, str):
        return f'The only spoken words are exactly: "{value.strip()}".'
    required = [str(value.get(key) or "").strip() for key in ("text", "speaker", "delivery")]
    if not all(required):
        raise SystemExit("spoken object requires text, speaker, and delivery")
    timing = ""
    if value.get("start") is not None and value.get("end") is not None:
        timing = f" from {float(value['start']):.1f}s to {float(value['end']):.1f}s"
    return f'{required[1]} says exactly "{required[0]}"{timing}, delivered {required[2]}.'


def shot_sentence(shot: dict[str, Any]) -> str:
    camera = shot["camera"]
    return (
        f"{shot['start']:.1f}-{shot['end']:.1f}s {shot['function'].upper()} "
        f"(source segments {join(shot['source_segment_ids'])}): Intent: {shot['subject_intent']}. "
        f"Start state {shot['state_id_before']}: {shot['action_start_state']}. "
        f"Already installed and forbidden to reinstall: {join(shot.get('already_installed_ids', [])) or 'none'}. "
        f"New physical modules installed exactly once in this shot: {join(shot.get('new_component_ids', [])) or 'none'}. "
        f"Action: {shot['action']}. "
        f"End state {shot['state_id_after']}: {shot['action_end_state']}. Blocking: {shot['blocking']}. "
        f"Camera: {camera['shot_size']}, {camera['angle']}, {camera['movement']}, {camera['lens']} lens. "
        f"Effects: {shot['effects']}. Rhythm: {shot['rhythm']}. Transition: {shot['transition']}. "
        f"Environment anchors: {join(shot['environment_anchors'])}. Audio: {shot['audio_cue']}. "
        f"{spoken_sentence(shot.get('spoken'))} KEEP: {join(shot['must_keep'])}. "
        f"Allowed changes: {join(shot['may_change']) or 'none'}. Acceptance: {join(shot['acceptance_criteria'])}. "
        f"FORBIDDEN: {join(shot['forbidden'])}."
    )


def build_prompt(
    architecture: dict[str, Any], dna: dict[str, Any], creative: dict[str, Any] | None,
    manifest: dict[str, Any], shots: list[dict[str, Any]], continuity: dict[str, Any],
    component_events: list[dict[str, Any]], mode: str,
) -> str:
    roles = []
    for reference in manifest["references"]:
        roles.append(
            f"Image {reference['index']} ({reference['role']}) is {reference['classification']}; "
            f"it controls {join(reference['must_control'])}; learn only {join(reference['may_learn'])}; "
            f"never render {join(reference['must_not_render'])}; never copy {join(reference['must_not_copy'])}"
        )
    entity_locks = [f"{item['id']}: {join(item['immutable'])}" for item in continuity["entities"]]
    prop_locks = [f"{item['id']}: count {item['count']}, {item['appearance']}" for item in continuity["props"]]
    if mode == "creative_adaptation":
        mode_instruction = (
            f"CREATIVE ADAPTATION: Preserve only this abstract mechanism: {dna['core_mechanism']}. "
            f"Implement the substantially new premise: {creative['new_premise'].rstrip('.')}. "
            "Do not reproduce source identity, exact composition, protected text, captions, logos, UI, or watermark."
        )
    else:
        authorized = join(architecture["authorized_mutations"])
        mode_instruction = (
            "FAITHFUL REPLICATION: Reproduce the source timeline, shot order, durations, framing, camera motion, "
            "blocking, actions, object trajectories, spatial layout, lighting, edit rhythm, speech content, and speech timing faithfully. "
            f"Only these user-authorized mutations may differ: {authorized or 'none'}. Add no new story beat, prop, subject, line, or restaging."
        )
    consistency = join(architecture["consistency_locks"])
    forbidden = join(architecture["forbidden_drift"])
    event_contract = "; ".join(
        f"{item['component_id']} ({item['label']}; aliases: {join(item['aliases'])}) installs only in "
        f"{item['install_shot']}, installation_count=1, and never descends or locks again"
        for item in component_events
    )
    return " ".join([
        "Create one continuous 10-second vertical 9:16 photorealistic candid short-form video with native audio.",
        mode_instruction,
        "REFERENCE CONTRACT: " + ". ".join(roles) + ". Never display the storyboard grid itself.",
        f"ATTENTION MECHANISM: Entry signal: {dna['entry_signal']}. Viewer contract: {dna['viewer_contract']}. "
        f"Progression: {dna['progression_engine']}. Value delivery: {dna['value_delivery']}. "
        f"Temporal pattern: {dna['temporal_pattern']}.",
        "COMPONENT EVENT CONTRACT: " + event_contract + ". Treat every alias listed under one component_id as "
        "the same physical module, never as separate later additions. State monotonicity and unique installation events are both mandatory.",
        "SHOT CONTRACTS: " + " ".join(shot_sentence(shot) for shot in shots),
        f"VISUAL GRAMMAR: {architecture['visual_grammar'].rstrip('.')}.",
        f"KEEP CONSISTENT THROUGHOUT: {consistency}. Entities: {'; '.join(entity_locks) or 'none'}. "
        f"Props: {'; '.join(prop_locks) or 'none'}. Spatial rules: {join(continuity['spatial_rules'])}. "
        f"Global locks: {join(continuity['global_locks'])}.",
        f"NATIVE AUDIO: {architecture['native_audio'].rstrip('.')}. SAFETY: {join(architecture['safety'])}.",
        f"FORBIDDEN THROUGHOUT: {forbidden}; unrequested captions or subtitles; readable UI; logos; watermarks; "
        "storyboard grid; gutters; panel labels; identity drift; wardrobe drift; object count drift; geometry drift; "
        "camera-axis reversal; unplanned cuts; new dialogue; altered dialogue timing.",
    ])


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate schema v3 dual-mode contracts and compile an Omni Flash package.")
    parser.add_argument("architecture", type=Path)
    parser.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()
    run_dir = args.run_dir.expanduser().resolve()
    architecture = load_json(args.architecture.expanduser().resolve())
    if architecture.get("schema_version") != 3:
        raise SystemExit("architecture.json must use schema_version 3")
    mode = text(architecture, "mode", "architecture.")
    if mode not in MODES:
        raise SystemExit(f"architecture.mode must be one of: {', '.join(MODES)}")
    validate_source_gate(run_dir, mode)
    dna = load_json(run_dir / "viral-dna.json")
    validate_attention_profile(dna)
    creative: dict[str, Any] | None = None
    source_segments: dict[str, Any] | None = None
    if mode == "creative_adaptation":
        creative = load_json(run_dir / "creative-plan.json")
        validate_creative_plan(creative, dna)
    else:
        source_segments = load_json(run_dir / "source-segments.json")
        validate_source_segments(source_segments)
    manifest = load_json(run_dir / "reference-manifest.json")
    references = validate_references(manifest, run_dir, mode)
    continuity = validate_continuity(architecture)
    shots = validate_shots(architecture)
    component_events = validate_component_events(architecture, shots)
    for key in ("title", "reference_policy", "visual_grammar", "native_audio"):
        text(architecture, key, "architecture.")
    for key in ("safety", "consistency_locks", "forbidden_drift"):
        items(architecture, key, "architecture.")
    authorized_mutations = items(architecture, "authorized_mutations", "architecture.", allow_empty=True)
    if mode == "creative_adaptation" and architecture["authorized_mutations"]:
        raise SystemExit("creative_adaptation uses creative-plan.json, not authorized_mutations")
    if source_segments:
        validate_faithful_alignment(source_segments, shots, authorized_mutations)

    prompt = build_prompt(architecture, dna, creative, manifest, shots, continuity, component_events, mode)
    architecture_record = dict(architecture)
    architecture_record.update({
        "workflow": "viral-storyboard-omni-v3", "model": MODEL,
        "aspect_ratio": ASPECT_RATIO, "duration_seconds": 10,
        "reference_chain": [str(path.relative_to(run_dir)) for path in references],
        "viral_dna": "viral-dna.json", "creative_plan": "creative-plan.json" if creative else None,
        "source_segments": "source-segments.json" if source_segments else None,
    })
    variant: dict[str, Any] = {
        "variant_id": 1, "title": architecture["title"], "mode": mode,
        "reference_images": [str(path.relative_to(run_dir)) for path in references],
        "reference_manifest": "reference-manifest.json", "viral_dna": dna,
        "shot_contracts": shots, "continuity_ledger": continuity,
        "component_event_ledger": component_events,
        "consistency_locks": architecture["consistency_locks"],
        "forbidden_drift": architecture["forbidden_drift"], "video_prompt": prompt,
    }
    if creative:
        variant["creative_plan"] = creative
    if source_segments:
        variant["source_segments"] = source_segments
    package = {
        "schema_version": 3, "workflow_mode": mode,
        "batch_label": f"{mode}-omni-flash-10s", "model": MODEL,
        "aspect_ratio": ASPECT_RATIO, "duration_seconds": 10, "variants": [variant],
    }
    project_state = {
        "schema_version": 3, "mode": mode, "stage": "compiled", "model": MODEL,
        "accepted_take": None, "latest_task_id": None, "continuity_ledger": continuity,
        "active_shot_contracts": [shot["id"] for shot in shots],
        "next_action": "preview paid request",
    }
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "request-architecture.json").write_text(json.dumps(architecture_record, ensure_ascii=False, indent=2), encoding="utf-8")
    (run_dir / "ugc_prompts.json").write_text(json.dumps(package, ensure_ascii=False, indent=2), encoding="utf-8")
    (run_dir / "project-state.json").write_text(json.dumps(project_state, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": "valid", "schema_version": 3, "mode": mode, "model": MODEL,
        "aspect_ratio": ASPECT_RATIO, "duration_seconds": 10,
        "references": 3, "shots": len(shots), "package": str(run_dir / "ugc_prompts.json"),
    }, indent=2))


if __name__ == "__main__":
    main()
