<!-- Asked 2026-12-10 via claude (sonnet): Follow agents/apply/AGENTS.md: apply findings/videos/KLRIjQHptxo.md to this project (research-bots, this folder). -->

# KLRIjQHptxo applied to research-bots

## Verdict

The video should change little. research-bots already uses the video's core idea: a root map file, with procedures in per-agent folders and a runner that doesn't depend on one tool. The video's claims are all unverified. The speaker sells courses and cohorts, so "replaces 90% of LMSs" and the $753,000 figure are marketing, not evidence. The useful part is a few checks on the map and the navigation mode. I only read the findings file for this. The transcript is one long line, so I did not check any quote's context.

## Where the project already agrees

- **Minimal root map, detailed prompts elsewhere.** The video says the root file should be "only a map". `AGENTS.md` is a 28-line table that points to `agents/<name>/AGENTS.md`, `GOALS.md` and `TOPICS.md`.
- **Model navigates to the prompts.** The video says "you want the model to navigate the prompts." `ask` mode in `docs/development.md` runs the CLI in this folder with read-only tools, starts from the `AGENTS.md` map and opens what it needs. `runners.json` wires this up with `--append-system-prompt-file AGENTS.md` and `Read,Glob,Grep`.
- **Portability across models and vendors.** The video says you can swap models freely. `runners.json` has Claude and Codex entries, and `docs/development.md` says "Nothing tool-specific belongs outside `runners.json`". Each findings file records its runner and model.
- **No heavy tooling.** The video says to skip frameworks and Obsidian. `bin/research` is one standard-library Python file, and everything else is Markdown.
- **No swarm.** The video says more agents don't necessarily mean a better outcome. The project runs single-step agents that the script sequences.
- **Human in the loop.** The video favors keeping the human in the loop. `rank` writes a proposal and the owner runs `accept`, which matches `GOALS.md` ("Fully autonomous agents running without my review" is not a priority).

## Where it disagrees

- **The model does the file handling.**
  - The video lets the model read and write the folder freely. In scripted steps (`ingest`, `rank`) the project runs the model with no tools and has the script build the prompt and write every file (`docs/development.md`, README "Change an agent").
  - For this project the script has the better case, because `GOALS.md` puts trust in findings first and the script can check quotes mechanically.
  - Evidence that would settle it: run the extractor in navigation mode on the same transcripts and compare quote-check pass rates and file-handling errors against the scripted version.
- **Prompt injection.** The video does not discuss it. The project treats transcripts as data (`agents/RULES.md`). The video's setup gives a model write access to the folder and email connectors, and the video's own open questions flag the privacy risk. Nothing in the video argues against the project's stance here.
- **Output consistency across models.** The video claims "roughly the same" answers, based on an informal comparison. The project tracks runner and model per findings file so it can test this itself. Until someone compares outputs, treat the claim as unverified.

## Recommended changes

1. **Test the map's size and routing** — add a test in `tests/test_research.py` that checks every path in the `AGENTS.md` table exists and the file stays under a line limit you pick. Why: the video's "should never be bigger than this" has no stated limit and is unverified, but a map that points to missing files is a real failure. Cost: small.
2. **Compare `ask` across runners** — run the same two or three questions through `bin/research --runner claude ask` and `--runner codex ask`, and note where the answers differ. Why: this tests the "swap models and get roughly the same answers" claim on the project's own folder, and it informs the portability topic in `TOPICS.md`. Cost: small.
3. **Reorder the candidate topics in the Inbox** — before ranking, tell the prioritizer that "Context file architecture" and "Model portability" fit the goals and the other three do not. Why: `GOALS.md` lists team sharing and hosted services as not a priority, which rules out "Shared AI workspaces", and "MCP connectors" has no tie to the goals. "Agent vs. folder-based workflows" bears on RoboRepo's build-versus-buy decisions. Cost: small.
4. **Add a line to `GOALS.md` or the README on when scripted beats navigation** — say that scripted steps are for anything that must be checkable, and navigation is for questions. Why: the video blurs this line and the project's design depends on it. Cost: small.

## Do not adopt

- **Free-form model writes to `findings/` or `TOPICS.md`.** These are research data, changed only through `bin/research` or by the owner (`docs/development.md`).
- **Shared drives and team permissions.** `GOALS.md` lists team sharing as not a priority, and the speaker admits permissions are a challenge.
- **Email and other connectors replacing automation.** They don't serve the project's goals, and they add a privacy risk the video leaves unexamined.
- **The $753,000 result and "replaces 90% of LMSs".** Both are unverified, come from a seller, and say nothing about this project.
