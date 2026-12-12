# research-bots: map

This folder turns software videos into checkable findings and decides what to research next. Read this map first, then open only the files the request needs.

## What is where

| Path | What it holds |
| --- | --- |
| `GOALS.md` | What the owner is building and cares about. The lens for every recommendation and ranking. |
| `TOPICS.md` | The research queue: Ranked, Inbox, Done |
| `findings/videos/<id>.md` | Claims, quotes, open questions and candidate topics from one video |
| `findings/applied/<name>.md` | What a video means for one specific project |
| `agents/RULES.md` | Evidence rules for all research output. Always follow them. |
| `agents/<name>/AGENTS.md` | Procedures: `extractor`, `prioritizer`, `apply` |
| `sources/` | Cached transcripts (not in Git); quote from these exactly |
| `research.json` | Marks this folder as a research workspace for `bin/research` |
| `bin/research`, `runners.json`, `tests/` | The script that runs the repeatable steps; see `docs/development.md` before changing it |
| `docs/development.md` | Read first before changing the script, procedures or docs, including how to keep `CHANGELOG.md` and `docs/adr/` current |

## Common requests

| Request | Do this |
| --- | --- |
| "What should I research next?" | Read `GOALS.md` and the Ranked list in `TOPICS.md`; explain the top items and their reasons |
| "What does video X mean for project Y?" | Follow `agents/apply/AGENTS.md` |
| "Tell me about topic Z" | Search `findings/` for it; separate what videos claim from what is verified |
| New video | `bin/research ingest <url>` does this; do not extract by hand |
| Re-rank topics | `bin/research rank`, then the owner reviews and runs `bin/research accept` |

Answer from the files. When the files do not settle something, say so instead of guessing.
