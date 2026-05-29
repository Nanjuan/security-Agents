# Cursor Setup

## Prerequisites

- Python 3.11+
- Project installed: `pip install -e ".[dev]"` from repo root

## stdio Mode (recommended)

The [`.cursor/mcp.json`](../.cursor/mcp.json) file includes unified and per-service entries:

```json
{
  "mcpServers": {
    "agentic-recon-stdio": {
      "command": "python",
      "args": ["-m", "app.mcp_stdio_server"],
      "env": {
        "MCP_TRANSPORT": "stdio",
        "MCP_OUTPUT_ROOT": "${workspaceFolder}",
        "MCP_CONFIG_ROOT": "/absolute/path/to/security-Agents/config",
        "DOCKER_RUNNER_SIMULATE": "true"
      }
    }
  }
}
```

**Important:** Set `MCP_CONFIG_ROOT` to the repo's `config/` directory (absolute path). Set `MCP_OUTPUT_ROOT` to `${workspaceFolder}` so outputs land in your open project under `.agentic-recon/`.

Restart Cursor after editing. The unified server exposes all orchestrator, gate, and tool MCP tools.

### Per-service mode

Run individual MCP servers — see [`mcps/README.md`](../mcps/README.md) and each `mcps/{service}/README.md`.

## HTTP Mode

1. Start the HTTP server:
   ```bash
   export MCP_OUTPUT_ROOT="$(pwd)"
   export MCP_HTTP_TOKEN=your-token
   python -m app.mcp_http_server
   ```

2. Or use Docker Compose:
   ```bash
   export MCP_OUTPUT_ROOT="$(pwd)"
   docker compose up mcp-http
   ```

3. Configure Cursor (included in `.cursor/mcp.json`):
   ```json
   {
     "mcpServers": {
       "agentic-recon-http": {
         "url": "http://localhost:8080/mcp",
         "headers": {
           "Authorization": "Bearer ${MCP_HTTP_TOKEN}"
         }
       }
     }
   }
   ```

## Key tools

- `orchestrator_start_workflow` — full workflow with project config payload
- `scope_validator_validate_target_list` — test scope rules
- `tool_registry_list_tools` — discover registered tools
- `run_history_get_project_history` — view audit log

## Output files

Tool responses include `output_file` pointing to:

```
{workspace}/.agentic-recon/outputs/{service}/{tool}_{output_id}.json
```

Other tools can read these JSON files directly.

## Troubleshooting

- **Server won't start:** ensure venv is active and `pip install -e ".[dev]"` completed
- **Config not found:** set `MCP_CONFIG_ROOT` to absolute path of `security-Agents/config`
- **Docker scans fail locally:** set `DOCKER_RUNNER_SIMULATE=true` for dev without Docker
- **HTTP auth errors:** verify `MCP_HTTP_TOKEN` matches between server and Cursor config
