#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


VARIABLE_MAP = {
    "hook": "opening_mechanism",
    "story_completion": "shot_action",
    "payoff": "final_shot_end_state",
    "continuity": "continuity_lock",
    "physics": "physical_action",
    "reference_leakage": "negative_constraint",
    "viral_readability": "staging_clarity",
    "originality": "creative_shell",
}


def load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise SystemExit(f"Expected JSON object: {path}")
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a single-variable retake plan from a failed v2 visual QA report.")
    parser.add_argument("qa", type=Path)
    parser.add_argument("--architecture", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    qa = load(args.qa.expanduser().resolve())
    architecture = load(args.architecture.expanduser().resolve())
    assessment = qa.get("visual_assessment")
    if not isinstance(assessment, dict):
        raise SystemExit("QA report has no completed visual assessment")
    if assessment.get("pass"):
        raise SystemExit("QA already passed; no retake should be created")
    scores = assessment.get("scores") or {}
    primary = str(assessment.get("primary_failure") or "").strip()
    rubric = primary if primary in VARIABLE_MAP else min(
        VARIABLE_MAP, key=lambda key: int((scores.get(key) or {}).get("score", 5))
    )
    evidence = str((scores.get(rubric) or {}).get("evidence") or primary).strip()
    instruction = str(assessment.get("recommended_change") or "").strip()
    if not instruction:
        instruction = f"Correct only {rubric}, using this evidence: {evidence}"
    keep_unchanged = ["creative_plan", "reference_manifest", "all_other_shot_contracts", "all_unaffected_contract_fields"]
    if rubric != "continuity":
        keep_unchanged.append("continuity_ledger")
    plan = {
        "schema_version": 2,
        "status": "authorized_plan_only",
        "primary_failure": rubric,
        "change_exactly_one_variable": VARIABLE_MAP[rubric],
        "instruction": instruction,
        "evidence": evidence,
        "keep_unchanged": keep_unchanged,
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
