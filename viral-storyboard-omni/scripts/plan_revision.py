#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT_CAUSE_MAP = {
    "entry_signal": "prompt_or_entry_reference",
    "mechanism_delivery": "shot_structure",
    "value_delivery": "closure_contract",
    "continuity": "continuity_or_reference_contract",
    "physics": "action_contract",
    "reference_leakage": "reference_contract_or_negative_constraints",
    "silent_readability": "staging_and_edit_rhythm",
    "originality": "creative_plan_or_reference_policy",
    "audio_dialogue": "audio_and_spoken_contracts",
    "shot_order_fidelity": "source_segment_mapping",
    "timing_rhythm_fidelity": "shot_boundaries_and_rhythm",
    "camera_framing_fidelity": "camera_and_reference_contract",
    "action_blocking_fidelity": "blocking_and_state_chain",
    "scene_object_fidelity": "continuity_ledger_and_references",
    "dialogue_audio_fidelity": "transcript_and_spoken_timing",
    "identity_product_continuity": "binding_identity_product_references",
    "unauthorized_change": "authorized_mutations_and_forbidden_constraints",
    "technical_cleanliness": "render_or_delivery_settings",
}


def load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise SystemExit(f"Expected JSON object: {path}")
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a root-cause, affected-scope revision plan from failed schema v3 QA.")
    parser.add_argument("qa", type=Path)
    parser.add_argument("--architecture", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    qa = load(args.qa.expanduser().resolve())
    architecture = load(args.architecture.expanduser().resolve())
    if qa.get("schema_version") != 3 or architecture.get("schema_version") != 3:
        raise SystemExit("QA and architecture must use schema_version 3")
    if qa.get("mode") != architecture.get("mode"):
        raise SystemExit("QA and architecture modes do not match")
    assessment = qa.get("visual_assessment")
    if not isinstance(assessment, dict):
        raise SystemExit("QA report has no completed visual assessment")
    if assessment.get("pass"):
        raise SystemExit("QA already passed; no revision should be created")
    scores = assessment.get("scores") or {}
    failures = []
    for rubric, item in scores.items():
        if isinstance(item, dict) and int(item.get("score", 5)) < 4:
            failures.append({
                "rubric": rubric,
                "score": item.get("score"),
                "evidence": str(item.get("evidence") or "").strip(),
                "likely_root_cause": ROOT_CAUSE_MAP.get(rubric, "manual_diagnosis_required"),
            })
    if not failures:
        raise SystemExit("Assessment is marked failed but has no score below 4")
    primary = str(assessment.get("primary_failure") or failures[0]["rubric"])
    affected_shots = assessment.get("affected_shots") or []
    if not isinstance(affected_shots, list):
        raise SystemExit("visual_assessment.affected_shots must be a list when supplied")
    tiers = [
        "prompt-only",
        "reference-contract",
        "affected-shot-contracts",
        "storyboard-reference-chain",
        "source-analysis-or-segmentation",
    ]
    plan = {
        "schema_version": 3,
        "mode": qa["mode"],
        "status": "authorized_plan_only",
        "primary_failure": primary,
        "all_failures": failures,
        "affected_shots": affected_shots,
        "revision_principle": "Change every coupled field required to fix the documented root cause; preserve unrelated accepted elements.",
        "recommended_change": str(assessment.get("recommended_change") or "").strip(),
        "revision_tiers": tiers,
        "start_at_tier": str(assessment.get("recommended_revision_tier") or tiers[0]),
        "keep_unchanged": ["accepted shots", "unaffected continuity locks", "unrelated dialogue", "unrelated references"],
        "source_architecture": str(args.architecture.expanduser().resolve()),
        "paid_resubmission_authorized": False,
        "architecture_title": architecture.get("title"),
    }
    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(plan, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
