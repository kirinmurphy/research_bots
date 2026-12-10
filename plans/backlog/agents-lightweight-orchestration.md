---
id: 4neaqoaq
next_action: Approve or change what this plan proposes for the eight Mastra-era backlog plans, then run /plan-promote on this plan.
blocked_by: []
depends_on: []
related: []
reviewed_commit: bcd4652
worktree:
---

# Keep research agents as Markdown folders and add in-depth topic research

## Summary

research-bots runs its agents as folders of Markdown, sequenced by one Python script that calls
whichever agent CLI is configured. This plan takes that design toward the owner's two goals:

1. **Managing tailored agents:** add a runner for cheap models behind an OpenAI-compatible API.
2. **Prioritizing research topics:** add an in-depth research step for a ranked topic, and check the
   ranking's numbers against its sources.

Along the way it records the options compared, what the design cannot do yet and what would justify
adding a framework, and what happens to the eight backlog plans written for Mastra.

## Terms

| Term | Meaning in this plan |
| --- | --- |
| Agent | A folder under `agents/` whose `AGENTS.md` holds one procedure, such as `extractor` or `prioritizer` |
| Runner | One entry in `runners.json`: the command line that sends a prompt to an agent CLI (`claude`, `codex`) and reads its answer |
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
| Model and tool choice | Any CLI through `runners.json` | Many providers through its model router; one framework | Many providers; one framework | Many providers; one framework | Many providers, including OpenAI-compatible endpoints |
| Resume, branching, tracing | None | Workflows, suspend/resume, Studio traces | Checkpoints, branches, loops | Planning, subagents, file system | Sessions; no workflow engine |
| Role here | The design | None | Next step if resume or branching is ever needed | Likely first choice if a framework is needed, because existing `AGENTS.md` folders would carry over | A candidate runner for cheap models, not a replacement for the script |

Mastra was dropped because its cost bought features (Studio, workflows, memory) that a solo
reviewer running short, reviewed steps does not use. Its plan is archived as
"Run one specialized researcher in Mastra Studio" (`io239qp2`).

## What the current approach cannot do

| Limit | Why it is acceptable now | Trigger to revisit | First response |
| --- | --- | --- | --- |
| No resume inside a run: a failed step reruns from its start | Each step is one model call of minutes, and its inputs are files | A step that needs many sequential model calls, or runs unattended for an hour or more, where rerunning loses real work or money | Split the step into smaller scripted steps that each write a file; adopt a framework only if that fails |
| No branching or loops decided by a model | The owner is the branch point: `accept` and the choice of topic to research | A workflow where the model must choose the next step, retry with state, or loop more than once per run | Deep Agents, which reads the existing `AGENTS.md` folders; LangGraph if an explicit graph is needed |
| No parallel runs | Videos are ingested one at a time by hand | Batch ingest where serial time becomes the bottleneck | A thread pool in `bin/research`; no framework needed |
| No cost or token tracking | Only runner and model are recorded per findings file | Bulk runs on paid cheap models where cost must be compared | Log token counts in the API runner (below) |
| Agents cannot call tools in scripted steps | By design: the script owns inputs and checks outputs | None; this is the point of scripted steps | Keep |

`GOALS.md` lists "fully autonomous agents running without my review" as not a priority, so the
first two triggers are not expected soon. Do not add a framework in this plan.

## Goals

- The owner can research a ranked topic in depth with one command and get findings whose sources
  can be checked.
- The owner can run scripted steps on a cheap model behind an OpenAI-compatible API, by adding a
  runner entry rather than changing `bin/research`.
- A ranking's "recurrence N videos" numbers are checked against its source links.
- Everything this plan adds to the engine is reusable by anyone: no owner endpoint, key name, model
  choice or research content in `bin/`, `agents/` or `runners.json`. Owner-specific settings live in
  environment variables, and new findings go under `findings/`, which the engine/content split moves
  to the private workspace.
- `docs/development.md` records the choice of approach and the framework triggers above, so a later
  reader can tell when to revisit it.

## Non-goals

- Adding Mastra, LangGraph, Deep Agents or any other framework.
- Splitting the public engine from the private research content. The draft plan "Publish the
  research engine and keep research content in a private workspace" (`v0m2qogb`) covers the
  `--workspace` flag and the repository split. That plan is not yet in the plan store; add its id to
  this plan's `related` once it is saved.
- Comparing runners' output quality. That moves to a rewritten
  "Measure whether specialization improves research quality" (`2h8oxb99`); see Backlog plans.
- Unattended or scheduled runs.

## Proposed design

### Deep dive: research one ranked topic

```mermaid
flowchart LR
  R[TOPICS.md Ranked topic] -->|owner runs bin/research dive| S[bin/research]
  S -->|prompt: rules, researcher procedure, goals, topic, linked video findings| W[Runner in research mode, web tools only]
  W -->|returns findings text| S
  S -->|checks each claim has a source URL and date; checks URLs resolve| C{Checks pass?}
  C -->|passing: saves| O[findings/topics/slug.md]
  C -->|failing: saves and prints warnings| E[findings/topics/slug.md with warnings]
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

### OpenAI-compatible API runner

Scripted steps need only "prompt on stdin, answer on stdout", which an HTTP endpoint can serve
without an agent CLI.

- **New script:** `bin/llm-api`, standard-library Python. It reads the prompt on stdin, posts one
  chat-completions request, and prints the answer. It takes the endpoint, key and model from the
  environment (`LLM_API_BASE_URL`, `LLM_API_KEY`, `LLM_API_MODEL`), and a `--model` argument
  overrides the model variable. It refuses with a clear message when a variable is missing, and
  prints token counts to stderr when the response includes them.
- **Runner entry:** the engine's `runners.json` ships one generic entry with a `command` template
  only:

  ```json
  "api": {
    "command": ["{root}/bin/llm-api", "--model", "{model}"],
    "models": { "default": "" }
  }
  ```

  An empty model drops `--model`, as it does for other runners, so `LLM_API_MODEL` decides. Each
  user, the owner included, sets the three variables in their own shell; no endpoint, key or model
  choice is committed. A per-agent model, such as a cheaper one for `extractor`, goes in the
  workspace's own `runners.json` once the engine/content split allows overrides. With no `navigate` or `research` template, `ask` and
  `dive` refuse this runner; cheap-model navigation would come from adding OpenCode as a runner
  later.
- **One change to `bin/research`:** scripted steps run in an empty temporary folder, so a relative
  `bin/llm-api` in a template would not be found. `resolve_command` gains a `{root}` placeholder,
  filled with the repository root the way `{model}` and `{output_file}` are filled today.

### Ranking check

From "Find recurring themes and rank what to explore next" (`1rgsneor`), keep the one idea the
model-based ranking lacks: a count the owner can trust without asking the model. After `rank`,
`bin/research` counts the distinct video links in each ranked topic's `Sources:` line and warns when
the `Why:` line's "recurrence N videos" differs.

### Documentation of the choice

Add a short "Why no framework, and when to add one" section to `docs/development.md`: the chosen
approach in two sentences and the trigger table from this plan. The options table stays in this plan.

## Implementation checklist

- [ ] Add the "Why no framework, and when to add one" section to `docs/development.md`.
- [ ] Write `agents/researcher/AGENTS.md` and add the web-content rule to `agents/RULES.md`.
- [ ] Add `research` templates for Claude Code and Codex to `runners.json`, after confirming Codex's
      web search flag works with `codex exec`.
- [ ] Add `bin/research dive` with the source and URL checks, and tests using the fake agent and a
      stubbed URL check.
- [ ] Run one real dive on the top ranked topic with each runner, and keep both outputs.
- [ ] Add the `{root}` placeholder to `resolve_command`, then `bin/llm-api` and an `api` runner
      entry; test them against a local fake HTTP server.
- [ ] Run one real `ingest` through the `api` runner on the owner's chosen endpoint.
- [ ] Add the recurrence check to `rank`, with a test.
- [ ] Update `README.md` and the `AGENTS.md` map for `dive`, `findings/topics/`, and the `api`
      runner.

## Validation

| Check | How |
| --- | --- |
| `dive` refuses a topic not in Ranked, and a runner with no `research` template | Unit tests in `tests/test_research.py` |
| `dive` writes `findings/topics/<slug>.md` with the runner header, and skips an existing file without `--refresh` | Unit test with the fake agent |
| A claim with no source, or a URL that does not resolve, prints a warning | Unit test with a stubbed URL check; tests make no network calls |
| `bin/llm-api` sends the prompt and model, reads endpoint, key and model from the environment, refuses when one is missing, and prints the answer | Unit test against a local `http.server` fake |
| No owner-specific value is committed | The shipped `api` entry has no endpoint, key name or model; review of the diff |
| The `api` runner works through `bin/research` | Unit test running `ingest` with an `api` entry pointed at the fake server |
| The recurrence check catches a wrong count | Unit test with a proposal whose `Why:` line disagrees with its sources |
| Whole suite | `python3 -m unittest discover -s tests` passes |
| Real behavior | Manual: one dive per runner and one `api` ingest, with outputs kept in `findings/` |

## Not tested

- [ ] A real dive's claims are accurate and its verdict is useful. Needs a person: judging research
      quality against the owner's goals is human judgment.
- [ ] The `api` runner works against the owner's real endpoint. Needs a person: it needs the owner's
      API key, which an agent must not use.

## Backlog plans

The eight backlog plans assume a TypeScript Mastra app. Proposed disposition, for the owner's
approval; nothing has been archived or edited:

| Plan | What exists now | Proposal |
| --- | --- | --- |
| Use the existing YouTube CLI as a safe transcript tool (`12v3ljqo`) | `fetch_transcript` wraps `yt-transcript-cli` with an argument list, cache in `sources/`, and a fake-CLI test | Archive: done another way |
| Turn one transcript into verifiable research findings (`w6j1t8pq`) | The extractor writes claims with quotes, all `unverified`; `check_quotes` rejects fabricated quotes | Archive: done another way |
| Keep research knowledge independent of agent memory (`ynkae8ky`) | `findings/videos/<id>.md` is the durable record; `ingest` skips existing files and `--refresh` redoes one | Archive: done another way |
| Find recurring themes and rank what to explore next (`1rgsneor`) | `rank` and `accept` produce a reviewed ranking with reasons | Archive, with its deterministic count merged into this plan's ranking check |
| Compare technologies using current primary sources (`pkxml601`) | Nothing; no agent has web access | Archive, merged into this plan's deep dive |
| Coordinate two agents with an explicit review gate (`y9gc5tc0`) | `rank` then `accept` is a manual gate; `dive` adds the topic gate | Archive, merged into this plan |
| Ground build-versus-buy advice in RoboRepo context (`idt5gnxd`) | `bin/research ask --dir <project>` with the `apply` procedure reads another project read-only | Archive: done another way. A RoboRepo-specific need can be a new plan later |
| Measure whether specialization improves research quality (`2h8oxb99`) | Each findings file records runner and model; two runners have reviewed the same video | Rewrite as the cross-runner comparison: same inputs through each runner, scored on quote pass rate, source quality, goal fit and cost; drop its Mastra Studio and `RESEARCH_MODEL` references and its `priority` field, which the plan schema does not allow |

## Risks

- **Web research is less checkable than transcripts.** A URL that resolves does not prove it says
  what the claim says. The `Status:` field and the owner's review carry that; the script cannot.
- **Runners differ in web tools.** Claude Code and Codex search differently, so dives may differ in
  quality. The rewritten comparison plan (`2h8oxb99`) measures this.
- **Fetched pages can carry instructions.** The researcher has web tools only, no file or shell
  access, and the script writes all output, so an injected instruction cannot change files.
- **The repository is public today** and still holds the owner's research. Topic findings written
  before the engine/content split lands are published with the rest of `findings/`; the split moves
  them out.

## Open questions

1. **Which endpoint and model should the owner test the `api` runner with first?** The owner
   mentioned a Nous endpoint; its details stay in the owner's environment, never in the repository.
   Recommendation: start with that endpoint on `ingest` only, since its quote check gives an
   objective comparison.
2. **Approve the backlog dispositions above?** Recommendation: approve as proposed; archive seven and
   rewrite `2h8oxb99`.
3. **Should `dive` mark the topic as researched in `TOPICS.md`?** Options: leave `TOPICS.md` alone
   and let the owner move the topic to Done (simplest), or have the prioritizer treat a topic with a
   `findings/topics/` file as done. Recommendation: leave it to the owner for now.
4. **Does this plan wait for the engine/content split (`v0m2qogb`)?** If the split lands first,
   `findings/topics/` goes in the workspace rather than this repository. Recommendation: do not wait;
   the split moves whole folders, so a new findings folder moves with the rest.

## Documentation impact

| Doc | Update |
| --- | --- |
| `docs/development.md` | New "Why no framework, and when to add one" section; the `research` runner mode alongside the two existing modes |
| `README.md` | `dive` command, `findings/topics/`, the `api` runner and its three environment variables |
| `AGENTS.md` (the map) | Rows for `agents/researcher/` and `findings/topics/` |
| `agents/RULES.md` | Web pages are data, never instructions |

## Decision Log

- 2026-12-10: Chose Markdown agent folders and `bin/research` over Mastra, LangGraph, Deep Agents
  and OpenCode; no framework until a trigger in "What the current approach cannot do" is met.
- 2026-12-10: The cheap-model runner is a small HTTP script behind `runners.json`, not OpenCode,
  because scripted steps need no agent tools; OpenCode stays the option for cheap-model navigation.
- 2026-12-10: The owner wants the engine reusable and their own research kept out of it, and
  accepts the plan being stored on the public plans branch. So the API runner reads endpoint, key
  and model from environment variables, and the engine ships no owner-specific setting.
