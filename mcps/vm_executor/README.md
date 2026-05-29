# Vm Executor MCP

Execute allowlisted commands inside Docker tool-runner.

## Run standalone (stdio)

From your **AI workspace root** (where Claude/Cursor runs):

```bash
pip install -e "/path/to/security-Agents[dev]"
export MCP_OUTPUT_ROOT="$(pwd)"
python -m mcps.vm_executor
```

## Cursor / Claude Desktop config

```json
{
  "mcpServers": {
    "agentic-recon-vm-executor": {
      "command": "python",
      "args": ["-m", "mcps.vm_executor"],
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

- `vm_executor_run_container_command`
- `vm_executor_check_tool_installed`

## Output format

Every tool response is wrapped and written to your workspace:

```
{MCP_OUTPUT_ROOT}/.agentic-recon/outputs/vm_executor/{tool}_{output_id}.json
```

Envelope structure:

```json
{
  "output_id": "validate_target_list_20260529120000000000",
  "service": "vm_executor",
  "tool": "<tool_name>",
  "timestamp": "2026-05-29T12:00:00Z",
  "schema": "file://.../mcps/vm_executor/schemas/<tool>.output.schema.json",
  "schema_file": "<tool>.output.schema.json",
  "output_file": "/your/workspace/.agentic-recon/outputs/vm_executor/...",
  "output_dir": "/your/workspace/.agentic-recon/outputs/vm_executor",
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

