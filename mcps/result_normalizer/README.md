# Result Normalizer MCP

Normalize tool output to universal JSON schema.

## Run standalone (stdio)

From your **AI workspace root** (where Claude/Cursor runs):

```bash
pip install -e "/path/to/security-Agents[dev]"
export MCP_OUTPUT_ROOT="$(pwd)"
python -m mcps.result_normalizer
```

## Cursor / Claude Desktop config

```json
{
  "mcpServers": {
    "agentic-recon-result-normalizer": {
      "command": "python",
      "args": ["-m", "mcps.result_normalizer"],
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

- `result_normalizer_normalize_nmap_result`
- `result_normalizer_normalize_generic_result`

## Output format

Every tool response is wrapped and written to your workspace:

```
{MCP_OUTPUT_ROOT}/.agentic-recon/outputs/result_normalizer/{tool}_{output_id}.json
```

Envelope structure:

```json
{
  "output_id": "validate_target_list_20260529120000000000",
  "service": "result_normalizer",
  "tool": "<tool_name>",
  "timestamp": "2026-05-29T12:00:00Z",
  "schema": "file://.../mcps/result_normalizer/schemas/<tool>.output.schema.json",
  "schema_file": "<tool>.output.schema.json",
  "output_file": "/your/workspace/.agentic-recon/outputs/result_normalizer/...",
  "output_dir": "/your/workspace/.agentic-recon/outputs/result_normalizer",
  "data": { }
}
```

JSON Schemas live in [`schemas/`](schemas/). Other tools can read `output_file` directly.

## Docker

Not required — this service does not execute shell commands.

