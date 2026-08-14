#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def profile() -> dict[str, object]:
    return {
        "schema_version": 3,
        "video_archetype": "demonstration",
        "source_summary": "A product is shown and demonstrated.",
        "entry_signal": "Immediate product movement.",
        "viewer_contract": "See how the action finishes.",
        "progression_engine": "Two procedural stages.",
        "value_delivery": "A visible completed result.",
        "temporal_pattern": "Fast entry, clear middle, final hold.",
        "core_mechanism": "Visible progress creates an information gap that closes with proof.",
        "retention_devices": ["visible progress"],
        "tension": {"present": False, "type": "none", "description": "No obstacle.", "evidence": ["0-10s"]},
        "escalation": {"present": False, "curve": "flat", "beats": [], "evidence": ["0-10s"]},
        "closure_strategy": {"type": "summary", "rationale": "The final state proves completion."},
        "evidence": [{"time": "0-1s", "supports": "entry_signal", "observation": "Motion begins."}],
        "transcript_used": True,
    }


def architecture(mode: str) -> dict[str, object]:
    shot = {
        "id": "shot-01",
        "source_segment_ids": ["segment-01"],
        "start": 0.0,
        "end": 10.0,
        "function": "complete demonstration",
        "subject_intent": "Show one complete action.",
        "camera": {"shot_size": "medium", "angle": "eye level", "movement": "locked", "lens": "28mm"},
        "blocking": "Subject left, product center.",
        "state_id_before": "state-00",
        "state_id_after": "state-01",
        "action_start_state": "Product is idle.",
        "action": "Subject demonstrates the product.",
        "action_end_state": "Product result is visible.",
        "effects": "Natural motion blur.",
        "rhythm": "Continuous readable action.",
        "transition": "No cut.",
        "environment_anchors": ["same room"],
        "audio_cue": "Room tone and handling sound.",
        "spoken": "",
        "must_keep": ["product geometry", "action order"],
        "may_change": ["wall color"] if mode == "faithful_replication" else [],
        "already_installed_ids": [],
        "new_component_ids": ["product-a"],
        "acceptance_criteria": ["Final state is visible."],
        "forbidden": ["no extra product"],
    }
    return {
        "schema_version": 3,
        "mode": mode,
        "title": "Test video",
        "reference_policy": "Three classified references.",
        "authorized_mutations": ["wall color"] if mode == "faithful_replication" else [],
        "shot_contracts": [shot],
        "continuity_ledger": {
            "entities": [{"id": "subject-a", "type": "character", "immutable": ["identity"]}],
            "props": [{"id": "product-a", "count": 1, "appearance": "fixed geometry"}],
            "spatial_rules": ["subject remains left"],
            "global_locks": ["same product"],
        },
        "component_event_ledger": [{
            "component_id": "product-a",
            "label": "single demonstration product",
            "aliases": ["demonstration object"],
            "install_shot": "shot-01",
            "installation_count": 1,
        }],
        "consistency_locks": ["identity", "product geometry"],
        "visual_grammar": "Candid phone video.",
        "safety": ["safe action"],
        "native_audio": "Room tone only.",
        "forbidden_drift": ["no identity or product drift"],
    }


def source_segments() -> dict[str, object]:
    return {
        "schema_version": 3,
        "mode": "faithful_replication",
        "segments": [{
            "id": "segment-01", "start": 0.0, "end": 10.0,
            "function": "complete demonstration", "visual": "One product demonstration.",
            "framing_composition": "Medium shot.", "camera": "Locked eye-level 28mm.",
            "subject_action": "Subject demonstrates product.", "blocking": "Subject left, product center.",
            "product_prop_relationship": "One product held in both hands.",
            "lighting_color": "Soft warm light.", "edit_rhythm": "Single continuous take.",
            "sound_music": "Room tone and handling.", "speech_text": "none",
            "speech_timing": {"start": None, "end": None, "speaker": "none"},
            "emotional_state": "Focused.", "production_purpose": "Show completion.",
            "start_state": "Idle product.", "end_state": "Visible result.",
            "must_keep": ["action order"], "may_change": ["wall color"],
            "forbidden_changes": ["no new object"],
        }],
    }


class DualModeCompileTests(unittest.TestCase):
    def prepare(self, run_dir: Path, mode: str) -> None:
        write_json(run_dir / "source-analysis.json", {
            "schema_version": 3, "mode": mode, "source_rights_confirmed": True,
            "asr_required": True, "asr_status": "complete",
        })
        write_json(run_dir / "transcript.json", {"status": "complete", "required": True, "segments": [], "text": ""})
        write_json(run_dir / "viral-dna.json", profile())
        references = []
        for index, role in enumerate(("storyboard", "entry", "closure"), start=1):
            path = run_dir / f"ref-{index}.jpg"
            path.write_bytes(b"test")
            references.append({
                "index": index, "role": role, "classification": "binding", "path": path.name,
                "must_control": [role], "must_not_render": ["grid"],
                "may_learn": ["assigned facts"], "must_not_copy": ["watermark"],
            })
        write_json(run_dir / "reference-manifest.json", {
            "schema_version": 3, "mode": mode, "source_frames_submitted": mode == "faithful_replication",
            "references": references,
        })
        if mode == "creative_adaptation":
            write_json(run_dir / "creative-plan.json", {
                "schema_version": 3, "mode": mode, "variant_title": "New shell",
                "new_premise": "A different subject demonstrates a different object in a new setting.",
                "new_setting": "New room", "new_characters": ["new subject"], "new_props": ["new object"],
                "new_value_delivery": "New proof", "preserved_mechanisms": [profile()["core_mechanism"]],
                "authorized_inspirations": ["timing principle"],
                "similarity_guard": {"copy_identity": False, "copy_exact_composition": False, "copy_caption": False, "use_source_frames": False},
            })
        else:
            write_json(run_dir / "source-segments.json", source_segments())
        write_json(run_dir / "architecture.json", architecture(mode))

    def compile(self, mode: str) -> dict[str, object]:
        with tempfile.TemporaryDirectory(prefix="viral-omni-test-") as temp:
            run_dir = Path(temp)
            self.prepare(run_dir, mode)
            result = subprocess.run([
                "python3", str(ROOT / "scripts" / "compile_package.py"),
                str(run_dir / "architecture.json"), "--run-dir", str(run_dir),
            ], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            package = json.loads((run_dir / "ugc_prompts.json").read_text(encoding="utf-8"))
            return package

    def test_creative_mode(self) -> None:
        package = self.compile("creative_adaptation")
        prompt = package["variants"][0]["video_prompt"]
        self.assertIn("CREATIVE ADAPTATION", prompt)
        self.assertIn("KEEP CONSISTENT THROUGHOUT", prompt)
        self.assertIn("FORBIDDEN THROUGHOUT", prompt)

    def test_faithful_mode(self) -> None:
        package = self.compile("faithful_replication")
        prompt = package["variants"][0]["video_prompt"]
        self.assertIn("FAITHFUL REPLICATION", prompt)
        self.assertIn("Only these user-authorized mutations", prompt)
        self.assertIn("KEEP CONSISTENT THROUGHOUT", prompt)
        self.assertIn("FORBIDDEN THROUGHOUT", prompt)


if __name__ == "__main__":
    unittest.main()
