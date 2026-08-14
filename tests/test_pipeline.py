from __future__ import annotations

import importlib.util
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
COMPILE_PATH = ROOT / "viral-storyboard-omni" / "scripts" / "compile_package.py"
COMPILE_SPEC = importlib.util.spec_from_file_location("compile_package", COMPILE_PATH)
COMPILE_MODULE = importlib.util.module_from_spec(COMPILE_SPEC)
assert COMPILE_SPEC and COMPILE_SPEC.loader
COMPILE_SPEC.loader.exec_module(COMPILE_MODULE)

SUBMIT_PATH = ROOT / "viral-storyboard-omni" / "scripts" / "submit_omni.py"
SUBMIT_SPEC = importlib.util.spec_from_file_location("submit_omni", SUBMIT_PATH)
SUBMIT_MODULE = importlib.util.module_from_spec(SUBMIT_SPEC)
assert SUBMIT_SPEC and SUBMIT_SPEC.loader
SUBMIT_SPEC.loader.exec_module(SUBMIT_MODULE)


def shot(component_ids: list[str]) -> dict[str, object]:
    return {
        "id": "shot-01",
        "source_segment_ids": ["segment-01"],
        "start": 0.0,
        "end": 10.0,
        "function": "complete demonstration",
        "subject_intent": "Show one complete action.",
        "camera": {
            "shot_size": "medium",
            "angle": "eye level",
            "movement": "locked",
            "lens": "28mm",
        },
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
        "must_keep": ["product geometry"],
        "may_change": [],
        "already_installed_ids": [],
        "new_component_ids": component_ids,
        "acceptance_criteria": ["Final state is visible."],
        "forbidden": ["no extra product"],
    }


def component_architecture(component_ids: list[str]) -> dict[str, object]:
    return {
        "shot_contracts": [shot(component_ids)],
        "component_event_ledger": [{
            "component_id": "product-a",
            "label": "single demonstration product",
            "aliases": ["demonstration object"],
            "install_shot": "shot-01",
            "installation_count": 1,
        }],
    }


class CompilerGateTests(unittest.TestCase):
    def test_component_is_installed_exactly_once(self) -> None:
        data = component_architecture(["product-a"])
        shots = COMPILE_MODULE.validate_shots(data)
        ledger = COMPILE_MODULE.validate_component_events(data, shots)
        self.assertEqual([item["component_id"] for item in ledger], ["product-a"])

    def test_missing_install_event_is_rejected(self) -> None:
        data = component_architecture([])
        shots = COMPILE_MODULE.validate_shots(data)
        with self.assertRaises(SystemExit):
            COMPILE_MODULE.validate_component_events(data, shots)


class SubmissionSafetyTests(unittest.TestCase):
    def test_paid_post_can_disable_retries(self) -> None:
        with mock.patch.object(
            SUBMIT_MODULE.urllib.request,
            "urlopen",
            side_effect=urllib.error.URLError("timeout"),
        ) as mocked:
            with self.assertRaises(RuntimeError):
                SUBMIT_MODULE.api_request(
                    "test-key",
                    "POST",
                    "/v1/media/generate",
                    "https://example.invalid",
                    payload={"count": 1},
                    retries=1,
                )
        self.assertEqual(mocked.call_count, 1)

    @unittest.skipUnless(os.name == "posix", "POSIX permission test")
    def test_env_file_must_be_private(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            path.write_text("LK888_API_KEY=test\n", encoding="utf-8")
            path.chmod(0o644)
            with self.assertRaises(SystemExit):
                SUBMIT_MODULE.load_env_file(path)
            path.chmod(0o600)
            SUBMIT_MODULE.load_env_file(path)


if __name__ == "__main__":
    unittest.main()
