import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from automate import reviewer, run
from writing_loop import release

EXAMPLE = Path(__file__).resolve().parents[1] / "examples"


def fake_review(prompt, *_):
    revision = re.search(r"revision set to ([0-9a-f]{64})", prompt)[1]
    issues = []
    if "every file" in prompt:
        issues.append(dict(id="R1", priority="P0", quote="every file",
                           problem="Too broad", acceptance="Specify file types"))
    return json.dumps(dict(revision=revision, findings=issues))


class Automation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dest = Path(tmp.name) / "run"

    @patch("automate.reviewer", side_effect=fake_review)
    @patch("automate.writer", return_value=json.dumps(
        dict(draft="Copy images separately.", changes="R1: clarified coverage.")))
    def test_two_rounds(self, write, review):
        last = run(EXAMPLE, self.dest, "guide", 2, 30)
        self.assertEqual(last.name, "002")
        self.assertEqual(review.call_count, 2)
        self.assertEqual(write.call_count, 1)
        self.assertTrue((last.parent / "001/changes.md").is_file())
        self.assertIn("every file", (EXAMPLE / "draft.md").read_text())
        self.assertFalse(list(self.dest.glob("release*")))
        self.assertTrue(release(self.dest).is_file())

    @patch("automate.reviewer", side_effect=fake_review)
    @patch("automate.writer")
    def test_budget(self, write, review):
        with self.assertRaisesRegex(ValueError, "budget"):
            run(EXAMPLE, self.dest, "proposal", 1, 20)
        write.assert_not_called()
        with self.assertRaises(ValueError):
            release(self.dest)

    @patch("automate.reviewer", return_value="{}")
    def test_invalid(self, review):
        with self.assertRaisesRegex(ValueError, "revision"):
            run(EXAMPLE, self.dest, "essay", 2, 20)
        self.assertFalse((self.dest / "rounds").exists())

    @patch("automate.invoke")
    def test_stream(self, call):
        call.return_value = json.dumps(dict(event="result", result={
            "status": "SUCCESS", "response": "ok"}))
        self.assertEqual(reviewer("check", 10, "test"), "ok")
        self.assertEqual(json.loads(call.call_args.args[1])["message"]["content"], "check")
        call.return_value = '{"event":"result","result":{"status":"FAILED"}}'
        with self.assertRaises(ValueError):
            reviewer("check", 10, None)

    def test_no_overwrite(self):
        self.dest.mkdir()
        with self.assertRaises(FileExistsError):
            run(EXAMPLE, self.dest, "guide", 1, 20)
