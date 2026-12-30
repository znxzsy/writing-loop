# Writing Loop

[中文方法与使用指南](README.zh.md) · Python 3.9+ · Standard library only · MIT

A small local workflow for editing technical guides, proposals, essays and
other evidence-based writing. Keep the reader's question in view, get an
independent critique, and save exactly what was reviewed.

## Try it

    python3 demo.py runs/first
    python3 -m unittest discover -s tests -v

The fictional example promises that a text exporter copies every file. A
fixture flags the overclaim. Release is blocked until a second, narrower draft
gets a fresh review. The demo uses scripted inputs, with no model calls.
Use a new directory each time. Compare runs/first/rounds/001/draft.md with
runs/first/release-002.md.

## Start a real document

Run commands from the repository root. Use a private folder outside the
checkout for sensitive work. The CLI prints task packets to standard output.
Send each packet to a human editor or a model you trust. This manual path makes no network requests.

| Step | Command | What you save in the working folder |
| --- | --- | --- |
| Define | `python3 writing_loop.py init runs/guide` | Fill brief.json and sources.md |
| Structure | `python3 writing_loop.py outline runs/guide` | Choose an outline and save outline.md |
| Draft | `python3 writing_loop.py draft runs/guide` | Save draft.md |
| Challenge | `python3 writing_loop.py review runs/guide` | Give the packet to a fresh reviewer. Save raw JSON as review.json |
| Archive | `python3 writing_loop.py freeze runs/guide` | The CLI creates a numbered snapshot including the findings |
| Repair | `python3 writing_loop.py revise runs/guide` | Update draft.md and keep a separate change log. Repeat review and freeze |
| Release | `python3 writing_loop.py release runs/guide` | Writes release-NNN.md without overwriting an existing file |

Each review object contains a revision copied from the packet and a findings
array. Inspect the demo's rounds/001/review.json for an example. Findings
require a unique id, priority, exact quote, problem and acceptance condition.
P0 and P1 block release. P2 is optional. The literal [VERIFY] also blocks release.
Archive the initial review before revising. Repeat review after any change to
the brief, notes, outline or draft. Digests use UTF-8 text with normalized
newlines and stripped outer whitespace.

## Architecture and limits

- **Templates** in prompts/ define how to think about each writing task. Swap
  them for your genre. Keep the JSON contract in the review prompt.
- **Orchestration** in writing_loop.py builds task packets. The review packet
  deliberately excludes the author's reasoning, outline and earlier verdicts.
  The revision packet restores specific findings. Use a new session for review.
- **Checks** validate the review structure, quoted passages, revision identity
  and archive consistency. The latest frozen round governs release. Retain
  earlier rounds to inspect how an objection was handled.
- **Trust boundary**. The author supplies the review. The CLI cannot authenticate
  a reviewer, detect fabricated evidence, or guarantee that prior objections
  were resolved. Editable snapshots are for change detection, not signatures.
  Check source accuracy and earlier findings manually before publication.

Contributions welcome. Include a fictional regression example, expected failure
and test for each new check. Never commit private writing or credentials.

## Optional two-model editing

Use Python 3.9+, authenticated Codex and Antigravity CLIs on PATH
(`codex` and `agy`). The opt-in command sends source notes, the brief and
draft to model providers. The writer also sees the outline when drafting
and findings when revising. Check data permissions and usage costs first.
Use trusted inputs. CLI sandbox flags and temporary working directories do
not guarantee isolation from all tools, credentials or provider retention.

    python3 automate.py examples runs/guide-review --profile guide --max-reviews 3 --allow-model-calls

Choose guide, proposal or essay. Pass --model with an Antigravity model ID
to select a specific reviewer. Otherwise both CLIs use their defaults.
The source directory needs brief.json, sources.md and outline.md. Provide
draft.md to start with review or omit it to have Codex draft first.
Use a fresh output folder each time. The script does not modify source files.

Each pass launches a fresh Antigravity review. P0/P1 findings trigger a Codex
revision with a change log, then another review if budget permits.
The limit counts reviews including the first, with at most one writer call
per review on average. The default timeout is 300 seconds per CLI call.
A timeout, malformed JSON, unchanged revision or exhausted budget stops
the run. Inspect the output folder before retrying. No automatic publishing.
After human verification, run:

    python3 writing_loop.py release runs/guide-review

Automated tests stub external models. The included demo runs offline.
Live CLI compatibility depends on local permissions, authentication and versions.
