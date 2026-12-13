---
id: v0m2qogb
next_action: Create the public engine repository research-bots (Migration step 3), run roborepo protect there after its first pull request passes CI, then run research where from this repository with the cloned engine; then rerun /plan-close.
blocked_by: []
depends_on: []
related: ["4neaqoaq"]
reviewed_commit: bcd4652
worktree: engine-workspace-split
---

# Separate the reusable research engine from the owner's research content

## Summary

Split this repository into two parts: a public **engine** (the `bin/research` script, its default
agent procedures, runner config, tests and docs) that anyone can clone and reuse, and a
**workspace** (goals, topics, findings, transcripts and any procedure overrides) that belongs to one
user. The engine learns to find a workspace through a `--workspace` flag, an environment variable,
or the folder it is run from, and `bin/research init` scaffolds a new workspace for a public user.

The goal is separation, not secrecy: the owner does not need their research kept private. The
owner's workspace is this existing repository, renamed `codethings-research` and left public, so it
keeps GitHub's branch rulesets, which GitHub Free offers only on public repositories. The engine is
published as a **fresh** public repository holding no history. The workspace keeps every past
finding in its own Git log. Any user can still keep their own workspace private.

## Terms

| Term | Meaning in this plan |
| --- | --- |
| Engine | Code and defaults that are the same for every user: `bin/research`, `runners.json`, `agents/` defaults, `tests/`, engine docs |
| Workspace | One user's research folder: `GOALS.md`, `TOPICS.md`, `findings/`, `sources/`, optional overrides |
| Override | A file in the workspace's `agents/` that replaces the engine's file of the same path |
| Map | The `AGENTS.md` file an agent CLI reads first in `ask` mode, describing what is where |
| Scripted step | `ingest`, `rank`: the script builds the prompt and the agent gets no tools |
| Navigation | `ask`: the agent CLI runs inside a folder with read-only tools and starts from the map |

## Context

The owner researches software practices from YouTube videos. The repository was just rebuilt from a
Mastra app into Markdown agent folders and one standard-library Python script (branch `folder-agents-research`, open as pull request kirinmurphy/research_bots#2 into `main`). The design principles already
decided are: harness- and model-agnostic, plain files over platforms, scripted steps for
repeatable checkable work, read-only navigation for open questions, and owner approval of rankings.

`main` does not hold the folder agents yet. On 2026-12-11 (`main` at `b442e75`, pull request head
still `bcd4652`) it held only the architecture records (`docs/adr/`, `scripts/new-adr.sh`,
`CHANGELOG.md`), a root `AGENTS.md` that tells coding agents to keep the changelog and the
decision records current, a `CLAUDE.md` that points to it, and `.gitignore`. Merging the pull
request into that `main` conflicts in one file: both sides added `AGENTS.md` (checked with
`git merge-tree`). `.gitignore` and `CLAUDE.md` merge cleanly, and the merge does not bring back
`docs/plans/`, which `main` removed. Migration step 1 says how to resolve the conflict.

The owner wants the engine to be reusable by anyone, separate from their own research. Today both
live in one root, in the public repository `kirinmurphy/research_bots` (an anonymous request to its
GitHub page returned HTTP 200 on 2026-12-10). The owner has said keeping their research private
matters little to them.

The owner's GitHub account is on the free plan, and the repository's agents push as a separate bot
account guarded by rulesets on `main` and `repo-plans` (the plan store branch). GitHub documents
that "Rulesets are available in public repositories with GitHub Free", and in private repositories
only on paid plans. Making a repository private on this account would turn those guards off.

## Goals

- Anyone can clone the public engine, run `bin/research init <folder>`, and research videos without
  reading or editing the engine's source.
- The engine repository holds no owner content: no goals, topics, findings or transcripts, in its
  files or its Git history.
- The owner keeps full Git history of their research, a remote backup, and the current commands.
- Navigation (`ask`) works the same in any agent CLI run through `bin/research ask`. Opening the
  workspace folder in Claude Code or Codex directly still works from the map, which points to
  `research where` for procedure paths.
- A workspace can override any agent procedure without forking the engine, and still receives engine
  improvements to procedures it did not override.

## Non-goals

- Packaging the engine for `pip`, Homebrew or another installer. Clone-and-run stays the install.
- Sharing a workspace between people, permissions, or a hosted UI. `GOALS.md` lists hosted
  services and team sharing as not a priority.
- Encrypting the workspace at rest.
- Hiding the owner's research. It may stay public.

## Current state

### How the script finds files

`bin/research` resolves one root and reads everything from it
(`ROOT = Path(os.environ.get("RESEARCH_ROOT") or Path(__file__).resolve().parent.parent)`):

| Read or written from `ROOT` | By |
| --- | --- |
| `runners.json` | `load_config`, at startup |
| `agents/RULES.md`, `agents/<name>/AGENTS.md` | `compose_prompt`, for every scripted step |
| `sources/transcript_<id>.txt` | `fetch_transcript` |
| `findings/videos/<id>.md`, `TOPICS.md` | `cmd_ingest` |
| `GOALS.md`, `TOPICS.md`, `findings/videos/*.md`, `TOPICS.proposed.md` | `cmd_rank`, `cmd_accept` |
| Working directory of the agent CLI, `--save` target; `ask --dir` folders are added with the runner's `add_dir_flag` | `run_navigate`, `cmd_ask` |

The navigate command in `runners.json` for Claude passes `--append-system-prompt-file AGENTS.md`,
a path relative to the working directory, so the map read in `ask` mode is whichever `AGENTS.md`
sits in `ROOT`. Nothing in the repository sets `RESEARCH_ROOT`. The tests call each command
function directly with a temporary folder as its root, and `CommandTests.setUp` copies the
repository's `agents/` into that folder, because there is no fallback to engine defaults. A separate
test, `test_map_points_only_to_files_that_exist`, checks that the repository's `AGENTS.md` stays
under 40 lines and names only paths that exist.

### Personal material in the public repository today

The repository is public, and the owner accepts that. Migration step 3 copies none of it into the
engine repository. Checked on 2026-12-10 against every commit reachable from `origin`
(branches `main`, `folder-agents-research`, `repo-plans`):

| Material | Where |
| --- | --- |
| No credentials | No match for key patterns (`sk-…`, `AKIA…`, `ghp_…`, private key headers) and no `.env` file in any commit |
| Owner's personal email as commit author | 8 commits; the bot's noreply address authors the rest |
| Goals, topics, findings, 30 short transcript quotes | `GOALS.md`, `TOPICS.md`, `findings/` |
| A local project path | `README.md` example |
| RoboRepo plans, including a link to the private `roborepo-alpha` repository | Plan store (`repo-plans`) and the history of the removed `docs/plans/` |

## Proposed design

### Proposed classification of every path

The Class column is this plan's proposal, not current behavior. It covers every path tracked on `main` once the folder-agents pull request is merged into it (Migration step 1).

| Path | Class | Notes |
| --- | --- | --- |
| `bin/research` | Engine | Must learn the engine/workspace split |
| `runners.json` | Engine default | A workspace may override it (own models, own runner) |
| `agents/RULES.md` | Engine default | Overridable |
| `agents/extractor/AGENTS.md`, `agents/prioritizer/AGENTS.md` | Engine default | Overridable. The output formats are parsed by the script (`## Candidate topics`, `Quote:` lines), so an override that changes them breaks `ingest` |
| `agents/apply/AGENTS.md` | Engine default | Says "When the target is this folder, also read `docs/development.md`": must be reworded for a workspace |
| `tests/` | Engine | |
| `docs/development.md` | Engine | After step 1 it also holds the changelog and decision-record upkeep rules moved out of `main`'s `AGENTS.md` |
| `README.md` | Engine, needs a rewrite | Mentions a local project path in an example |
| `AGENTS.md`, `CLAUDE.md` | Split | Today they map research content. Engine keeps a developer map; workspace gets the research map from a template |
| `.gitignore` | Split | Engine ignores `__pycache__/`, `.DS_Store`, `.env`; workspace ignores `sources/`, `TOPICS.proposed.md`, `.DS_Store`, `.env` |
| `GOALS.md` | Content (template) | Owner's version names RoboRepo. Engine ships a blank template |
| `TOPICS.md` | Content (template) | Engine ships an empty template with `## Ranked` and `## Inbox`, which the script needs, and `## Done` |
| `findings/videos/*.md` | Content | 3 files, 10 transcript quotes each |
| `findings/applied/*.md` | Content | Two variants (`.claude`, `.codex`) applying one video to research-bots itself; the `.claude` one mentions RoboRepo |
| `sources/` | Content | Not in Git today |
| `research.json` | Workspace (new) | Marks a folder as a workspace; added to this repository in Migration step 2 |
| `templates/workspace/` | Engine (new) | What `init` copies into a new workspace |
| `examples/workspace/` | Engine (new) | One mock workspace from an invented video |
| `.github/workflows/` test workflow | Engine (new) | Runs the tests on pull requests, so `roborepo protect` can require it |
| `docs/plans/` | Gone | Only on the folder-agents branch; `main` removed it when plans moved to the plan store on `repo-plans`, and merging that branch does not restore it |
| `docs/adr/` (all of it, including the new 0007), `scripts/new-adr.sh`, `CHANGELOG.md` | Content, kept whole | `codethings-research` keeps every ADR, its index and template unchanged, so no link breaks there. Step 5 does not delete them |
| `docs/adr/0007-…` | New in step 2 | Records the engine/workspace split; see the Implementation plan |
| Copies of ADRs 0006 and 0007, `docs/adr/README.md`, `docs/adr/template.md`, `scripts/new-adr.sh` | Engine | Copied in step 3. 0006's links to ADRs 0002–0005 become links to those files in `codethings-research`; the README index lists only 0006 and 0007. The engine starts a new `CHANGELOG.md` |

```mermaid
flowchart LR
  subgraph Engine["Public engine repo (clone)"]
    S[bin/research]
    D[agents/ defaults]
    R[runners.json]
    T[templates/workspace/]
  end
  subgraph WS["Workspace (owner: this repo, public)"]
    M[research.json marker]
    G[GOALS.md / TOPICS.md]
    F[findings/ sources/]
    O[agents/ overrides, optional]
    A[AGENTS.md map]
  end
  S -- "finds via --workspace, RESEARCH_WORKSPACE or cwd walk-up" --> M
  S -- "reads first, per file" --> O
  O -. "missing file falls back to" .-> D
  T -- "bin/research init copies" --> WS
```

### Locating the workspace

The script resolves two roots: `ENGINE`, from the script's own real path (as `ROOT` is today), and
`WORKSPACE`, by the first rule that matches:

1. `--workspace <folder>` on the command line.
2. `RESEARCH_WORKSPACE` in the environment.
3. The nearest folder at or above the current directory that holds `research.json`.

If none matches, the command stops with `error: no workspace found; run bin/research init <folder>
or pass --workspace`. `research.json` is the marker because a common filename such as `AGENTS.md`
or `TOPICS.md` could match an unrelated folder; it holds `{"version": 1}` so a later format change
can be detected. The `RESEARCH_ROOT` override is removed. Command functions take the engine and workspace roots
separately, so tests can pass a temporary workspace and the real engine.

Two commands need care. `init` runs before any workspace exists, so it skips workspace
resolution and takes its target folder as an argument. And `main` loads `runners.json` before it
builds the argument parser today (`load_config(ROOT)`, then `config["default_runner"]` as the
`--runner` default), so the script must resolve the workspace first: read `--workspace` with a
first-pass `parse_known_args`, or the environment and walk-up, then load the workspace's
`runners.json` if it has one and the engine's otherwise.

The script is meant to be put on `PATH` (a symlink to `bin/research`), so the owner can run
`research rank` from inside the workspace.

### Overrides

Each engine file the script reads from `agents/`, plus `runners.json`, resolves per file: the
workspace's copy if it exists, otherwise the engine's. There is no merging inside a file. A new
command, `bin/research where`, prints each resolved path and whether it is an override, so a user
can see why an agent behaves differently from the defaults. `init` copies no procedures, so a
workspace receives engine updates until it chooses to override a file.

### Navigation and the map

The workspace owns its map: `init` copies `templates/workspace/AGENTS.md` into the workspace, with
a `CLAUDE.md` that points to it. The map describes the workspace (goals, topics, findings) and says
where procedures live with a stable phrase, "Procedures: run `research where` or read the paths in
the prompt", rather than a path.

`run_navigate` keeps running the agent CLI with the workspace as its working directory. It already accepts extra readable folders (`ask --dir`, passed with the runner's `add_dir_flag`); the change reuses that path to add:

- the engine's `agents/` folder as an extra readable folder (`--add-dir` for Claude; Codex's
  read-only sandbox is expected to read outside the working directory, an assumption checked by
  the Codex manual check under Validation), only when at least one procedure resolves to the engine;
- one line at the start of the prompt listing the resolved procedure paths, so `Follow
  agents/apply/AGENTS.md` works whether the file is an override or a default.

A user who opens the workspace in Claude Code or Codex directly gets the map but not the prompt
line; the map's pointer to `research where` covers that case.

The engine repository gets its own short `AGENTS.md`/`CLAUDE.md` for people changing the engine,
pointing to `docs/development.md`. It carries the section on keeping `CHANGELOG.md` and the
decision records current, which `main`'s `AGENTS.md` holds today and `docs/development.md` holds
between steps 1 and 3.

### Scaffolding with `init`

`bin/research init <folder>` creates the folder if missing, leaves a folder that already has
`research.json` unchanged (prints that it is already a workspace and exits 0, so a rerun is safe), and copies `templates/workspace/`:
`research.json`, `AGENTS.md`, `CLAUDE.md`, a blank `GOALS.md` with headings and prompts, an empty
`TOPICS.md` with `## Ranked`, `## Inbox`, `## Done`, and a `.gitignore` for `sources/`, `.DS_Store`, `.env` and
`TOPICS.proposed.md`. It prints the next commands: edit `GOALS.md`, then `research ingest <url>`.
It does not run `git init`; the README says why history is worth having.

## Migration

The owner's workspace is this repository, renamed `codethings-research`; the engine moves out to
a new public repository, `kirinmurphy/research-bots`. That name differs from today's
`research_bots` (hyphen, not underscore): `https://github.com/kirinmurphy/research-bots` returned
HTTP 404 on 2026-12-10, so it is free, and the redirect from `research_bots` to
`codethings-research` keeps working after the rename.

RoboRepo ties a plan to one repository, one worktree and one pull request, so the steps deliver in
different ways:

| Step | Repository | Delivered as |
| --- | --- | --- |
| 1 | `research_bots` | The existing folder-agents pull request, merged by the owner before `/plan-execute` starts |
| 2 | `research_bots` | This plan's pull request |
| 3 | `research-bots` (new) | One initial commit pushed by the owner, after step 2 merges (Post-merge checks) |
| 4 | — | Owner check (Post-merge checks) |
| 5 | `research_bots` | A quick change: one pull request with no plan, since a content repository has no plan store |
| 6 | Both | Owner actions: set up the engine's plan store, move plans, rename |

1. Merge the open folder-agents pull request (kirinmurphy/research_bots#2) into `main`, so the split
   starts from the current engine. Its `AGENTS.md` conflicts with `main`'s. Resolve it by keeping
   the research map as the root `AGENTS.md`, moving `main`'s "Keep the changelog and decision
   records current" section, unchanged, into `docs/development.md`, and adding one map row that
   sends anyone changing the script, procedures or docs to `docs/development.md` first; the
   pull request's own `CHANGELOG.md` lines say where the upkeep rules now live. The map
   stays under the 40 lines `test_map_points_only_to_files_that_exist` allows (28 today), and the
   tests must pass after the merge.
2. In this repository, on a feature branch: add workspace resolution, overrides, `where`, `init`,
   `templates/workspace/`, `examples/workspace/`, the reworded apply procedure, the
   `docs/development.md` update, the tests below, ADR 0007, the changelog lines, and a
   `research.json` at the root. The root `AGENTS.md`/`CLAUDE.md` stay the research map, so
   the repository keeps working as both engine and workspace during this step.
3. After step 2 merges, create the public repository `research-bots` with no history from merged
   `main`, so only reviewed code reaches it: copy only the engine paths from the
   classification table into a new folder named `research-bots-engine` (not `research-bots`; see
   the folder-name note under step 6), review each file for owner content and personal mentions (README example
   path, ADRs), write the engine's developer map (`AGENTS.md`, `CLAUDE.md`), public `README.md` and
   engine `.gitignore` and a new `CHANGELOG.md` in that folder, copy ADRs 0006 and 0007 and the ADR
   tooling with 0006's links to older ADRs pointing at `codethings-research`, point the root map test at the developer map, and add a
   GitHub Actions workflow that runs `python3 -m unittest discover -s tests` on pull requests.
   The owner creates the empty public repository on GitHub (agents cannot create repositories),
   commits once with their GitHub noreply address as author, and pushes. Then, inside the new
   repository, the owner runs `roborepo git github setup`, which invites the bot account and
   offers `roborepo protect`. `protect` reads required checks from a passing pull request run and
   leaves the check rule out when there is none, so the owner runs `roborepo protect` again after
   the engine's first pull request passes CI.
4. The owner clones the engine into a local folder not named `research-bots` (for example
   `research-bots-engine`; see the folder-name note under step 6), puts its `bin/research` on `PATH`, and runs `research where` and
   `research rank` from this repository. The cloned engine finds this repository through
   `research.json`. Until step 5, `where` lists this repository's own `agents/` files and
   `runners.json` as overrides, because they still exist here; `rank` must work. Step 5 waits
   until it does. After step 5, `where` should show every procedure coming from the engine.
5. In this repository, as a quick change on a second branch: delete the engine paths (but keep
   `docs/adr/`, `scripts/new-adr.sh` and `CHANGELOG.md`), keep content and
   `research.json`, replace the root `AGENTS.md`/`CLAUDE.md` with the template map plus one line saying
   `docs/adr/` is the record of the engine's design before the split (no upkeep rules: no new ADRs
   are written here), replace
   `.gitignore` with the workspace one, and replace `README.md` with a short note on where the
   engine lives and how to run it against this folder.
6. After this plan closes, the owner moves the other plans to the engine. RoboRepo has no move
   command yet, so each plan is saved into the new store and then archived in the old one:
   1. Run `/plan-suite-init` in the engine's checkout, so that it runs
      `roborepo plans init --repo-name research-bots-engine`,
      with namespaces `ingest`, `knowledge`, `strategy` and `agents`, so the moved filenames stay
      valid. Folder-name note: RoboRepo names a repository's worktree folder after its
      `worktreeRepoName`, or after the checkout folder when it has no store. This repository's
      store already uses `research-bots`, so `~/.worktrees/research-bots` is taken; `plans init`
      refuses a folder in use, and two repositories sharing one would mix their worktrees.
   2. For each plan, `roborepo plans show <id>` here, then `roborepo plans save <file>` there.
      `save` keeps the id but always files the plan in `backlog/`: the live
      `agents-lightweight-orchestration` plan stays there; each archived record first gets a
      placeholder `next_action` (backlog requires one), then is archived again in the new store with
      `/plan-archive`, which clears it. Run `roborepo plans validate` once all are in, then
      `roborepo plans order place` for the live plan, since order is kept per repository.
   3. Here, archive the live plan's source copy with the reason "Moved to the research-bots plan
      store". The archived records need no change here. This plan stays completed here.
   4. Rename this repository to `codethings-research` on GitHub and update the local remote URL
      (`git remote set-url origin …`). RoboRepo identifies a repository by its remote, so check
      that the portal lists it under the new name. Stop using its plan store, since a content
      repository needs none; the `repo-plans` branch stays as a record. `roborepo protect` keeps
      its `repo-plans` ruleset there, which is harmless, and the Plans page may show the
      repository as not set up.

Nothing in this repository's history is rewritten, and it stays public, so its rulesets keep working.

## Options considered for where the workspace lives

The design above keeps the owner's workspace in option 1. These were the alternatives compared. Option 1 works public or private; on GitHub Free, only the public form keeps rulesets.

| | 1. Separate Git repo (recommended) | 2. Plain folder backed by Dropbox | 3. Database or hosted store |
| --- | --- | --- | --- |
| Privacy | Owner's choice; public keeps free rulesets; transcripts stay local (ignored) | Private to the Dropbox account | Depends on the provider; another party holds the data |
| Backup | Every push; plus any local backup | Continuous, with Dropbox's file version history | Provider-managed |
| History | Full Git history, diffs of every ranking accepted | Per-file versions only, for the Dropbox account's retention window; no commit grouping | Only if built |
| Any agent CLI can navigate it | Yes: plain files | Yes, if files are kept downloaded locally | No: agents read files with `Read`/`Grep`; a store needs export or a connector |
| Setup for a public user | `bin/research init`, then `git init` if they want history | `bin/research init` into a synced folder | Service, schema, credentials |
| Sync conflicts | Explicit merges; rare for one person | Silent "conflicted copy" files when two machines edit offline | Handled by the store |
| Fits `GOALS.md` | Yes | Yes | No: "Hosted services" is listed as not a priority |

### Git inside Dropbox

Running a Git repository in a Dropbox folder is a known source of corruption (reported widely; not
tested here). Dropbox syncs each file separately and not atomically, so another machine can see a
`.git` folder mid-write; edits on two machines produce "conflicted copy" files inside `.git/refs`
or the index; and on macOS, Dropbox's online-only files can make objects look present but not yet
downloaded, which breaks Git and an agent's `Read`. For one machine the risk is low but not zero.

Option 2 is safe when it stays a plain folder **without** Git, or when the Git working tree lives
outside Dropbox and only a `git bundle` or a bare repository pushed from one machine sits inside
it. Both give up something option 1 has for free, so option 2 is offered as a fallback for public
users who do not want GitHub, not as the owner's setup.

### A database or hosted store

The navigation design depends on an agent CLI opening plain files. A database would need an export
step or a connector before any agent could read it, adds a service and credentials to maintain, and
solves sharing and search problems the owner has ruled out of scope. Revisit only if the workspace
outgrows `Grep` (thousands of findings) or several people must share one.

### Turning this repository into the engine instead

Keeping this repository as the engine and moving content out would carry the owner's content in the
engine's history, unless every branch were rewritten (`git filter-repo` over paths and author email)
and force-pushed. A fresh engine repository needs no rewrite, and the content keeps its history
where it is.

## Implementation plan

- [x] Confirm the folder-agents pull request is merged into `main` with its `AGENTS.md` conflict resolved as Migration step 1 describes, and branch from that `main`; if it is not merged, stop and report, since this plan changes code that only that pull request adds
- [x] Split `ROOT` into `ENGINE` and `WORKSPACE`; add `--workspace`, `RESEARCH_WORKSPACE`, walk-up to `research.json`, and the no-workspace error; resolve the workspace before loading `runners.json`, and exempt `init`
- [x] Resolve `agents/RULES.md`, `agents/<name>/AGENTS.md` and `runners.json` per file, workspace first
- [x] Add `bin/research where`
- [x] Add `research.json` at this repository's root
- [x] Update `docs/development.md` for the engine and workspace roots, overrides, and the navigation bullet
- [x] Add `bin/research init` and `templates/workspace/`
- [x] In `run_navigate`, add the engine `agents/` folder as a readable folder and the resolved-paths prompt line
- [x] Reword `agents/apply/AGENTS.md` step 2 so it does not assume the engine and workspace share a folder
- [x] Pass engine and workspace roots to the command functions in tests, stop copying `agents/` into the temporary folder, copy `TOPICS.md` from `templates/workspace/` instead of the root, and add the tests under Validation
- [x] Add the map check of `test_map_points_only_to_files_that_exist` for `templates/workspace/AGENTS.md`; the existing check keeps covering the root research map in this repository
- [x] Add `examples/workspace/`: one mock workspace built from an invented video and transcript, like the test fixtures
- [x] Write ADR 0007 with `scripts/new-adr.sh "Separate the engine from the research workspace"`: two roots, the `research.json` marker, `RESEARCH_ROOT` replaced by `--workspace` and `RESEARCH_WORKSPACE`, per-file overrides with no merging, and the fresh public engine repository; add its row to the index in `docs/adr/README.md`. It extends ADR 0006 and does not supersede it
- [x] Add `CHANGELOG.md` lines under `## [Unreleased]`: Added for `init`, `where`, `--workspace`, `RESEARCH_WORKSPACE` and workspace overrides; Removed for `RESEARCH_ROOT`

## Not tested

Run from this branch's checkout (the `engine-workspace-split` worktree) before merge. Each uses the owner's own agent CLI accounts.

- [x] Rank this repository's research with the branch's engine: `bin/research rank`. Expected: `TOPICS.proposed.md` is written in this folder, the diff prints, and no warning says a topic was dropped. Then delete `TOPICS.proposed.md` (or accept it). Needs a person: it runs a model through the owner's Claude account, and the owner judges the ranking. — Run by the user 2026-12-12 at 2e77ccb: `bin/research rank` (twice) → `TOPICS.proposed.md` written in the worktree, diff printed, no dropped-topic warning, all 15 inbox topics ranked or merged; Confirmed by the user 2026-12-12: "Yes, looks right". `TOPICS.proposed.md` deleted afterwards.
- [x] Ask a question under each runner: `bin/research ask "What should I research next?"`, then `bin/research --runner codex ask "What should I research next?"`. Expected: both answers name items from this repository's `TOPICS.md` and reason from `GOALS.md`. Needs a person: it uses the owner's Claude and Codex accounts, and the owner judges the answers. — Run by the user 2026-12-12 at 2e77ccb: `bin/research ask …` and `bin/research --runner codex ask …` → both named Inbox topics from `TOPICS.md` and reasoned from `GOALS.md`; Confirmed by the user 2026-12-12: "Yes, both look right"
- [x] Check that Codex can read the engine's procedures from a separate workspace: `bin/research init "$TMPDIR/ws-check"`, then `bin/research --workspace "$TMPDIR/ws-check" --runner codex ask "Quote the first heading and the first step of agents/apply/AGENTS.md exactly."`. Expected: the answer quotes `# Apply` and step 1 ("Read `GOALS.md`, then the video's findings file…") from the engine's file. If Codex says it cannot read the file, its runner in `runners.json` needs an extra-folder setting, which belongs in this pull request. Repeat with `--runner claude` to confirm `--add-dir` works too. Needs a person: it uses the owner's Codex and Claude accounts. — Run by the user 2026-12-12 at 2e77ccb: `bin/research --workspace <fresh init workspace> --runner codex ask …` and `--runner claude ask …` → both answers quoted `# Apply` and step 1 ("Read `GOALS.md`, then the video's findings file in `findings/videos/`.") exactly from the engine's file

## Post-merge checks

Migration steps 3 and 4, and the checks that need them, by the owner after this plan's pull request
merges.

- [x] Create the public engine repository `kirinmurphy/research-bots` as Migration step 3 describes: a fresh copy of the engine paths into a folder named `research-bots-engine`, its developer map (`AGENTS.md`, `CLAUDE.md`) carrying the upkeep section, public `README.md`, engine `.gitignore`, a new `CHANGELOG.md`, ADRs 0006 and 0007 with the ADR tooling and 0006's links to older records pointing at `codethings-research`, the root map test pointed at the developer map, and a CI workflow running `python3 -m unittest discover -s tests`. Expected: the tests pass in that folder, and `git log --all` there shows one commit and no personal email address. Needs the merge: the copy is taken from merged `main`, so only reviewed code reaches the public repository. Needs a person: agents cannot create GitHub repositories; the owner creates it, commits and pushes, and runs `roborepo git github setup` there. — Run by the user 2026-12-13 at 53a2a92: the agent built the copy from merged `main` (`git archive` of the engine paths) into `~/projects/activedev/research-botsss`, the owner's folder name in place of `research-bots-engine`, with the developer map's upkeep section, the public `README.md`, engine `.gitignore`, a new `CHANGELOG.md`, ADRs 0006 and 0007 with `docs/adr/README.md` indexing only those two, the ADR template and `scripts/new-adr.sh`, 0006's links to ADRs 0002–0005 pointing at `codethings-research`, the root map test checking the developer map, and `.github/workflows/test.yml`; `python3 -m unittest discover -s tests` there → 44 tests OK; `git rev-list --all --count` → 1. The owner committed and published it as 71e28ea11198deaa12d0bb588c1c9bb29051f86a and ran `roborepo git github setup` there (bot given Write access, invitation accepted). Verified by agent 2026-12-13: `git log --all --format='%ae %ce'` in that folder shows 71e28ea authored and committed with the owner's GitHub noreply address; GitHub lists 71e28ea as the first commit of `kirinmurphy/research-bots` `main`. Later commits on that `main` (pull request #1 and its merge, 8a18f7c) are outside this check.
- [x] In `research-bots`, after its first pull request passes CI, the owner runs `roborepo protect` again. Expected: `roborepo protect --check` reports the repository protected, with the test workflow as a required check. Needs the merge: the engine repository exists only after the item above. Needs a person: it changes repository rulesets on GitHub. — Run by the user 2026-12-13 at 53a2a92: the engine's first CI run on `main` failed for test (3.9) because `ubuntu-latest` has no Python 3.9 build; its first pull request, kirinmurphy/research-bots#1 (pins `runs-on: ubuntu-24.04`), passed CI 2/2 (test (3.9), test (3.13)); the owner then ran `roborepo protect` in the engine folder → "Branch protection for kirinmurphy/research-bots is protected… Required CI checks: test (3.13), test (3.9)". Verified by agent 2026-12-13: `roborepo protect --check` in the engine folder → protected, rulesets `roborepo-plans`, `roborepo-main-integrity` and `roborepo-main-merge` match the policy, required CI checks test (3.13), test (3.9); pull request #1 merged as 8a18f7c, whose CI passed 2/2.
- [x] The owner clones the engine into `research-bots-engine`, puts its `bin/research` on `PATH`, and runs `research where` from this repository. Expected: `where` lists this repository's `agents/` files and `runners.json` as overrides. The same lookup was checked before merge on 2026-12-11 at 9d6b5c8 from a scratch copy of the engine files: it listed `runners.json` and all four procedure files as overrides with this repository's paths; running `rank` against this branch is under Not tested. Needs the merge: it runs the engine cloned from the public repository, which exists only after the first item. — Run by the user 2026-12-13 at 53a2a92: `~/.local/bin/research` links to `~/projects/activedev/research-botsss/bin/research`; `research where` from this repository → engine `research-botsss`, workspace `research-bots`, and `runners.json`, `agents/RULES.md` and `agents/{apply,extractor,prioritizer}/AGENTS.md` all `override` with this repository's paths. Verified by agent 2026-12-13 with the same command and result. It ran from the owner's original engine folder, whose commit 71e28ea is the one on GitHub, not from a fresh clone.

## Completion summary

The engine and workspace are separate. `bin/research` finds its workspace by `--workspace`, `RESEARCH_WORKSPACE` or the folder it runs from, `init` scaffolds a new one, and `where` shows which files a workspace overrides. The public engine repository `kirinmurphy/research-bots` holds a fresh copy of the engine with CI and branch protection, and this repository now runs as a workspace against it. Migration steps 5 and 6 remain as follow-ups outside this plan.

## Follow-ups outside this plan

Not checklist items: RoboRepo ties this plan to one pull request in this repository.

- Migration step 5, as a quick change in this repository after the owner's check in step 4.
- Migration step 6, by the owner after this plan closes.

## Validation

Tests live in `tests/test_research.py` and use the fake agent and fake transcript tool, so they need
no network or model. Run `python3 -m unittest discover -s tests`.

| Behavior | Test asserts |
| --- | --- |
| Workspace by flag, by env, by walk-up from a subfolder | `rank` writes `TOPICS.proposed.md` in that workspace and nothing in the engine folder |
| No workspace | Exit 1 with the `init` hint; no files written |
| Procedure override | A workspace `agents/extractor/AGENTS.md` text reaches the fake agent's prompt; without it the engine default does |
| `runners.json` override | A workspace runner name is accepted |
| `init` | Creates the listed files; a second run changes nothing and says so; `ingest` then works in the new folder |
| `where` | Prints override versus default for each file |
| Navigate | The fake navigate command receives the engine `agents/` folder and the resolved-paths line |
| No `RESEARCH_ROOT` | Setting it no longer changes which folder a command reads; only the three workspace rules do |
| Template map | `templates/workspace/AGENTS.md` stays under 40 lines and names only paths that exist in a freshly initialized workspace |

The checks that need the owner's accounts or the public engine repository are under Post-merge
checks.

## Documentation impact

| Doc | Update |
| --- | --- |
| `README.md` (engine) | Rewrite for a public user: install, `init`, workspace lookup, overrides, `where`, and the output formats the script parses, which an override must keep |
| `agents/apply/AGENTS.md` (engine) | Step 2 no longer assumes the engine and the target share a folder |
| `docs/development.md` | Add how the script resolves the engine and workspace roots and overrides; update the navigation bullet, which says the CLI runs "in this folder", to say it runs in the workspace |
| `AGENTS.md`, `CLAUDE.md` (engine) | Become a developer map, including the changelog and decision-record upkeep section from `main` |
| `templates/workspace/AGENTS.md` | New: the research map every workspace starts from |
| `docs/adr/0007-…`, `docs/adr/README.md` (this repository) | New ADR for the split, and its index row |
| `CHANGELOG.md` (this repository) | Added and Removed lines for the new commands, the workspace setting and `RESEARCH_ROOT` |
| `docs/adr/README.md`, ADRs 0006 and 0007 (engine) | Index lists only ADRs 0006 and 0007; 0006's links to ADRs 0002–0005 point to `codethings-research` |
| `CHANGELOG.md` (engine) | New, starting with the split |
| `tests/test_research.py` map check | Checks the engine's developer map and the template map instead of today's research map |
| `README.md` (this repository after migration) | Short: where the engine is, how to run it here |
| `examples/workspace/` (engine) | New: one mock workspace showing goals, topics and one findings file |

## Risks

- An override of `extractor` or `prioritizer` that changes the output format breaks quote checks or
  topic parsing silently. Mitigation: `where` marks overrides; the README names the formats the
  script parses.
- An engine update that changes a procedure's output format will not reach a workspace that
  overrode that file. Accepted by the owner: merging Markdown procedures would add the kind of
  machinery `GOALS.md` asks to avoid ("not a platform to maintain"). `research where` shows which
  files are overrides.
- Owner content could reach the engine repository through a careless copy. Mitigation: step 3 copies an
  explicit path list, not "everything except content", and the owner reviews the single commit.

## Review

### Findings

- [x] Post-merge checks: the `ask` checks under Claude and Codex, and `rank`, could run against this branch before merge, so their "Needs the merge" reason did not hold — moved to Not tested as owner checks with exact commands (plan only)
- [x] `docs/development.md`: the general "read and write files as UTF-8" and "run the tests" rules sat under the new Engine and workspace heading — moved back to the general list (516b7ee)

### Verification

- CI: no checks reported at 2e77ccb (the repository has no CI workflow; CodeRabbit reviewed 516b7ee only). Local gate at 2e77ccb: `python3 -m unittest discover -s tests` → 44 tests OK. The CodeRabbit fixes in 2e77ccb came after the last Validator pass and were not revalidated.
- Validation: clean on pass 3 at 516b7ee (fresh-context subagent); 44 tests OK on Python 3.9.6
- Pass 2 (fresh-context subagent) at 516b7ee: one actionable finding (the post-merge reasons above), fixed in the plan; no code findings; 44 tests OK
- Pass 1 (fresh-context subagent) at 9d6b5c8: one actionable finding, fixed above; `python3 -m unittest discover -s tests` → 44 tests OK on Python 3.9.6
- Review 2026-12-12: pull request kirinmurphy/research_bots#5 was merged into `main` as 53a2a92 before this review; its tree is identical to 2e77ccb. No CI checks reported on the pull request (no workflow).
- Review 2026-12-12: `python3 -m unittest discover -s tests` → 44 tests OK at 2e77ccb (Python 3.9.6)
- Review 2026-12-12: Validator pass 1 (fresh-context subagent) at 2e77ccb, covering the CodeRabbit fixes: clean, no blocking or actionable findings
- Manual: all three Not tested owner checks run by the user at 2e77ccb (see Not tested)
- Approval: the user answered "Approve 2e77ccb" in /plan-review on 2026-12-12, after the pull request had merged
- Close 2026-12-12: `python3 -m unittest discover -s tests` → 44 tests OK at 53a2a92 on `main` (no CI workflow, so no CI result exists for that commit); docs of record (`README.md`, `docs/development.md`, `CHANGELOG.md`, `docs/adr/README.md`, `agents/apply/AGENTS.md`) checked against the landed code; `bin/research --workspace examples/workspace where` lists every file as an engine default
- Close 2026-12-13: `main` unchanged at 53a2a92; `python3 -m unittest discover -s tests` → 44 tests OK; `roborepo plans approval` → fresh at 2e77ccb (the branch tip); `roborepo plans landed` → landed at 53a2a92; `roborepo plans validate` → no findings; no CI workflow in this repository, so no CI result exists for 53a2a92
- Post-merge checks 2026-12-13: all three settled (engine repository created, protected with both test jobs required, `research where` lists this repository's overrides); see Post-merge checks
- Not verified: `research where` from a fresh clone of the public engine, rather than the owner's original engine folder at the same commit
- Absorbing commit: 53a2a9252930a1e4e64d622496f9f070ccddd072

### Result

- Status: complete
- Reviewed implementation commit: 2e77ccbec1b3cfd05366467ced35f67c56a47133
- Base commit: 0949179c1296b984047f23c37dca93bdf9d0c5df

### Approval
- Decision: approved
- Reviewed implementation commit: 2e77ccbec1b3cfd05366467ced35f67c56a47133
- Confirmed by: human

## Decision Log

Answers from the owner, 2026-12-10:

- This repository, which holds the research, is renamed `codethings-research`. The engine is a new
  repository named `research-bots`.
- The content repository's one-time cleanup (step 5) is a quick change, not a plan.
- Both repositories stay public, so rulesets keep guarding the bot on GitHub Free.
- The engine repository gets a plan store; `codethings-research` needs none, as a content
  repository. The other plans in this repository's store, live and archived, move to the engine's.
- Transcripts are not backed up; a lost machine means re-fetching them.
- The engine ships one mock example workspace, built from an invented video, and no real findings.
- Only ADR 0006, the current design, is copied to the engine, with the ADR tooling;
  `codethings-research` keeps every ADR, including the Mastra-era records. (2026-12-11)
- A workspace override does not receive engine updates to that file; accepted. (2026-12-11)

Made during implementation, 2026-12-11:

- `--runner`'s default is filled in after the workspace is resolved, from one parser, instead of a first-pass `parse_known_args` for `--workspace`. Alternatives: the two-pass parse the plan suggested. Chosen because one parser keeps `--help` and errors in one place, and `init` and `where` can skip loading `runners.json`.
- `--workspace` and `RESEARCH_WORKSPACE` must name a folder holding a valid `research.json`, not just any folder. Alternative: accept any folder. Chosen because the marker is what makes a folder safe to write findings into; a mistyped path now fails instead of filling an unrelated folder.
- `research where` runs without loading `runners.json`, so it still works when a workspace's copy is broken, which is when a user most needs it.
- When the engine's checkout is itself the workspace (this repository until Migration step 5), no file counts as an override. Alternative: report every file as an override there. Chosen because nothing is being replaced, and it keeps `ask` from adding the engine's `agents/` folder twice.
- The template `.gitignore` also ignores `.research.lock`, the lock file the script creates in the workspace; the plan's list omitted it.
- The template `CLAUDE.md` is one `@AGENTS.md` import line, not a symlink, so `init` copies it the same way on every platform.
- The template map test resolves each path as `research where` would (workspace, then engine) and treats `findings/` as generated, because a new workspace has no `agents/` of its own. It still fails on any path that resolves nowhere.
- `examples/workspace/` keeps its invented transcript in Git (a `.gitignore` exception), so a test can check its quotes; the same test keeps its map files identical to the template.
- The README was rewritten for a public user in this change rather than in Migration step 3, since it describes commands this change adds; its example project path is now `~/projects/my-app`.

Settled during promotion, 2026-12-11:

- The split gets ADR 0007, because it changes a configuration contract (`RESEARCH_ROOT`) and a
  module boundary, which the repository's ADR rules cover. The engine copies it with 0006: the
  owner's reason for copying only 0006 was that it is the current design, and 0007 is too.
- The `AGENTS.md` conflict between the folder-agents pull request and `main` is resolved by moving
  `main`'s upkeep section into `docs/development.md`, because the research map must stay under 40
  lines and the engine's developer map takes the section back in step 3.
- Creating the engine repository and the owner's checks moved from the checklist to Post-merge
  checks: they copy from merged `main` and need the owner's accounts.

## Open questions

None. All were answered; see the Decision Log.
