# 0001. Record architecture decisions

- Status: Accepted
- Date: 2026-12-10

## Context

Significant decisions so far live in the decision logs of individual plans. Those logs mix durable architecture choices with short-lived working notes, and a reader has to know which plan made a choice to find its reason. Once a plan closes, its log is no longer where anyone looks.

## Options considered

- **Plan decision logs only**: already in use, but scattered and tied to one plan's lifetime
- **One long architecture document**: easy to read once, but edits overwrite the history of why things changed
- **Architecture Decision Records**: one short, numbered file per decision, never rewritten, superseded by later records

## Decision

Keep Architecture Decision Records in `docs/adr/`, using [the template](template.md) and the rules in [the ADR README](README.md). Plan decision logs stay as working records; entries that meet the ADR test are also written up as ADRs.

## Consequences

- Each durable decision has one stable link that outlives the plan that made it.
- Writing an ADR adds a small step to changes that make such a decision. The rule in `AGENTS.md` makes that step part of the normal workflow.
- ADRs 0002 to 0005 were written after the fact from the decision log of the plan "Run one specialized researcher in Mastra Studio", with their original dates. That design never reached main; 0006 replaced it, and those ADRs remain as the record of why.

## Links

- Michael Nygard, "Documenting Architecture Decisions" (2011): <https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions>
