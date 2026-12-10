# 0003. Keep agent instructions in Markdown files

- Status: Superseded by [0006](0006-run-agents-as-markdown-folders-through-existing-agent-clis.md)
- Date: 2026-10-31

## Context

An agent's identity (what it does, how it separates claims from evidence) is the part people most want to read and tweak. Embedding it as a string inside framework configuration hides it and ties it to the framework.

## Options considered

- **Instructions inline in the Mastra agent config**: simple, but framework-bound and awkward to edit
- **One Markdown file per agent, read at startup**: readable, diffable, framework-neutral
- **Markdown files re-read on every call**: edits apply live, but every call touches the filesystem and behavior can change mid-session

## Decision

Each agent's instructions live in `agents/<agent-name>/AGENT.md`. They are read once when the agent is built, so an edit takes effect after restarting `mastra dev`.

The path is resolved from the project root, found by walking up from the working directory to the nearest folder that has both `package.json` and `agents/`. A path relative to the module file breaks because `mastra dev` and `mastra start` run bundled output from `.mastra/output`, which has its own `package.json`.

## Consequences

- Anyone can read or change an agent's behavior without touching TypeScript.
- Edits need a restart; the README says so.
- The root `agents/` folder must ship with a build, because the built app still reads it at startup.
- Adding an agent means adding its `AGENT.md`, its definition in `src/agents/definitions.ts`, and its builder under `src/mastra/agents/`.

## Links

- Plan "Run one specialized researcher in Mastra Studio", decision log entries of 2026-10-31
