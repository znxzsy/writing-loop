"""A local, file-based workflow for human and model-assisted writing."""
import argparse
import hashlib
import json
import re
from pathlib import Path

PROMPTS = Path(__file__).resolve().parent / "prompts"


def read(path):
    content = path.read_text(encoding="utf-8").strip()
    if not content:
        raise ValueError(f"Empty file: {path}")
    return content


def save(path, content):
    with path.open("x", encoding="utf-8") as stream:
        stream.write(content.rstrip() + "\n")


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def init(folder):
    folder.mkdir(parents=True, exist_ok=False)
    save(folder / "brief.json", json.dumps(dict.fromkeys(
        ["reader", "question", "takeaway", "scope"], ""), indent=2))
    save(folder / "sources.md", "No sources supplied. Flag factual gaps.")


def brief(folder):
    data = json.loads(read(folder / "brief.json"))
    if not isinstance(data, dict) or any(
        not isinstance(data.get(k), str) or not data[k].strip()
        for k in ("reader", "question", "takeaway", "scope")
    ):
        raise ValueError("Complete reader, question, takeaway and scope first.")
    return json.dumps(data, ensure_ascii=False, indent=2)


def packet(folder, role):
    parts = [read(PROMPTS / (role + ".md")), "## Brief", brief(folder),
             "## Source notes", read(folder / "sources.md")]
    if role == "draft":
        parts += ["## Outline", read(folder / "outline.md")]
    if role in ("review", "revise"):
        parts += ["## Current draft", read(folder / "draft.md")]
    if role == "review":
        token = digest(json.dumps(snapshot(folder), sort_keys=True))
        parts.insert(1, "Return a JSON object with revision set to " + token +
                     " and findings set to the requested list.")
    if role == "revise":
        issues = validate_review(folder)
        parts += ["## Findings", json.dumps(issues, ensure_ascii=False, indent=2)]
    return "\n\n".join(parts)


def validate_review(folder):
    record = json.loads(read(folder / "review.json"))
    token = digest(json.dumps(snapshot(folder), sort_keys=True))
    if not isinstance(record, dict) or record.get("revision") != token:
        raise ValueError("Stale or missing revision. Generate a new review.")
    issues = record.get("findings")
    if not isinstance(issues, list):
        raise ValueError("findings must be a list")
    seen = set()
    draft = read(folder / "draft.md")
    for item in issues:
        if not isinstance(item, dict) or any(
            not isinstance(item.get(k), str) or not item[k].strip()
            for k in ("id", "priority", "quote", "problem", "acceptance")
        ):
            raise ValueError("Incomplete review finding")
        if item["id"] in seen or item["priority"] not in ("P0", "P1", "P2"):
            raise ValueError("Duplicate ID or invalid priority")
        if item["quote"] not in draft:
            raise ValueError("Quote absent from draft: " + item["id"])
        seen.add(item["id"])
    return issues


def snapshot(folder):
    return {name: digest(read(folder / name)) for name in
            ("brief.json", "sources.md", "outline.md", "draft.md")}


def freeze(folder):
    brief(folder)
    state = snapshot(folder)
    issues = validate_review(folder)
    rounds = folder / "rounds"
    rounds.mkdir(exist_ok=True)
    number = 1 + max([int(p.name) for p in rounds.iterdir()
                      if re.fullmatch(r"[0-9]+", p.name)] or [0])
    dest = rounds / f"{number:03d}"
    dest.mkdir()
    for name in state:
        save(dest / name, read(folder / name))
    save(dest / "review.json", read(folder / "review.json"))
    state["review.json"] = digest(read(dest / "review.json"))
    save(dest / "manifest.json", json.dumps(state, indent=2))
    return dest


def release(folder):
    rounds = folder / "rounds"
    last = max((p for p in rounds.iterdir() if re.fullmatch(r"[0-9]+", p.name)),
               key=lambda p: int(p.name), default=None) if rounds.exists() else None
    if last is None:
        raise ValueError("Freeze a review first.")
    manifest = json.loads(read(last / "manifest.json"))
    state = snapshot(folder)
    state["review.json"] = digest(read(folder / "review.json"))
    if state != manifest or any(digest(read(last / k)) != v for k, v in state.items()):
        raise ValueError("Files changed since review. Review again and freeze.")
    blockers = [i["id"] for i in validate_review(last) if i["priority"] != "P2"]
    if blockers:
        raise ValueError("Resolve and re-review: " + ", ".join(blockers))
    if "[VERIFY]" in read(last / "draft.md"):
        raise ValueError("Unresolved [VERIFY] marker")
    output = folder / ("release-" + last.name + ".md")
    save(output, read(last / "draft.md"))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["init", "outline", "draft", "review",
                                           "revise", "freeze", "release"])
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        actions = {"init": init, "freeze": freeze, "release": release}
        if args.action in actions:
            print(actions[args.action](args.folder) or args.folder)
        else:
            print(packet(args.folder, args.action))
    except (OSError, ValueError) as error:
        parser.exit(1, f"writing-loop: {error}\n")


if __name__ == "__main__":
    main()
