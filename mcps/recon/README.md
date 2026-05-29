# Recon MCP

DNS/WHOIS recon via Docker (dig, whois, nslookup).

## Run standalone (stdio)

From your **AI workspace root** (where Claude/Cursor runs):

```bash
pip install -e "/path/to/security-Agents[dev]"
export MCP_OUTPUT_ROOT="$(pwd)"
python -m mcps.recon
```

## Cursor / Claude Desktop config

```json
{
  "mcpServers": {
    "agentic-recon-recon": {
      "command": "python",
      "args": ["-m", "mcps.recon"],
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

- `recon_domain_lookup`
- `recon_whois_lookup`
- `recon_dns_records`

## Output format

Every tool response is wrapped and written to your workspace:

```
{MCP_OUTPUT_ROOT}/.agentic-recon/outputs/recon/{tool}_{output_id}.json
```

Envelope structure:

```json
{
  "output_id": "validate_target_list_20260529120000000000",
  "service": "recon",
  "tool": "<tool_name>",
  "timestamp": "2026-05-29T12:00:00Z",
  "schema": "file://.../mcps/recon/schemas/<tool>.output.schema.json",
  "schema_file": "<tool>.output.schema.json",
  "output_file": "/your/workspace/.agentic-recon/outputs/recon/...",
  "output_dir": "/your/workspace/.agentic-recon/outputs/recon",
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

