# 0004. Share one provider connection and name models by use case

- Status: Superseded by [0006](0006-run-agents-as-markdown-folders-through-existing-agent-clis.md)
- Date: 2026-11-02

## Context

The first design gave each agent its own model, API key, and endpoint variables (`KNOWLEDGE_RESEARCHER_MODEL`, `KNOWLEDGE_RESEARCHER_API_KEY`, `KNOWLEDGE_RESEARCHER_MODEL_URL`). With four planned agents, that meant a dozen variables, most holding the same key. The planned models all come through one OpenAI-compatible provider, such as Nous Portal, which Mastra's router does not list by name.

## Options considered

- **Per-agent model, key, and endpoint variables**: most flexible, but the variable count grows with every agent
- **Each provider's standard key variable** (such as `ANTHROPIC_API_KEY`): switching provider changes variable names, not just values
- **One shared connection plus a model variable per use case**: adding an agent adds no new variable names

## Decision

- One provider connection serves every agent: `MODEL_API_KEY`, plus an optional `MODEL_BASE_URL` for OpenAI-compatible providers the router does not list.
- Models are chosen per use case, as Mastra model-router strings (`provider/model-name`): `RESEARCH_MODEL`, `REVIEW_MODEL`, `STRATEGY_MODEL`, `CATEGORIZATION_MODEL`. No default model is hard-coded.
- Startup fails, naming the variable, when a model is unset, when an endpoint is set without a key, or when the model names a provider Mastra's router does not list. Only the provider is checked, not the model name, because the router's model lists trail new releases.
- Model ids routed through Mastra's own `mastra` gateway or a custom gateway are rejected; registry gateways such as `openrouter` pass.

## Consequences

- Switching provider changes values in `.env`, never variable names.
- Every agent must use the same provider. Mixing providers would need per-agent connection variables again, which would be a new ADR superseding this one.
- A keyless local server needs a placeholder key.
- The provider check reads Mastra's registry, so it lives in `src/mastra/model-config.ts`, keeping `src/agents/` framework-free (see [0002](0002-isolate-the-agent-framework-behind-a-project-owned-layer.md)).

## Links

- Plan "Run one specialized researcher in Mastra Studio", decision log entries of 2026-10-31 to 2026-11-02
- `docs/support/configuration.md` (added with the researcher)
