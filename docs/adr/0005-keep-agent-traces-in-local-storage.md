# 0005. Keep agent traces in local storage

- Status: Superseded by [0006](0006-run-agents-as-markdown-folders-through-existing-agent-clis.md)
- Date: 2026-10-31

## Context

Studio shows agent runs only if traces are stored somewhere. Mastra's quickstart offers several pieces: LibSQL storage, DuckDB for metrics, and a platform exporter that sends trace data to Mastra's hosted service.

## Options considered

- **LibSQL storage with the storage exporter**: local file, enough for Studio's Traces page
- **Add DuckDB**: adds metrics only, not needed to see a trace
- **Platform exporter**: sends prompts and responses off the machine

## Decision

Store traces in LibSQL at `<project root>/mastra.db`, recorded through `Observability` with `MastraStorageExporter` and `SensitiveDataFilter`. Leave out DuckDB and the platform exporter.

## Consequences

- Prompts, responses, and traces stay on the local machine.
- `mastra.db` is local state and stays out of git.
- Metrics dashboards are not available; adding them is a new decision.

## Links

- Plan "Run one specialized researcher in Mastra Studio", decision log entry of 2026-10-31
