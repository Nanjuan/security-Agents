# Cursor MCP configuration (`.cursor/`)

Connect Cursor to the Agentic Recon MCP servers.

## Setup

1. Install the project: `pip install -e ".[dev]"`
2. Ensure [`mcp.json`](mcp.json) is present (project-level or merge into user config)
3. Restart Cursor

## Configured servers

| Key | Transport | Command / URL |
|-----|-----------|---------------|
| `agentic-recon-stdio` | stdio | `python -m app.mcp_stdio_server` (all services) |
| `agentic-recon-scope-validator` | stdio | `python -m mcps.scope_validator` |
| `agentic-recon-nmap` | stdio | `python -m mcps.nmap` |
| `agentic-recon-orchestrator` | stdio | `python -m mcps.orchestrator` |
| `agentic-recon-http` | HTTP | `http://localhost:8080/mcp` |

## Environment

All entries set:

- `MCP_OUTPUT_ROOT`: `${workspaceFolder}` — writes data to your open project
- `MCP_CONFIG_ROOT`: `${workspaceFolder}/config` — use repo `config/` or copy to workspace

For repo development, set `MCP_CONFIG_ROOT` to the absolute path of `security-Agents/config`.

## Add another service

```json
"agentic-recon-recon": {
  "command": "python",
  "args": ["-m", "mcps.recon"],
  "env": {
    "MCP_OUTPUT_ROOT": "${workspaceFolder}",
    "MCP_CONFIG_ROOT": "/path/to/security-Agents/config",
    "DOCKER_RUNNER_SIMULATE": "true"
  }
}
```

See [`docs/cursor-setup.md`](../docs/cursor-setup.md) for troubleshooting.
