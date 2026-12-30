"""Offline fixtures. No reviewer or model is called."""
import json
import re
import sys
from pathlib import Path
from writing_loop import init, packet, freeze, release


def record(folder, findings):
    request = packet(folder, "review")
    revision = re.search(r"revision set to ([0-9a-f]{64})", request)[1]
    (folder / "review.json").write_text(json.dumps({
        "revision": revision, "findings": findings}, indent=2), encoding="utf-8")


def start(folder):
    init(folder)
    for name in ("brief.json", "sources.md", "outline.md", "draft.md"):
        source = Path(__file__).parent / "examples" / name
        (folder / name).write_bytes(source.read_bytes())
    record(folder, [{"id": "R1", "priority": "P0", "quote": "every file",
                     "problem": "The tool only exports plain text.",
                     "acceptance": "Name supported files and how to handle images."}])


def demo(folder):
    start(folder)
    print("Fixture review:", freeze(folder))
    try:
        release(folder)
    except ValueError as error:
        print("Expected block:", error)
    else:
        raise AssertionError("Expected the first review to block release.")
    (folder / "draft.md").write_text(
        "# Before moving your notes\n\nExport plain text with the tool. "
        "Copy images separately and check both before deleting anything.\n",
        encoding="utf-8")
    record(folder, [])
    print("Fixture re-review:", freeze(folder))
    print("Released:", release(folder))


if __name__ == "__main__":
    demo(Path(sys.argv[1]))
