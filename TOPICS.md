# Topics

The research queue. `bin/research ingest` adds candidate topics to the Inbox. `bin/research rank` proposes a new ranking for you to review and accept.

## Ranked

## Inbox

- Agent orchestration frameworks — which framework should an engineering organization standardize on for production agents, and what should the decision depend on? ([JIPbdVSA-3g](findings/videos/JIPbdVSA-3g.md))
- Agent state management — how should agent workflows persist, checkpoint, and resume state so failures can be recovered without rerunning earlier steps? ([JIPbdVSA-3g](findings/videos/JIPbdVSA-3g.md))
- Agent observability — which tools give enough tracing, cost tracking, and state visibility to debug runaway or failing agents in production? ([JIPbdVSA-3g](findings/videos/JIPbdVSA-3g.md))
- Multi-agent topologies — when do monolithic, handoff, and swarm designs each fit, and where do they break? ([JIPbdVSA-3g](findings/videos/JIPbdVSA-3g.md))
- Structured LLM outputs — how reliably do schema-enforced outputs prevent malformed data from breaking downstream agent steps? ([JIPbdVSA-3g](findings/videos/JIPbdVSA-3g.md))
- Durable agent execution — which orchestration approach (replay logs, checkpointing, workflow engines) best lets long-running agents resume after crashes? ([H9fsxdK-NeQ](findings/videos/H9fsxdK-NeQ.md))
- Agent failure recovery — how should agents receive infrastructure errors as context and self-heal, and where should humans step in? ([H9fsxdK-NeQ](findings/videos/H9fsxdK-NeQ.md))
- Agent sandboxing — what sandbox model (code mode, stateless code execution) safely lets agents write and run their own code? ([H9fsxdK-NeQ](findings/videos/H9fsxdK-NeQ.md))
- Agent result caching — when should LLM and tool-call results be cached across runs, and how does it interact with non-determinism? ([H9fsxdK-NeQ](findings/videos/H9fsxdK-NeQ.md))
- Multi-agent architecture — how many agent tiers are justified, and when does coordinator-layer deduplication pay off? ([H9fsxdK-NeQ](findings/videos/H9fsxdK-NeQ.md))
- Context file architecture — what structure and size for `agents.md`/`claude.md` map files and linked context files gives reliable results across models? ([KLRIjQHptxo](findings/videos/KLRIjQHptxo.md))
- Agent vs. folder-based workflows — when do custom agents or multi-agent systems outperform a single model navigating a structured folder? ([KLRIjQHptxo](findings/videos/KLRIjQHptxo.md))
- Model portability — how much do output quality and behavior vary when the same folder is used with different models and harnesses? ([KLRIjQHptxo](findings/videos/KLRIjQHptxo.md))
- Shared AI workspaces — how can teams safely share a file-based context layer with permissions, versioning, and conflict handling (Google Drive, Git, dedicated platforms)? ([KLRIjQHptxo](findings/videos/KLRIjQHptxo.md))
- MCP connectors — which built-in connectors can replace custom automations, and what are the security and control tradeoffs? ([KLRIjQHptxo](findings/videos/KLRIjQHptxo.md))

## Done
