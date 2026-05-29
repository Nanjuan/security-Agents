# Tool Registry MCP

Discover registered security tools and command profiles.

## Run standalone (stdio)

From your **AI workspace root** (where Claude/Cursor runs):

```bash
pip install -e "/path/to/security-Agents[dev]"
export MCP_OUTPUT_ROOT="$(pwd)"
python -m mcps.tool_registry
```

## Cursor / Claude Desktop config

```json
{
  "mcpServers": {
    "agentic-recon-tool-registry": {
      "command": "python",
      "args": ["-m", "mcps.tool_registry"],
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

- `tool_registry_list_tools`
- `tool_registry_get_tool_metadata`
- `tool_registry_register_tool`

## Output format

Every tool response is wrapped and written to your workspace:

```
{MCP_OUTPUT_ROOT}/.agentic-recon/outputs/tool_registry/{tool}_{output_id}.json
```

Envelope structure:

```json
{
  "output_id": "validate_target_list_20260529120000000000",
  "service": "tool_registry",
  "tool": "<tool_name>",
  "timestamp": "2026-05-29T12:00:00Z",
  "schema": "file://.../mcps/tool_registry/schemas/<tool>.output.schema.json",
  "schema_file": "<tool>.output.schema.json",
  "output_file": "/your/workspace/.agentic-recon/outputs/tool_registry/...",
  "output_dir": "/your/workspace/.agentic-recon/outputs/tool_registry",
  "data": { }
}
```

JSON Schemas live in [`schemas/`](schemas/). Other tools can read `output_file` directly.

## Docker

Not required — this service does not execute shell commands.

