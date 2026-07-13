from __future__ import annotations

import importlib.util
import os
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "viral-storyboard-omni" / "scripts" / "compile_package.py"
SPEC = importlib.util.spec_from_file_location("compile_package", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)

SUBMIT_PATH = ROOT / "viral-storyboard-omni" / "scripts" / "submit_omni.py"
SUBMIT_SPEC = importlib.util.spec_from_file_location("submit_omni", SUBMIT_PATH)
SUBMIT_MODULE = importlib.util.module_from_spec(SUBMIT_SPEC)
assert SUBMIT_SPEC and SUBMIT_SPEC.loader
SUBMIT_SPEC.loader.exec_module(SUBMIT_MODULE)


def architecture():
    return {
        "title": "Test sequence",
        "viewer_question": "What happens next",
        "opening_mechanism": "A bright object enters the foreground",
        "product_reveal_timing": "The trigger appears at 2 seconds and the payoff lands after 8 seconds",
        "reference_policy": "Keep the same subject, room and object across all references.",
        "storyboard": [
            {"start": 0.0, "end": 1.5, "visual": "Opening shot", "spoken": ""},
            {"start": 1.5, "end": 2.5, "visual": "Trigger approaches", "spoken": "Ready?"},
            {"start": 2.5, "end": 4.0, "visual": "Reaction begins", "spoken": ""},
            {"start": 4.0, "end": 6.0, "visual": "Transformation expands", "spoken": "Wow"},
            {"start": 6.0, "end": 8.2, "visual": "Reaction peaks", "spoken": ""},
            {"start": 8.2, "end": 10.0, "visual": "Payoff lands", "spoken": ""},
        ],
        "visual_grammar": "Authentic handheld phone camera",
        "continuity": ["Keep one subject and one object"],
        "safety": ["Keep every action safe"],
        "native_audio": "Natural room tone and only assigned dialogue",
        "forbidden_drift": ["Do not change the room"],
    }


class PackageTests(unittest.TestCase):
    def test_valid_timeline(self):
        beats = MODULE.validate_beats(architecture()["storyboard"])
        self.assertEqual(len(beats), 6)
        self.assertEqual(beats[-1]["end"], 10.0)

    def test_non_contiguous_timeline_fails(self):
        data = architecture()["storyboard"]
        data[2]["start"] = 2.7
        with self.assertRaises(SystemExit):
            MODULE.validate_beats(data)

    def test_prompt_locks_reference_order(self):
        data = architecture()
        prompt = MODULE.build_prompt(data, MODULE.validate_beats(data["storyboard"]))
        self.assertIn("[Image 1]", prompt)
        self.assertIn("[Image 2]", prompt)
        self.assertIn("[Image 3]", prompt)
        self.assertIn("never display the grid", prompt)
        self.assertIn("0.0-1.5s", prompt)
        self.assertIn("8.2-10.0s", prompt)


class SubmissionSafetyTests(unittest.TestCase):
    def test_paid_post_can_disable_retries(self):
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
    def test_env_file_must_be_private(self):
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
