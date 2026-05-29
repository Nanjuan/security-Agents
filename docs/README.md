# Documentation (`docs/`)

Architecture and operational guides for the MCP Agentic Recon Orchestrator.

## Index

| Document | Description |
|----------|-------------|
| [architecture.md](architecture.md) | MCP host/client model, module map, data flow |
| [workflow.md](workflow.md) | Workflow phases, gate ordering, approval flow |
| [tool-registry.md](tool-registry.md) | Tool metadata, safe profiles, risk levels |
| [security-controls.md](security-controls.md) | Scope, policy, Docker-only execution, secrets |
| [cursor-setup.md](cursor-setup.md) | Cursor IDE MCP connection (stdio + HTTP) |

## Related READMEs

- Root overview: [`../README.md`](../README.md)
- MCP services: [`../mcps/README.md`](../mcps/README.md)
- Cursor config: [`../.cursor/README.md`](../.cursor/README.md)

## Quick start

1. Install: `pip install -e ".[dev]"` (see root README)
2. Cursor: [`cursor-setup.md`](cursor-setup.md)
3. Run workflow: [`workflow.md`](workflow.md)
