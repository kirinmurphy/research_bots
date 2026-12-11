# Changing the tool

- `bin/research` is one Python file using only the standard library, compatible with Python 3.9. Keep it that way.
- Two modes, on purpose:
  - **Scripted steps** (`ingest`, `rank`): repeatable and checkable. The script builds each prompt from `agents/RULES.md`, the agent's `AGENTS.md` and the input, runs it in an empty folder with no tools, and writes every output file itself. Codex has no switch that turns tools off, so under Codex these steps run with `--sandbox read-only`: the agent can read files and run read-only commands, but cannot write. The prompt already carries everything the step needs, and the script checks quotes against the transcript either way.
  - **Navigation** (`ask`): open-ended questions. The CLI runs in the workspace with read-only tools, starts from the workspace's `AGENTS.md` map, and opens what it needs. The prompt opens with one line giving the resolved path of every procedure, and the engine's `agents/` folder is added as a readable folder (the runner's `add_dir_flag`) whenever any procedure comes from it. The script saves the answer.
- Nothing tool-specific belongs outside `runners.json`.
- `findings/`, `TOPICS.md` and `GOALS.md` are research data in the workspace: change them through `bin/research` or by the owner's hand.

## Engine and workspace

The script works with two folders ([ADR 0007](adr/0007-separate-the-engine-from-the-research-workspace.md)):

- **Engine**: the folder holding `bin/research`, found from the script's own real path, so a symlink on `PATH` works. It holds the default `runners.json`, `agents/`, `templates/workspace/` and `examples/workspace/`.
- **Workspace**: one user's research. The first match wins: `--workspace <folder>`, then `RESEARCH_WORKSPACE`, then the nearest folder at or above the current directory that holds `research.json`. A folder without `research.json`, or with a `version` other than 1, is refused. With no match, the command stops and points to `init`.

`init` runs before any workspace exists, so `main` handles it before resolving one. Every other command resolves the workspace first, then loads `runners.json`, then fills in the `--runner` default (`RUNNER`, then the config's `default_runner`). `where` skips loading the config, so it still runs when a workspace's `runners.json` is broken.

`runners.json`, `agents/RULES.md` and each `agents/<name>/AGENTS.md` resolve per file through `Roots.resolve`: the workspace's copy if it has one, otherwise the engine's. Nothing is merged inside a file. When the engine's own checkout is the workspace, nothing counts as an override. Command functions take a `Roots` value (engine and workspace) so tests can pass a temporary workspace with the real engine. `examples/workspace/` keeps its map files identical to `templates/workspace/`; a test checks this.
- Read and write files as UTF-8 through `read` and `write_atomic`, so a failed write never leaves a partial file a retry would trust. Change `TOPICS.md` only inside `topics_lock`, reading it there, so two runs cannot overwrite each other's topics.
- Run `python3 -m unittest discover -s tests` after changing the script. Tests never call a model or the network.

## Keep the changelog and decision records current

Two records travel with the code. Update them in the same pull request as the change they describe, not afterward.

### Changelog (`CHANGELOG.md`)

Add a line under `## [Unreleased]` for every change a user or developer of this project would notice: a new agent, tool, command, or setting; changed behavior or configuration; a removal; a fix to something that was broken.

- Use the Keep a Changelog groups: Added, Changed, Deprecated, Removed, Fixed, Security. Create a group only when it has an entry.
- One line per entry, written for the reader, not as a commit message. Link the PR or ADR when there is one.
- Skip changes nobody outside the work would notice: plan status moves, refactors with no behavior change, test-only edits, typo fixes.

### Architecture Decision Records (`docs/adr/`)

Write an ADR when a change makes a decision that is hard to reverse or shapes code other work depends on: choosing or replacing a framework, provider, or storage engine; moving a module boundary; changing a configuration contract such as environment variable names; or picking one approach over real alternatives. [The ADR README](adr/README.md) has the full test.

- Start one with `scripts/new-adr.sh "Decision title"`, fill it in, and add its row to the index in `docs/adr/README.md`.
- Never rewrite an accepted ADR's decision. Write a new one and mark the old one `Superseded by NNNN`.
- When a plan's decision log gains an entry that meets the test, write the ADR in the same change. At plan close, check the log for any that were missed.
- A change that contradicts an accepted ADR needs a new ADR that supersedes it. Raise it with the user rather than silently diverging.

Before opening a pull request, check both: does this change need a changelog line, and does it make or reverse an architectural decision?
