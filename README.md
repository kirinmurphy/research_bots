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
- `accept` replaces `TOPICS.md` with the proposal. Edit the proposal first if you disagree, but keep its first line: it records which `TOPICS.md` the proposal was made from, and `accept` refuses the proposal if `TOPICS.md` has changed since (for example, an ingest added topics). Run `rank` again in that case.

You can also add topics to the Inbox by hand, in the same `- Name — question` form.

## Ask questions and apply findings

```bash
bin/research ask "What should I research next?"
bin/research ask --dir ~/projects/roborepo --save findings/applied/VIDEO_ID--roborepo.md \
  "Follow agents/apply/AGENTS.md: apply findings/videos/VIDEO_ID.md to the project in ~/projects/roborepo."
```

`ask` runs the agent CLI inside this folder with read-only tools. It starts from the `AGENTS.md` map and opens only what the question needs, so the same question works in any tool you open here yourself. `--dir` lets it read another project, and `--save` writes the answer to a file. `GOALS.md` is the lens for every recommendation and ranking, so keep it current.

**Two modes, on purpose:** repeatable steps whose output can be checked (`ingest`, `rank`) are scripted, and the agent runs in an empty folder with no tools where the tool allows it. Open questions (`ask`) let the agent navigate.

## Choose the tool and model

Pick a runner per command with `--runner` or the `RUNNER` variable:

```bash
bin/research --runner codex rank
```

`runners.json` holds two command templates per runner and a model per agent. `{model}` and `{output_file}` are filled in at run time, and an empty model lets the tool use its own default.

| Key | Used by | What it must do |
| --- | --- | --- |
| `command` | `ingest`, `rank` | Read the prompt on stdin and print the answer, or write it to `{output_file}`, with no tools if the tool can turn them off. Codex cannot: it runs with `--sandbox read-only`, so it can still read files and run read-only commands. |
| `navigate` | `ask` | The same, run inside this folder with read-only tools. Without it, `ask` refuses that runner. |
| `add_dir_flag` | `ask --dir` | Optional: the flag that lets the tool read another folder. Each folder goes where the template has `{add_dirs}`, or right after the executable when it has none. |

To add a tool, add an entry with a `command`, and a `navigate` if you want `ask` to work with it.

Each findings file records the runner and model that wrote it, so you can compare them.

## Change an agent

| File | Controls |
| --- | --- |
| `agents/RULES.md` | Evidence rules every agent follows |
| `agents/extractor/AGENTS.md` | What is pulled from a transcript, and the findings format |
| `agents/prioritizer/AGENTS.md` | How topics are merged and ranked |
| `agents/apply/AGENTS.md` | How a video's findings are turned into changes for one project |
| `AGENTS.md` | The map an agent reads first in `ask` mode (`CLAUDE.md` links to it) |

Edits take effect on the next run. Agents never write files: the script saves all output.

The quote check ignores case and punctuation. It shows the video said something, not that it is true.

**Known limit:** Claude Code runs in safe mode, so only this folder's instructions apply. Codex also loads your global Codex instructions (`~/.codex/AGENTS.md`), which can change its answers.

## Checks

```bash
python3 -m unittest discover -s tests
```

The tests use a fake agent and a fake transcript tool, so they need no network or model.
