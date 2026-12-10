# 0002. Isolate the agent framework behind a project-owned layer

- Status: Superseded by [0006](0006-run-agents-as-markdown-folders-through-existing-agent-clis.md)
- Date: 2026-10-31

## Context

The project needs an agent runtime to start, and Mastra offers one with Studio, tracing, and a model router. Agent frameworks change quickly, though, and this is an experiment: switching frameworks later should not mean rewriting domain code. Domain code also needs to be testable without calling a model.

## Options considered

- **Use Mastra directly everywhere**: least code, but every module depends on Mastra's API
- **Framework-free agent definitions only**: definitions are portable, but domain code still calls Mastra to run an agent and cannot easily be tested with a fake
- **Definitions plus a thin `AgentRunner` interface**: domain code depends only on a one-method interface the project owns
- **A full adapter over Studio, workflows, memory, and tracing**: maximum portability, but it becomes a second framework to maintain

## Decision

Use Mastra as the initial runtime behind a thin, project-owned layer:

- `src/agents/` holds agent definitions and the `AgentRunner` interface, whose one method is `generate(agentId, prompt)`. It never imports Mastra.
- `src/mastra/` is the only place that imports Mastra. It builds and registers agents and implements `AgentRunner` by delegating directly to Mastra.
- Domain code receives an `AgentRunner` as a parameter.
- Studio, tracing, workflows, memory, and model routing are used directly in `src/mastra/` and are not wrapped.

## Consequences

- Changing frameworks means rewriting `src/mastra/` and any workflows; `src/agents/` and domain code stay as they are.
- Domain tests pass a fake runner and never call a model.
- The interface grows only when a concrete need appears (for example a structured-output option). Anything Mastra already does stays on the Mastra side, so the layer does not turn into a second framework.
- `grep -rn "@mastra" src/agents` must keep printing nothing.

## Links

- Plan "Run one specialized researcher in Mastra Studio", decision log entry of 2026-10-31
- `docs/internal/architecture.md` (added with the researcher)
