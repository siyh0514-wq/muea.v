"""Offline integration tests; fixture values are synthetic, not user analytics."""
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from analysis_to_story import story_from_report
from cardnews import build, validate

ROOT = Path(__file__).resolve().parents[1]
NS = {"s": "http://www.w3.org/2000/svg"}


class PipelineTests(unittest.TestCase):
    def fixture(self):
        return {"posts": [{"post_id": "fixture-1", "account": "fixture",
                           "platform": "youtube", "source": "integration fixture only",
                           "observed_at": "2026-01-01T00:00:00Z",
                           "comparison_metric": "views", "views": 100,
                           "baseline_median": 25, "relative_multiple": 4,
                           "peer_count": 5, "rate_denominator": "views",
                           "rates": {"saves": None, "shares": 0.02}}]}

    def test_report_to_svg(self):
        story = story_from_report(self.fixture(), "fixture-1")
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "cards"
            self.assertEqual(build(story, output)["count"], 6)
            self.assertEqual(len(list(output.glob("*.svg"))), 6)
            for path in output.glob("*.svg"):
                root = ET.parse(path).getroot()
                self.assertEqual(root.attrib["viewBox"], "0 0 1080 1350")
                self.assertTrue(root.findall(".//s:text", NS))
            self.assertIn("4.00배", (output / "card-04.svg").read_text(encoding="utf-8"))
            self.assertIn("미확인", (output / "card-03.svg").read_text(encoding="utf-8"))
            self.assertEqual(json.loads((output / "story.json").read_text(encoding="utf-8"))["brand"], "YOUR BRAND")
            with self.assertRaises(FileExistsError):
                build(story, output)

    def test_invalid_reports(self):
        for report in (None, [], {"posts": [1]}, {"posts": "wrong"}):
            with self.subTest(report=report), self.assertRaises(ValueError):
                story_from_report(report, "fixture-1")

    def test_invalid_metrics(self):
        for value in (True, -1, float("nan"), float("inf"), 10**400):
            report = self.fixture()
            report["posts"][0]["views"] = value
            with self.subTest(value=str(value)), self.assertRaises(ValueError):
                story_from_report(report, "fixture-1")

    def test_inconsistent_ratio(self):
        report = self.fixture()
        report["posts"][0]["relative_multiple"] = 9
        with self.assertRaises(ValueError):
            story_from_report(report, "fixture-1")

    def test_invalid_rates_and_source(self):
        for key, value in (("rates", []), ("source", {}), ("source", " SYNTHETIC_TEST_ONLY ")):
            report = self.fixture()
            report["posts"][0][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                story_from_report(report, "fixture-1")

    def test_invalid_xml(self):
        for character in ("\x00", "\ud800", "\uffff"):
            story = story_from_report(self.fixture(), "fixture-1")
            story["slides"][0]["headline"] = "x" + character
            with self.subTest(character=repr(character)), self.assertRaises(ValueError):
                validate(story)

    def test_validate_cli_no_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(ROOT / "cardnews.py"),
                 str(ROOT / "story.example.json"), "--validate"],
                cwd=tmp, capture_output=True, text=True, encoding="utf-8",
                env=__import__("os").environ | {"PYTHONIOENCODING": "utf-8"})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "valid")
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_invalid_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text("[]", encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "cardnews.py"),
                                     str(path), "--validate"], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"Error:", result.stderr)


if __name__ == "__main__":
    unittest.main()
