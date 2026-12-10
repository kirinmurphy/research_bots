# Changelog

Notable changes to this project, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The project has no versioned releases yet, so everything sits under Unreleased; when a release is cut, its entries move under a dated version heading.

Each entry says what changed for someone using or developing the project, in one line, and links the pull request or ADR when there is one.

## [Unreleased]

### Added

- Architecture Decision Records in `docs/adr/`, seeded with the decisions behind the Knowledge Researcher (ADRs 0001–0005), and `scripts/new-adr.sh` to start a new one.
- This changelog, and `CLAUDE.md` instructions for keeping it and the ADRs current.
- Backlog plans for transcript intake, research findings, persistence, technology evaluation, exploration priorities, research review, and orchestration. (2026-10-31)
- Plan workflow folders (`docs/plans/`) and domain namespaces: ingest, knowledge, strategy, agents. (2026-10-31)

### Changed

- Plans store their worktrees under `~/.worktrees`. (2026-10-31)
