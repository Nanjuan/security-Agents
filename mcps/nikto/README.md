# Nikto MCP

Web vulnerability scan via Docker nikto.

## Run standalone (stdio)

From your **AI workspace root** (where Claude/Cursor runs):

```bash
pip install -e "/path/to/security-Agents[dev]"
export MCP_OUTPUT_ROOT="$(pwd)"
python -m mcps.nikto
```

## Cursor / Claude Desktop config

```json
{
  "mcpServers": {
    "agentic-recon-nikto": {
      "command": "python",
      "args": ["-m", "mcps.nikto"],
      "env": {
        "MCP_OUTPUT_ROOT": "${workspaceFolder}",
        "MCP_CONFIG_ROOT": "/path/to/security-Agents/config",
        "DOCKER_RUNNER_SIMULATE": "true"
      }
    }
  }
}
```

## Tools

- `nikto_safe_web_scan`

## Output format

Every tool response is wrapped and written to your workspace:

```
{MCP_OUTPUT_ROOT}/.agentic-recon/outputs/nikto/{tool}_{output_id}.json
```

Envelope structure:

```json
{
  "output_id": "validate_target_list_20260529120000000000",
  "service": "nikto",
  "tool": "<tool_name>",
  "timestamp": "2026-05-29T12:00:00Z",
  "schema": "file://.../mcps/nikto/schemas/<tool>.output.schema.json",
  "schema_file": "<tool>.output.schema.json",
  "output_file": "/your/workspace/.agentic-recon/outputs/nikto/...",
  "output_dir": "/your/workspace/.agentic-recon/outputs/nikto",
  "data": { }
}
```

JSON Schemas live in [`schemas/`](schemas/). Other tools can read `output_file` directly.

## Docker (required for tool execution)

Start the tool-runner container from the repo root:

```bash
docker compose -f mcp/docker-compose.yml up -d tool-runner
export DOCKER_RUNNER_SIMULATE=false
export DOCKER_ARTIFACTS_MOUNT="${{MCP_OUTPUT_ROOT}}/.agentic-recon/artifacts:/artifacts"
```

See [mcp/docker-compose.yml](../docker-compose.yml).

