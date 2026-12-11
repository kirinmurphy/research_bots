# Changelog

Notable changes to this project, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The project has no versioned releases yet, so everything sits under Unreleased; when a release is cut, its entries move under a dated version heading.

Each entry says what changed for someone using or developing the project, in one line, and links the pull request or ADR when there is one.

## [Unreleased]

### Added

- Architecture Decision Records in `docs/adr/`, and `scripts/new-adr.sh` to start a new one. [ADR 0006](docs/adr/0006-run-agents-as-markdown-folders-through-existing-agent-clis.md) records the move away from Mastra to Markdown agent folders run through existing agent CLIs. ADRs 0002–0005 keep the earlier Mastra design, now superseded.
- This changelog, and instructions in `docs/development.md` for keeping it and the ADRs current.
- `bin/research`, a standard-library Python script that runs Markdown agent folders through existing agent CLIs: `ingest` extracts findings from videos and checks their quotes against the transcript, `rank` proposes a new topic ranking, `accept` applies it once the proposal still matches the live `TOPICS.md`, and `ask` answers questions by reading this folder. [#2](https://github.com/kirinmurphy/research_bots/pull/2)
- Three agents in `agents/`, all following `agents/RULES.md`: `extractor` (findings from one transcript), `prioritizer` (ranks `TOPICS.md` against `GOALS.md`) and `apply` (what a video means for one project, used through `ask`). [#2](https://github.com/kirinmurphy/research_bots/pull/2)
- `runners.json` settings: a `command` and a `navigate` template per agent CLI (Claude Code and Codex to start), a model per agent, and an optional `add_dir_flag`. Choose a runner with `--runner` or `RUNNER`. Codex cannot turn tools off, so its `ingest` and `rank` runs can read files (`--sandbox read-only`). [#2](https://github.com/kirinmurphy/research_bots/pull/2)

- Engine and workspace: `bin/research` now reads research from a workspace folder marked by `research.json`, chosen with `--workspace <folder>`, the `RESEARCH_WORKSPACE` variable, or the nearest marked folder above the current directory. This repository is marked as one. [ADR 0007](docs/adr/0007-separate-the-engine-from-the-research-workspace.md)
- `bin/research init <folder>` makes a new workspace from `templates/workspace/`: goals and topics templates, the `AGENTS.md` map, and a `.gitignore`. Rerunning it changes nothing.
- Workspace overrides: a workspace's own `runners.json`, `agents/RULES.md` or `agents/<name>/AGENTS.md` replaces the engine's file of the same path. `bin/research where` shows which files are overrides and where each one is.
- `examples/workspace/`, a mock workspace built from an invented video.

### Changed

- `bin/research ask` runs in the workspace, opens its prompt with the path of every procedure file, and lets the agent read the engine's `agents/` folder when a procedure comes from it.
- The root `AGENTS.md` (and `CLAUDE.md`) is now the research map. The changelog and ADR upkeep rules moved, unchanged, to `docs/development.md`. [#2](https://github.com/kirinmurphy/research_bots/pull/2)
- Plans moved out of `docs/plans/` on main to the `repo-plans` branch, managed with the `roborepo plans` commands. The original Mastra-era plans are archived there. (2026-12-10)

### Removed

- The `RESEARCH_ROOT` variable. Use `--workspace` or `RESEARCH_WORKSPACE` to point at a workspace; the engine is always the folder that holds `bin/research`. [ADR 0007](docs/adr/0007-separate-the-engine-from-the-research-workspace.md)
