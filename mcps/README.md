# MCP Services (`mcps/`)

This folder contains **code only** — no runtime data. Each subfolder is a standalone MCP server you can run with `python -m mcps.<name>`.

Data is written to `{MCP_OUTPUT_ROOT}/.agentic-recon/` (defaults to your current working directory).

## Prerequisites

```bash
cd /path/to/security-Agents
pip install -e ".[dev]"
export MCP_OUTPUT_ROOT="$(pwd)"
export MCP_CONFIG_ROOT="/path/to/security-Agents/config"
```

## Run one service (stdio)

```bash
python -m mcps.scope_validator
python -m mcps.nmap
python -m mcps.orchestrator
# pattern: python -m mcps.<folder_name>
```

## Run all services (unified)

```bash
python -m app.mcp_stdio_server    # from repo root
```

## Docker for scan tools

Services marked **Docker: Yes** execute commands inside the tool-runner container.

```bash
export MCP_OUTPUT_ROOT="$(pwd)"
docker compose -f mcps/docker-compose.yml up -d tool-runner
export DOCKER_RUNNER_SIMULATE=false
export DOCKER_ARTIFACTS_MOUNT="${MCP_OUTPUT_ROOT}/.agentic-recon/artifacts:/artifacts"
```

## Shared code

| Path | Purpose |
|------|---------|
| [`shared/paths.py`](shared/paths.py) | `MCP_OUTPUT_ROOT`, `.agentic-recon/` layout |
| [`shared/output.py`](shared/output.py) | JSON envelope + `output_file` writer |
| [`shared/docker_runner.py`](shared/docker_runner.py) | Allowlisted Docker execution |
| [`shared/tool_helpers.py`](shared/tool_helpers.py) | Scope/policy/approval gates for tools |
| [`registry.py`](registry.py) | Registers all services on one FastMCP instance |

## Services

| Folder | Run command | Docker | README |
|--------|-------------|--------|--------|
| `scope_validator/` | `python -m mcps.scope_validator` | No | [README](scope_validator/README.md) |
| `policy/` | `python -m mcps.policy` | No | [README](policy/README.md) |
| `approval/` | `python -m mcps.approval` | No | [README](approval/README.md) |
| `config/` | `python -m mcps.config` | No | [README](config/README.md) |
| `secrets/` | `python -m mcps.secrets` | No | [README](secrets/README.md) |
| `tool_registry/` | `python -m mcps.tool_registry` | No | [README](tool_registry/README.md) |
| `run_history/` | `python -m mcps.run_history` | No | [README](run_history/README.md) |
| `result_normalizer/` | `python -m mcps.result_normalizer` | No | [README](result_normalizer/README.md) |
| `project/` | `python -m mcps.project` | No | [README](project/README.md) |
| `orchestrator/` | `python -m mcps.orchestrator` | No | [README](orchestrator/README.md) |
| `vm_executor/` | `python -m mcps.vm_executor` | Yes | [README](vm_executor/README.md) |
| `recon/` | `python -m mcps.recon` | Yes | [README](recon/README.md) |
| `nmap/` | `python -m mcps.nmap` | Yes | [README](nmap/README.md) |
| `testssl/` | `python -m mcps.testssl` | Yes | [README](testssl/README.md) |
| `nikto/` | `python -m mcps.nikto` | Yes | [README](nikto/README.md) |
| `httpx/` | `python -m mcps.httpx` | Yes | [README](httpx/README.md) |
| `nuclei/` | `python -m mcps.nuclei` | Yes | [README](nuclei/README.md) |

## Output JSON schemas

Each service may define `schemas/*.output.schema.json`. Tool responses include `schema_file` and `output_file` so downstream tools can validate and read results from disk.
