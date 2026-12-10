# Changelog

Notable changes to this project, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The project has no versioned releases yet, so everything sits under Unreleased; when a release is cut, its entries move under a dated version heading.

Each entry says what changed for someone using or developing the project, in one line, and links the pull request or ADR when there is one.

## [Unreleased]

### Added

- Architecture Decision Records in `docs/adr/`, and `scripts/new-adr.sh` to start a new one. [ADR 0006](docs/adr/0006-run-agents-as-markdown-folders-through-existing-agent-clis.md) records the move away from Mastra to Markdown agent folders run through existing agent CLIs. ADRs 0002–0005 keep the earlier Mastra design, now superseded.
- This changelog, and instructions in `AGENTS.md` (linked from `CLAUDE.md`) for keeping it and the ADRs current.
- Backlog plans for transcript intake, research findings, persistence, technology evaluation, exploration priorities, research review, and orchestration. (2026-10-31)
- Plan workflow folders (`docs/plans/`) and domain namespaces: ingest, knowledge, strategy, agents. (2026-10-31)

### Changed

- Plans store their worktrees under `~/.worktrees`. (2026-10-31)
