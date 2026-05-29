# Application layer (`app/`)

Unified MCP transport entrypoints, workflow orchestrator, and agent role handlers. MCP tool implementations live in [`mcps/`](../mcps/) — this folder wires them together.

## Run

### Stdio MCP (all services — recommended for Cursor)

```bash
export MCP_OUTPUT_ROOT="$(pwd)"
export MCP_CONFIG_ROOT="/path/to/security-Agents/config"
python -m app.mcp_stdio_server
```

### HTTP MCP (streamable-http on port 8080)

```bash
export MCP_OUTPUT_ROOT="$(pwd)"
export MCP_HTTP_TOKEN=your-token
python -m app.mcp_http_server
# Endpoint: http://localhost:8080/mcp
```

### Workflow engine (direct Python)

```bash
export MCP_OUTPUT_ROOT="$(pwd)"
python -c "
from mcps.shared.json_store import read_json
from mcps.shared.paths import CONFIG_ROOT
from app.orchestrator import run_workflow
print(run_workflow(read_json(CONFIG_ROOT / 'project.config.json'), auto_approve=True))
"
```

## Layout

| Path | Purpose |
|------|---------|
| `mcp_stdio_server.py` | Stdio transport; registers all `mcps/` services |
| `mcp_http_server.py` | HTTP transport |
| `orchestrator.py` | `run_workflow()` — scope → policy → scan → report |
| `agents/` | Role handlers: planning, recon, nmap, web scan, analysis |
| `mcp_servers/` | Backward-compatible shims importing `mcps.*.server` |
| `schemas/` | Shared JSON schemas (project, scope, policy, …) |
| `settings.py` | Re-exports `mcps.shared.paths` |
| `utils/` | Re-exports `mcps.shared` utilities |

## Cursor

See [`.cursor/mcp.json`](../.cursor/mcp.json) — uses `python -m app.mcp_stdio_server`.
