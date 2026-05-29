# Approval MCP

Manual approval gate for risky scan actions.

## Run standalone (stdio)

From your **AI workspace root** (where Claude/Cursor runs):

```bash
pip install -e "/path/to/security-Agents[dev]"
export MCP_OUTPUT_ROOT="$(pwd)"
python -m mcps.approval
```

## Cursor / Claude Desktop config

```json
{
  "mcpServers": {
    "agentic-recon-approval": {
      "command": "python",
      "args": ["-m", "mcps.approval"],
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

- `approval_request_approval`
- `approval_get_approval_status`
- `approval_record_approval_decision`

## Output format

Every tool response is wrapped and written to your workspace:

```
{MCP_OUTPUT_ROOT}/.agentic-recon/outputs/approval/{tool}_{output_id}.json
```

Envelope structure:

```json
{
  "output_id": "validate_target_list_20260529120000000000",
  "service": "approval",
  "tool": "<tool_name>",
  "timestamp": "2026-05-29T12:00:00Z",
  "schema": "file://.../mcps/approval/schemas/<tool>.output.schema.json",
  "schema_file": "<tool>.output.schema.json",
  "output_file": "/your/workspace/.agentic-recon/outputs/approval/...",
  "output_dir": "/your/workspace/.agentic-recon/outputs/approval",
  "data": { }
}
```

JSON Schemas live in [`schemas/`](schemas/). Other tools can read `output_file` directly.

## Docker

Not required — this service does not execute shell commands.

