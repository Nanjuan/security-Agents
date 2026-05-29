# MCP Agentic Recon Orchestrator

Python-based MCP security/recon orchestration platform. Each MCP service is a standalone module under [`mcps/`](mcps/). Runtime data is written to **your AI workspace** (where Claude/Cursor runs), not inside the repo's service folders.

> **Why `mcps/` not `mcp/`?** A local folder named `mcp` would shadow the official Python [`mcp`](https://pypi.org/project/mcp/) SDK and break `FastMCP`.

---

## Project layout

```
security-Agents/
├── README.md                 ← you are here
├── pyproject.toml            ← install & dependencies
├── .env.example              ← copy to .env
├── docker-compose.yml        ← full stack (orchestrator + HTTP + tool-runner)
│
├── mcps/                     ← MCP service code ONLY (see mcps/README.md)
│   ├── scope_validator/      ← each service: server.py, README.md, schemas/
│   ├── nmap/, recon/, …
│   ├── shared/               ← paths, output writer, docker runner
│   └── docker-compose.yml    ← tool-runner only
│
├── app/                      ← unified transport + orchestrator (see app/README.md)
│   ├── mcp_stdio_server.py   ← all services over stdio
│   ├── mcp_http_server.py    ← all services over HTTP :8080
│   ├── orchestrator.py       ← workflow engine
│   ├── agents/               ← planning, recon, nmap, web scan, analysis
│   └── mcp_servers/          ← backward-compatible shims → mcps/
│
├── config/                   ← default JSON configs (tech_org) — see config/README.md
├── docs/                     ← architecture, workflow, security — see docs/README.md
├── tests/                    ← pytest suite — see tests/README.md
├── docker/                   ← legacy tool-runner path (see docker/README.md)
├── storage/                  ← legacy dev data; prefer .agentic-recon/ — see storage/README.md
└── .cursor/
    └── mcp.json              ← Cursor MCP config — see .cursor/README.md
```

### Runtime data (AI workspace)

When `MCP_OUTPUT_ROOT` is set to your workspace (recommended), all outputs land here:

```
{your-workspace}/.agentic-recon/
├── outputs/       ← JSON tool envelopes (chainable by other tools)
├── artifacts/     ← raw scan files (nmap XML, httpx JSON, …)
├── projects/      ← project.json + history.jsonl
├── results/       ← normalized result JSON
└── reports/       ← report.json + report.md
```

---

## Install

```bash
cd /path/to/security-Agents
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # optional: edit MCP_OUTPUT_ROOT, tokens
```

**Requirements:** Python 3.11+, Docker (optional for real scans).

---

## Environment variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `MCP_OUTPUT_ROOT` | current working directory | Where `.agentic-recon/` data is written |
| `MCP_CONFIG_ROOT` | `{repo}/config` | JSON config files |
| `DOCKER_RUNNER_SIMULATE` | `true` in dev | Skip Docker; simulate tool execution |
| `DOCKER_TOOL_RUNNER_IMAGE` | `agentic-recon-tool-runner` | Security tools container |
| `MCP_HTTP_TOKEN` | — | Bearer token for HTTP transport |

See [`.env.example`](.env.example) for the full list.

---

## How to run

### 1. Unified MCP server (all 17 services)

```bash
export MCP_OUTPUT_ROOT="$(pwd)"
export MCP_CONFIG_ROOT="/path/to/security-Agents/config"
python -m app.mcp_stdio_server          # stdio — use with Cursor
python -m app.mcp_http_server           # HTTP http://localhost:8080/mcp
```

### 2. Single MCP service

```bash
export MCP_OUTPUT_ROOT="$(pwd)"
export MCP_CONFIG_ROOT="/path/to/security-Agents/config"
python -m mcps.scope_validator
python -m mcps.nmap
python -m mcps.orchestrator
# … any service: python -m mcps.<service_name>
```

Full service list and per-service instructions: [`mcps/README.md`](mcps/README.md).

### 3. Full workflow (CLI smoke test)

```bash
export MCP_OUTPUT_ROOT="$(pwd)"
export DOCKER_RUNNER_SIMULATE=true
python -c "
from mcps.shared.json_store import read_json
from mcps.shared.paths import CONFIG_ROOT
from app.orchestrator import run_workflow
req = read_json(CONFIG_ROOT / 'project.config.json')
print(run_workflow(req, auto_approve=True))
"
```

### 4. Docker (real security tool execution)

```bash
export MCP_OUTPUT_ROOT="$(pwd)"
docker compose -f mcps/docker-compose.yml build tool-runner
docker compose -f mcps/docker-compose.yml up -d tool-runner
export DOCKER_RUNNER_SIMULATE=false
export DOCKER_ARTIFACTS_MOUNT="${MCP_OUTPUT_ROOT}/.agentic-recon/artifacts:/artifacts"
```

Full stack (orchestrator + HTTP + tool-runner): `docker compose up` from repo root.

### 5. Tests

```bash
pytest -v
```

See [`tests/README.md`](tests/README.md).

### 6. Cursor IDE

Copy or merge [`.cursor/mcp.json`](.cursor/mcp.json). Restart Cursor. See [`.cursor/README.md`](.cursor/README.md) and [`docs/cursor-setup.md`](docs/cursor-setup.md).

---

## Output format (for chaining tools)

Every MCP tool response can be persisted as a JSON envelope:

```json
{
  "output_id": "out_20260529120000",
  "service": "scope_validator",
  "tool": "validate_target_list",
  "timestamp": "2026-05-29T12:00:00Z",
  "schema_file": "validate_target_list.output.schema.json",
  "output_file": "/your/workspace/.agentic-recon/outputs/scope_validator/validate_target_list_out_....json",
  "output_dir": "/your/workspace/.agentic-recon/outputs/scope_validator",
  "data": { "status": "allowed", "project_id": "tech_org", "..." }
}
```

JSON Schemas: `mcps/{service}/schemas/*.output.schema.json`

Other tools/scripts read `output_file` directly — no need to parse MCP transport.

---

## MCP services (17)

| Service | Module | Docker | README |
|---------|--------|--------|--------|
| Scope Validator | `mcps.scope_validator` | No | [README](mcps/scope_validator/README.md) |
| Policy | `mcps.policy` | No | [README](mcps/policy/README.md) |
| Approval | `mcps.approval` | No | [README](mcps/approval/README.md) |
| Config | `mcps.config` | No | [README](mcps/config/README.md) |
| Secrets | `mcps.secrets` | No | [README](mcps/secrets/README.md) |
| Tool Registry | `mcps.tool_registry` | No | [README](mcps/tool_registry/README.md) |
| Run History | `mcps.run_history` | No | [README](mcps/run_history/README.md) |
| Result Normalizer | `mcps.result_normalizer` | No | [README](mcps/result_normalizer/README.md) |
| Project | `mcps.project` | No | [README](mcps/project/README.md) |
| Orchestrator | `mcps.orchestrator` | No | [README](mcps/orchestrator/README.md) |
| VM Executor | `mcps.vm_executor` | Yes | [README](mcps/vm_executor/README.md) |
| Recon | `mcps.recon` | Yes | [README](mcps/recon/README.md) |
| Nmap | `mcps.nmap` | Yes | [README](mcps/nmap/README.md) |
| TestSSL | `mcps.testssl` | Yes | [README](mcps/testssl/README.md) |
| Nikto | `mcps.nikto` | Yes | [README](mcps/nikto/README.md) |
| Httpx | `mcps.httpx` | Yes | [README](mcps/httpx/README.md) |
| Nuclei | `mcps.nuclei` | Yes | [README](mcps/nuclei/README.md) |

---

## Security controls

- Scope validation required before any scan
- Policy checks on every agent tool call
- Approval gate for risky actions (nmap aggressive, nikto, nuclei, …)
- Docker-only execution for security binaries
- Secrets stored separately; only references in project config
- All results normalized before reporting
- Full audit trail in `history.jsonl`

Details: [`docs/security-controls.md`](docs/security-controls.md)

---

## Documentation index

| Folder | README |
|--------|--------|
| [`mcps/`](mcps/) | [mcps/README.md](mcps/README.md) |
| [`app/`](app/) | [app/README.md](app/README.md) |
| [`config/`](config/) | [config/README.md](config/README.md) |
| [`docs/`](docs/) | [docs/README.md](docs/README.md) |
| [`tests/`](tests/) | [tests/README.md](tests/README.md) |
| [`docker/`](docker/) | [docker/README.md](docker/README.md) |
| [`storage/`](storage/) | [storage/README.md](storage/README.md) |
| [`.cursor/`](.cursor/) | [.cursor/README.md](.cursor/README.md) |
