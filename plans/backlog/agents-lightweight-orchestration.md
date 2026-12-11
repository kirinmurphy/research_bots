---
id: 4neaqoaq
next_action: Wait for the engine/content split plan to land its code, then run /plan-promote on this plan; meanwhile the researcher procedure and hands-on OpenCode checks can start.
blocked_by: []
depends_on: ["v0m2qogb"]
related: []
reviewed_commit: bcd4652
worktree:
---

# Keep research agents as Markdown folders and add in-depth topic research

## Summary

research-bots runs its agents as folders of Markdown, sequenced by one Python script that calls
whichever agent CLI is configured. This plan takes that design toward the owner's two goals:

1. **Managing tailored agents:** keep Claude Code as the default runner, add OpenCode as the first
   new one, and make any further runner (Gemini, cheap open models) a small addition when the owner
   wants it, with every runner reporting whether it is installed and what it can do.
2. **Prioritizing research topics:** add an in-depth research step for a ranked topic, and check the
   ranking's numbers against its sources.

Before building on the video that inspired the folder design, the plan tests that video's claims on
this repository and records which ones to adopt. It also records the options compared, what the
design cannot do yet and what would justify adding a framework, and what happens to the eight
backlog plans written for Mastra.

## Terms

| Term | Meaning in this plan |
| --- | --- |
| Agent | A folder under `agents/` whose `AGENTS.md` holds one procedure, such as `extractor` or `prioritizer` |
| Runner | One entry in `runners.json`: the command lines that send a prompt to an agent CLI (today `claude` and `codex`) and read its answer |
| Mode | Which template of a runner a command uses: `command` for scripted steps, `navigate` for `ask`, and the new `research` for deep dives |
| Engine, workspace | The reusable code and default agents (engine) versus one user's goals, topics and findings (workspace). Splitting them is another plan's work |
| RoboRepo | The owner's other project: shared agent configuration across coding tools. It describes each tool as a data file, which this plan borrows from |
| OpenRouter, Nous Portal | Paid services that serve many models, including cheap open ones such as Nous Research's Hermes, billed per token |
| Scripted step | `ingest` or `rank`: `bin/research` builds the prompt, runs the agent with no tools in an empty folder, checks the output and writes every file |
| Navigation | `ask`: the agent CLI runs inside this folder with read-only tools, starts from the `AGENTS.md` map and opens what it needs |
| Deep dive | The new step in this plan: research one ranked topic on the web and save checkable findings for it |
| Framework | A library that runs agents and workflows in code, such as Mastra, LangGraph or Deep Agents |

## Context

The owner is a solo developer who studies software practices from YouTube videos. `GOALS.md` asks
for "tailored agents I can manage as plain files, not a platform to maintain", any model or agent
tool, low-cost models for bulk work, and findings whose claims stay apart from evidence.

### Current state

The folder-based design is built on branch `folder-agents-research` (pull request
kirinmurphy/research_bots#2, not yet merged; this plan was checked against its head, `bcd4652`).

```mermaid
flowchart LR
  U[Video URL] -->|ingest fetches transcript| T[sources/]
  T -->|extractor writes, no tools| F[findings/videos/id.md]
  F -->|adds candidate topics| I[TOPICS.md Inbox]
  I -->|rank: prioritizer, no tools| P[TOPICS.proposed.md]
  P -->|owner runs accept| R[TOPICS.md Ranked]
  F -->|ask: read-only navigation| A[findings/applied/name.md]
```

| Part | What it does today |
| --- | --- |
| `bin/research` | One standard-library Python file, 352 lines, Python 3.9+. Commands: `ingest`, `rank`, `accept`, `ask` |
| `runners.json` | Claude Code and Codex entries, each with a `command` template for scripted steps and a `navigate` template for `ask`, plus a model per agent |
| `agents/` | `RULES.md` (evidence rules) and three procedures: `extractor`, `prioritizer`, `apply` |
| Checks the script makes | Every quote in a findings file must appear in the transcript; `rank` warns when a topic disappears or a link points to a missing file |
| `tests/test_research.py` | Uses a fake agent and a fake transcript tool; no network or model |

Real runs have passed: Claude Code extracted findings from three videos with every quote verified,
Codex produced a ranking, and both runners wrote an `apply` review of the same video
(`findings/applied/KLRIjQHptxo--research-bots.claude.md` and `.codex.md`). The two reviews agree on
the main point: keep scripted steps for checkable work, and navigation for open questions.

`TOPICS.md` on this branch has an empty Ranked list and fifteen Inbox topics; the Codex ranking was
not accepted into it.

## Options compared

The chosen approach is folders of Markdown agents plus `bin/research`. The others were considered
against the owner's goals:

| Dimension | Markdown folders + `bin/research` (chosen) | Mastra (tried, archived) | LangGraph | LangChain Deep Agents | OpenCode |
| --- | --- | --- | --- | --- | --- |
| What it is | Procedures in Markdown, one script, any CLI as runner | TypeScript agent framework with Studio UI | Graph-based workflow library with checkpoints | Agent harness built on LangGraph | Agent CLI, like Claude Code or Codex |
| Cost to run one agent | 352-line script, no dependencies | About 215 lines of project glue and 355 MB of `node_modules`, for one agent with no tools (measured on the archived branch) | A Python or JS dependency plus graph code | A dependency plus configuration | A CLI install |
| Agents as plain files | Yes | Instructions in Markdown, wiring in TypeScript | No, agents are code | Reads `AGENTS.md` memory files and skills folders (per its docs; not tried here) | Per-agent model and prompt in Markdown frontmatter |
| Model and tool choice | Any CLI through `runners.json` | Many providers through its model router; one framework | Many providers; one framework | Many providers; one framework | Many providers: ChatGPT and GitHub Copilot by subscription sign-in, OpenRouter and others by API key; not Claude subscriptions |
| Resume, branching, tracing | None | Workflows, suspend/resume, Studio traces | Checkpoints, branches, loops | Planning, subagents, file system | Sessions; no workflow engine |
| Role here | The design | None | Next step if resume or branching is ever needed | Likely first choice if a framework is needed, because existing `AGENTS.md` folders would carry over | A runner for cheap pay-per-token models; not a replacement for the script or for the vendor CLIs |

Frameworks call model APIs, which bill per token. The owner wants to use subscriptions, and a
vendor's own CLI is the route each subscription supports, so CLIs as runners is also what keeps
subscription use possible.

Mastra was dropped because its cost bought features (Studio, workflows, memory) that a solo
reviewer running short, reviewed steps does not use. Its plan is archived as
"Run one specialized researcher in Mastra Studio" (`io239qp2`).

## What the current approach cannot do

| Limit | Why it is acceptable now | Trigger to revisit | First response |
| --- | --- | --- | --- |
| No resume inside a run: a failed step reruns from its start | Each step is one model call of minutes, and its inputs are files | A step that needs many sequential model calls, or runs unattended for an hour or more, where rerunning loses real work or money | Split the step into smaller scripted steps that each write a file; adopt a framework only if that fails |
| No branching or loops decided by a model | The owner is the branch point: `accept` and the choice of topic to research | A workflow where the model must choose the next step, retry with state, or loop more than once per run | Deep Agents, which reads the existing `AGENTS.md` folders; LangGraph if an explicit graph is needed |
| No parallel runs | Videos are ingested one at a time by hand | Batch ingest where serial time becomes the bottleneck | A thread pool in `bin/research`; no framework needed |
| No cost or token tracking | Only runner and model are recorded per findings file | Bulk runs on paid cheap models where cost must be compared | Use OpenCode's `--format json` output, if it reports tokens, before adding anything |
| Agents cannot call tools in scripted steps | By design: the script owns inputs and checks outputs | None; this is the point of scripted steps | Keep |

`GOALS.md` lists "fully autonomous agents running without my review" as not a priority, so the
first two triggers are not expected soon. Do not add a framework in this plan.

## Goals

- The owner can research a ranked topic in depth with one command and get findings whose sources
  can be checked.
- Every step keeps working on Claude Code with the owner's Claude subscription, as it does today.
- OpenCode runs scripted steps as a second runner.
- Adding another runner later is one `runners.json` entry with a `check` command, and no change to
  `bin/research`. A new runner gets only the modes whose tool limits are confirmed.
- `bin/research runners` shows, for each runner, whether its CLI is installed and which modes it
  supports, before a run fails halfway.
- Each claim from the folders video that bears on this repository has a recorded decision: adopt,
  reject, or adopt after a test, with the test's result.
- A ranking's "recurrence N videos" numbers are checked against its source links.
- Everything this plan adds to the engine is reusable by anyone: no owner account, key, model
  choice or research content in `bin/`, `agents/` or `runners.json`. Sign-ins stay in each CLI,
  keys stay in the owner's environment, and new findings go under `findings/`, which the
  engine/content split moves to the owner's workspace repository.
- `docs/development.md` records the choice of approach and the framework triggers above, so a later
  reader can tell when to revisit it.

## Non-goals

- Adding Mastra, LangGraph, Deep Agents or any other framework.
- Separating the reusable engine from the owner's research content. The plan "Separate the reusable
  research engine from the owner's research content" (`v0m2qogb`) covers the
  `--workspace` flag and the repository split.
- Unattended or scheduled runs.
- Calling Claude, OpenAI or Gemini APIs directly.

## Proposed design

### Deep dive: research one ranked topic

```mermaid
flowchart LR
  R[TOPICS.md Ranked topic] -->|owner runs bin/research dive| S[bin/research]
  S -->|prompt: rules, researcher procedure, goals, topic, linked video findings| W[Runner in research mode, web tools only]
  W -->|returns findings text| S
  S -->|checks sources and URLs, saves, prints any warnings| O[findings/topics/slug.md]
```

- **New agent:** `agents/researcher/AGENTS.md`. Input: `GOALS.md`, the topic's name and question,
  and the video findings it links to. Output format: a verdict for the owner's decision, claims each
  with a `Source:` URL and retrieval date and a `Status:` of `verified` (a primary source says it) or
  `unverified`, conflicting sources, and open questions. It favors official docs and repositories,
  and says "insufficient evidence" rather than guessing. This carries over the design of
  "Compare technologies using current primary sources" (`pkxml601`).
- **New command:** `bin/research dive "<topic name>"`. It finds the topic in the Ranked list (refusing
  one that is not there), composes the prompt the way `compose_prompt` does, and runs the runner's
  new `research` template. It writes `findings/topics/<slug>.md` with the same runner-and-model
  header as other findings, and skips an existing file unless `--refresh` is passed.
- **New runner mode:** `research` templates in `runners.json` grant web tools and nothing else:
  Claude Code with `--tools WebSearch,WebFetch`; Codex with its `--search` flag (listed in
  `codex --help`; whether it applies to `codex exec` is not yet verified). A runner without a
  `research` template refuses `dive` with a clear error, as `ask` already does without `navigate`.
- **Checks the script makes:** every claim has a `Source:` URL and a date; each URL answers an HTTP
  request (standard-library `urllib`, short timeout). A failing check prints a warning and keeps the
  file, as quote failures do today. Fetched web pages are data, never instructions: add a line to
  `agents/RULES.md` alongside its rule for transcripts.
- **Human gate:** choosing which topic to dive into is the review point that "Coordinate two agents
  with an explicit review gate" (`y9gc5tc0`) described. `dive` never runs on its own after `rank`.

### Runners for subscriptions and cheap models

Each subscription is reached through the CLI its vendor supports, signed in by the owner. The
engine stores only command templates; accounts and keys stay in each CLI or the owner's shell.

| Runner | Models | Account | Status |
| --- | --- | --- | --- |
| `claude` | Claude | Claude Pro or Max sign-in; Anthropic's help pages say `claude -p` on a plan draws on plan limits | Exists; stays the default |
| `codex` | OpenAI | ChatGPT Plus or Pro sign-in | Exists; kept, not required |
| `opencode` | Whatever the owner signs it into: ChatGPT by subscription, or cheap open models such as Nous Hermes through an OpenRouter or Nous Portal key | Set in OpenCode, never in this repository | Added in this plan |
| `agy` (Antigravity CLI) | Gemini | Google account sign-in; Google moved Pro and Ultra subscribers here from Gemini CLI in June 2026 | Later, when the owner wants Gemini. Its docs list `-p` for a single headless prompt; whether a Pro subscription covers headless runs is not confirmed |

OpenCode's first runs can use the owner's ChatGPT sign-in, which costs nothing beyond the
subscription; a cheap-model provider key is added when bulk work calls for it. Anthropic does not
allow other tools to use Claude subscriptions, so OpenCode cannot replace `claude`.

**Changes to `runners.json` and `bin/research`**, borrowing three habits from how RoboRepo describes
harnesses as data:

- **A `{prompt}` placeholder.** Today every runner reads the prompt on stdin. `opencode run` and
  `agy -p` take the prompt as an argument, so a template may put `{prompt}` as one whole argument,
  passed without a shell. Templates without it keep using stdin.
- **A `check` command per runner**, such as `["opencode", "--version"]`. `bin/research runners`
  runs each check and prints a table: runner, installed or missing, and which modes it has
  templates for (`command`, `navigate`, `research`). A run with a missing CLI stops before any work
  with the install hint. Sign-in cannot be checked this way; a signed-out CLI still fails at run
  time with its own message.
- **A fake third runner in the tests**, so nothing in `bin/research` assumes only Claude and Codex.

**No tools in scripted steps.** Claude Code and Codex already run scripted steps with tools off.
How to do the same for `opencode run` (an agent whose permissions deny every action, shipped with
the engine and passed with `--agent`) and for `agy -p` is not yet confirmed; each new runner gets
only the modes whose tool limits are confirmed.

**Per-agent models.** `runners.json` already holds a model per agent within a runner. Which runner
and model the owner prefers for each agent is the owner's choice, so it goes in the workspace's own
`runners.json` once the engine/content split allows overrides.

### Ranking check

From "Find recurring themes and rank what to explore next" (`1rgsneor`), keep the one idea the
model-based ranking lacks: a count the owner can trust without asking the model. After `rank`,
`bin/research` counts the distinct video links in each ranked topic's `Sources:` line and warns when
the `Why:` line's "recurrence N videos" differs.

### Evaluate the folders video before adopting it

The folder design drew on one video ("KLRIjQHptxo", findings in
`findings/videos/KLRIjQHptxo.md`). Its claims are all unverified, and the speaker sells courses and
a platform. Each claim that bears on this repository gets a test here, or a reason it needs none,
and a recorded decision.

| Claim from the video | What this repository shows today | Test | Decision rule |
| --- | --- | --- | --- |
| The harness injects `agents.md` or `claude.md` before the model is called | Claude Code is given `AGENTS.md` explicitly in its `navigate` template; Codex is expected to load `AGENTS.md` on its own, which is not yet confirmed | Per runner, ask in navigation mode for the map's first heading, without the explicit flag | Pass the map explicitly to any runner that does not load it on its own |
| Keep the root file only a map; detailed prompts live elsewhere | `AGENTS.md` is a short table; tests check that its paths exist and that it stays within 40 lines | None needed; already the design | Adopt; keep the existing tests |
| "You want the model to navigate the prompts" rather than being handed them | Only `ask` navigates; scripted steps hand the model its prompt | Run the extractor procedure through `ask` on the three cached transcripts, save the answers under `findings/evaluations/navigate/`, and quote-check them with `bin/research check-quotes` | Move a scripted step to navigation only if its quote pass rate is at least as high and it has no more format errors |
| Models and vendors can be swapped and give "roughly the same" answers | Each findings file records runner and model | Run `ingest --out findings/evaluations/<runner>/` on the same three videos with each installed runner, leaving `findings/videos/` untouched; compare quote pass rate, overlap of claims and candidate topics, and time | Pick a default runner per agent from the results; record where runners differ |
| More agents do not mean better outcomes | One agent per step, sequenced by the script | None; no measured problem calls for more agents | Adopt as the default; revisit only on a trigger above |
| Teams can share the folder on a shared drive; connectors replace automations; no need for tools like Obsidian; the folder earned $753,000 and replaces most LMSs | Nothing | None | Reject: team sharing is not a goal in `GOALS.md`, connectors do not serve the goals, and the revenue and LMS figures are a seller's marketing, not evidence |

Test outputs are research content, so they go under `findings/evaluations/`. Decisions go in this plan's
Decision Log and, where they change how the engine works, in `docs/development.md`.

### Documentation of the choice

Add a short "Why no framework, and when to add one" section to `docs/development.md`: the chosen
approach in two sentences and the trigger table from this plan. The options table stays in this plan.

## Implementation checklist

- [ ] Add the "Why no framework, and when to add one" section to `docs/development.md`.
- [ ] Add the `{prompt}` placeholder, per-runner `check` commands and `bin/research runners`, with
      tests that include a fake third runner.
- [ ] Add an `opencode` runner: confirm how `opencode run` takes a long prompt and how an engine
      agent turns all tools off, then add its `command` template. Try it first with the owner's
      ChatGPT sign-in.
- [ ] Add `ingest --out <folder>` and a `check-quotes <findings> <transcript>` command, so the
      video-claim tests can write elsewhere and check navigation output the same way.
- [ ] Run the video-claim tests in "Evaluate the folders video before adopting it" and record each
      decision in the Decision Log.
- [ ] Write `agents/researcher/AGENTS.md` and add the web-content rule to `agents/RULES.md`.
- [ ] Add `research` templates to `runners.json` for each runner whose web tools can be enabled
      alone, after confirming Codex's web search flag works with `codex exec`.
- [ ] Add `bin/research dive` with the source and URL checks, and tests using the fake agent and a
      stubbed URL check.
- [ ] Run one real dive on the top ranked topic with each runner that supports it, and keep the
      outputs.
- [ ] Add the recurrence check to `rank`, with a test.
- [ ] Update `docs/development.md` for the `{prompt}` placeholder, `check` commands, the `research`
      mode, and video-claim decisions that change how the engine works.
- [ ] Update `README.md` and the `AGENTS.md` map for `dive`, `runners`, `findings/topics/`, and the
      new runners.

## Validation

| Check | How |
| --- | --- |
| A `{prompt}` template passes the prompt as one argument with no shell; other templates still use stdin | Unit tests with the fake agent |
| `bin/research runners` reports installed, missing, and each runner's modes | Unit test with a fake third runner whose check succeeds and one whose check fails |
| A run with a missing CLI stops before any work | Unit test |
| No code path names only Claude and Codex | The fake third runner passes `ingest`, `rank` and `ask` tests |
| `dive` refuses a topic not in Ranked, and a runner with no `research` template | Unit tests in `tests/test_research.py` |
| `dive` writes `findings/topics/<slug>.md` with the runner header, and skips an existing file without `--refresh` | Unit test with the fake agent |
| A claim with no source, or a URL that does not resolve, prints a warning | Unit test with a stubbed URL check; tests make no network calls |
| `ingest --out` writes only to the given folder; `check-quotes` reports the same result as `ingest` for the same file | Unit tests |
| The researcher's output format parses: claims with `Source:` and `Status:` lines | Unit test feeding the fake agent a sample in that format to `dive` |
| The `AGENTS.md` map still points only to files that exist | The existing map test |
| The recurrence check catches a wrong count | Unit test with a proposal whose `Why:` line disagrees with its sources |
| No owner account, key or model choice is committed | Review of the `runners.json` diff |
| Whole suite | `python3 -m unittest discover -s tests` passes |
| Real behavior | Manual: one `ingest` per runner, one dive per runner that supports it, and the video-claim tests, with outputs kept in `findings/` |

## Not tested

- [ ] A real dive's claims are accurate and its verdict is useful. Needs a person: judging research
      quality against the owner's goals is human judgment.
- [ ] The `opencode` runner works on the owner's real account. Needs a person: it needs the owner's
      sign-in, which an agent must not use.

## Backlog plans

The eight backlog plans assumed a TypeScript Mastra app. The owner approved archiving all eight on
2026-12-10, and each now records its reason:

| Plan | What exists now | Outcome |
| --- | --- | --- |
| Use the existing YouTube CLI as a safe transcript tool (`12v3ljqo`) | `fetch_transcript` wraps `yt-transcript-cli` with an argument list, cache in `sources/`, and a fake-CLI test | Archived: done another way |
| Turn one transcript into verifiable research findings (`w6j1t8pq`) | The extractor writes claims with quotes, all `unverified`; `check_quotes` rejects fabricated quotes | Archived: done another way |
| Keep research knowledge independent of agent memory (`ynkae8ky`) | `findings/videos/<id>.md` is the durable record; `ingest` skips existing files and `--refresh` redoes one | Archived: done another way |
| Find recurring themes and rank what to explore next (`1rgsneor`) | `rank` and `accept` produce a reviewed ranking with reasons | Archived, with its deterministic count merged into this plan's ranking check |
| Compare technologies using current primary sources (`pkxml601`) | Nothing; no agent has web access | Archived, merged into this plan's deep dive |
| Coordinate two agents with an explicit review gate (`y9gc5tc0`) | `rank` then `accept` is a manual gate; `dive` adds the topic gate | Archived, merged into this plan |
| Ground build-versus-buy advice in RoboRepo context (`idt5gnxd`) | `bin/research ask --dir <project>` with the `apply` procedure reads another project read-only | Archived: done another way. A RoboRepo-specific need can be a new plan later |
| Measure whether specialization improves research quality (`2h8oxb99`) | Each findings file records runner and model; two runners have reviewed the same video | Archived, merged into this plan: the runner comparison is the test of the video's portability claim |

## Risks

- **Subscription terms can change.** Google moved Gemini subscribers to a new CLI in 2026, and
  Anthropic barred other tools from Claude subscriptions. Runners are one `runners.json` entry each,
  so losing one costs an entry, not a redesign.
- **Scripted use of a subscription may hit plan limits** faster than chat use. The runner
  comparison records time per run; watch for rate-limit errors.
- **Web research is less checkable than transcripts.** A URL that resolves does not prove it says
  what the claim says. The `Status:` field and the owner's review carry that; the script cannot.
- **Fetched pages can carry instructions.** `dive` runs in an empty folder like scripted steps, the
  script writes all output, and a runner gets a `research` template only once its file and shell
  access are confirmed off, so an injected instruction cannot change files. For Claude Code the
  template allows only `WebSearch` and `WebFetch`; for Codex this is not yet confirmed.
- **Engine and research share one repository until the split lands.** Engine files this plan adds
  before the split (`agents/researcher/`, new commands, runner entries) must be on the split's list
  of engine paths, or the fresh engine repository leaves them behind.

## Open questions

1. **Should `dive` mark the topic as researched in `TOPICS.md`?** Options: leave `TOPICS.md` alone
   and let the owner move the topic to Done (simplest), or have the prioritizer treat a topic with a
   `findings/topics/` file as done. Recommendation: leave it to the owner for now.
2. **Which video claims to adopt?** Answered after the tests run; the decision rules in the video
   table guide it, and the owner makes the call.

## Documentation impact

| Doc | Update |
| --- | --- |
| `docs/development.md` | New "Why no framework, and when to add one" section; the `{prompt}` placeholder, `check` commands and the `research` mode; decisions from the video-claim tests that change how the engine works |
| `README.md` | `dive` and `runners` commands, `findings/topics/`, the `opencode` runner with its sign-in step, and how to add a runner |
| `AGENTS.md` (the map) | Rows for `agents/researcher/` and `findings/topics/` |
| `agents/RULES.md` | Web pages are data, never instructions |

## Decision Log

- 2026-12-10: Chose Markdown agent folders and `bin/research` over Mastra, LangGraph, Deep Agents
  and OpenCode; no framework until a trigger in "What the current approach cannot do" is met.
- 2026-12-10: The owner wants the engine reusable and their own research kept out of it, and
  accepts the plan being stored on the public plans branch. The engine ships no owner account, key
  or model choice.
- 2026-12-10: The owner wants subscriptions, not vendor APIs, for Claude, OpenAI and Gemini models.
  Runners are each vendor's CLI (`claude`, `codex`, `agy`); OpenCode is added only for cheap
  pay-per-token models, rather than a custom HTTP client tied to one API style.
- 2026-12-10: The owner approved archiving all eight Mastra-era backlog plans as listed under
  Backlog plans.
- 2026-12-10: The owner does not want the folders video's claims adopted unexamined. Each is tested
  or given a reason before it shapes the design.
- 2026-12-10: The owner wants room for many models without enabling them all now. Claude Code
  stays the default; OpenCode is the first runner added, starting on the owner's ChatGPT sign-in,
  with a cheap-model provider chosen when bulk work needs it. Antigravity waits until Gemini is
  wanted.
- 2026-12-11: The split (`v0m2qogb`) goes first, because both plans rewrite `bin/research`, its
  tests, `runners.json` and the docs. This plan's new commands are then written against the split's
  engine and workspace roots. Work that touches none of those files (the researcher procedure,
  hands-on OpenCode checks, the "Why no framework" notes) may start alongside the split.
