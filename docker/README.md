# Docker (`docker/`)

Legacy path for the security tool-runner image. **Prefer** [`mcps/docker/`](../mcps/docker/) and [`mcps/docker-compose.yml`](../mcps/docker-compose.yml) for MCP tool execution.

## Tool-runner image

Builds a container with: `nmap`, `testssl.sh`, `nikto`, `httpx`, `nuclei`, `dig`, `whois`, `nslookup`, `curl`, `jq`.

### Build (this path)

```bash
docker build -t agentic-recon-tool-runner ./docker/tool-runner
```

### Build (recommended — mcps path)

```bash
docker compose -f mcps/docker-compose.yml build tool-runner
```

## Full stack

From repo root:

```bash
export MCP_OUTPUT_ROOT="$(pwd)"
docker compose up --build
```

Services: `mcp-orchestrator`, `tool-runner`, `mcp-http` (port 8080).

Artifacts mount: `${MCP_OUTPUT_ROOT}/.agentic-recon/artifacts:/artifacts`
