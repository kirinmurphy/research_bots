# research-bots

Turn software videos into checkable findings and a ranked list of topics worth researching.

Agents are folders of Markdown. One small script runs them through whichever agent CLI you choose (Claude Code, Codex, or anything that reads a prompt on stdin), so neither the model nor the tool is baked in.

```text
video URL → transcript → extractor → findings/videos/<id>.md + candidate topics
                                              ↓
                you add topics by hand → TOPICS.md Inbox
                                              ↓
                  prioritizer proposes a ranking → you review → bin/research accept
```

## Get started

You need Python 3.9 or later, [yt-transcript-cli](https://github.com/kirinmurphy/youtube-transcript-cli), and at least one agent CLI signed in (`claude` or `codex`).

```bash
bin/research ingest 'https://www.youtube.com/watch?v=VIDEO_ID'
bin/research rank
bin/research accept
```

- `ingest` caches the transcript in `sources/` (not in Git), writes findings to `findings/videos/<id>.md`, checks every quote against the transcript, and adds candidate topics to the Inbox in `TOPICS.md`. It skips videos that already have findings; pass `--refresh` to redo one.
- `rank` writes `TOPICS.proposed.md` and prints the diff. It warns when a topic disappears or a link points to a file that does not exist.
- `accept` replaces `TOPICS.md` with the proposal. Edit the proposal first if you disagree.

You can also add topics to the Inbox by hand, in the same `- Name — question` form.

## Choose the tool and model

Pick a runner per command with `--runner` or the `RUNNER` variable:

```bash
bin/research --runner codex rank
```

`runners.json` holds one command template per runner and a model per agent. `{model}` and `{output_file}` are filled in at run time, and an empty model lets the tool use its own default. To add a tool, add an entry whose command reads the prompt on stdin and prints the answer, or writes it to `{output_file}`.

Each findings file records the runner and model that wrote it, so you can compare them.

## Change an agent

| File | Controls |
| --- | --- |
| `agents/RULES.md` | Evidence rules every agent follows |
| `agents/extractor/AGENTS.md` | What is pulled from a transcript, and the findings format |
| `agents/prioritizer/AGENTS.md` | How topics are merged and ranked |

Edits take effect on the next run. Agents receive everything as text and never read or write files themselves; the script does all file handling.

## Checks

```bash
python3 -m unittest discover -s tests
```

The tests use a fake agent and a fake transcript tool, so they need no network or model.
