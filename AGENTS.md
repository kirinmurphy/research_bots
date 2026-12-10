# Working in this repository

This file is for coding agents changing the project. `CLAUDE.md` links here.

## Keep the changelog and decision records current

Two records travel with the code. Update them in the same pull request as the change they describe, not afterward.

### Changelog (`CHANGELOG.md`)

Add a line under `## [Unreleased]` for every change a user or developer of this project would notice: a new agent, tool, command, or setting; changed behavior or configuration; a removal; a fix to something that was broken.

- Use the Keep a Changelog groups: Added, Changed, Deprecated, Removed, Fixed, Security. Create a group only when it has an entry.
- One line per entry, written for the reader, not as a commit message. Link the PR or ADR when there is one.
- Skip changes nobody outside the work would notice: plan status moves, refactors with no behavior change, test-only edits, typo fixes.

### Architecture Decision Records (`docs/adr/`)

Write an ADR when a change makes a decision that is hard to reverse or shapes code other work depends on: choosing or replacing a framework, provider, or storage engine; moving a module boundary; changing a configuration contract such as environment variable names; or picking one approach over real alternatives. [The ADR README](docs/adr/README.md) has the full test.

- Start one with `scripts/new-adr.sh "Decision title"`, fill it in, and add its row to the index in `docs/adr/README.md`.
- Never rewrite an accepted ADR's decision. Write a new one and mark the old one `Superseded by NNNN`.
- When a plan's decision log gains an entry that meets the test, write the ADR in the same change. At plan close, check the log for any that were missed.
- A change that contradicts an accepted ADR needs a new ADR that supersedes it. Raise it with the user rather than silently diverging.

Before opening a pull request, check both: does this change need a changelog line, and does it make or reverse an architectural decision?
