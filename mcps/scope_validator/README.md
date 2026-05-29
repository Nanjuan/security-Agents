# Scope Validator MCP

Hard gate — validates targets against approved scope before any scan.

## Run standalone (stdio)

From your **AI workspace root** (where Claude/Cursor runs):

```bash
pip install -e "/path/to/security-Agents[dev]"
export MCP_OUTPUT_ROOT="$(pwd)"
python -m mcps.scope_validator
```

## Cursor / Claude Desktop config

```json
{
  "mcpServers": {
    "agentic-recon-scope-validator": {
      "command": "python",
      "args": ["-m", "mcps.scope_validator"],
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

- `scope_validator_validate_domain`
- `scope_validator_validate_ip`
- `scope_validator_validate_url`
- `scope_validator_validate_target_list`

## Output format

Every tool response is wrapped and written to your workspace:

```
{MCP_OUTPUT_ROOT}/.agentic-recon/outputs/scope_validator/{tool}_{output_id}.json
```

Envelope structure:

```json
{
  "output_id": "validate_target_list_20260529120000000000",
  "service": "scope_validator",
  "tool": "<tool_name>",
  "timestamp": "2026-05-29T12:00:00Z",
  "schema": "file://.../mcps/scope_validator/schemas/<tool>.output.schema.json",
  "schema_file": "<tool>.output.schema.json",
  "output_file": "/your/workspace/.agentic-recon/outputs/scope_validator/...",
  "output_dir": "/your/workspace/.agentic-recon/outputs/scope_validator",
  "data": { }
}
```

JSON Schemas live in [`schemas/`](schemas/). Other tools can read `output_file` directly.

## Docker

Not required — this service does not execute shell commands.

