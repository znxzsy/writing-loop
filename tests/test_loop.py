import tempfile
import unittest
from pathlib import Path
from demo import start, record, demo
from writing_loop import release, freeze, packet


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "sample"
        start(self.folder)

    def test_blocker(self):
        freeze(self.folder)
        with self.assertRaisesRegex(ValueError, "R1"):
            release(self.folder)

    def test_stale(self):
        (self.folder / "sources.md").write_text("New evidence.")
        with self.assertRaisesRegex(ValueError, "Stale"):
            freeze(self.folder)

    def test_archive(self):
        record(self.folder, [])
        archived = freeze(self.folder)
        (archived / "draft.md").write_text("Changed.")
        with self.assertRaises(ValueError):
            release(self.folder)

    def test_new_version(self):
        record(self.folder, [])
        freeze(self.folder)
        (self.folder / "draft.md").write_text("Changed.")
        with self.assertRaises(ValueError):
            release(self.folder)

    def test_unverified(self):
        (self.folder / "draft.md").write_text("A [VERIFY]")
        record(self.folder, [])
        freeze(self.folder)
        with self.assertRaisesRegex(ValueError, "VERIFY"):
            release(self.folder)

    def test_missing_quote(self):
        record(self.folder, [dict(id="R", priority="P1", quote="imaginary",
                                  problem="unclear", acceptance="clarify")])
        with self.assertRaisesRegex(ValueError, "Quote"):
            freeze(self.folder)

    def test_reviewer_isolation(self):
        self.assertNotIn("R1", packet(self.folder, "review"))
        self.assertIn("R1", packet(self.folder, "revise"))

    def test_demo(self):
        folder = self.folder.parent / "demo"
        demo(folder)
        self.assertTrue((folder / "release-002.md").is_file())
        with self.assertRaises(FileExistsError):
            release(folder)
