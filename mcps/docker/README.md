# Tool-runner Docker image

Security tools container used by scan MCP services (`nmap`, `recon`, `httpx`, `nuclei`, `testssl`, `nikto`, `vm_executor`).

## Build

From repo root:

```bash
docker compose -f mcps/docker-compose.yml build tool-runner
```

Or directly:

```bash
docker build -t agentic-recon-tool-runner ./mcps/docker/tool-runner
```

## Run

```bash
export MCP_OUTPUT_ROOT="$(pwd)"
docker compose -f mcps/docker-compose.yml up -d tool-runner
export DOCKER_RUNNER_SIMULATE=false
export DOCKER_ARTIFACTS_MOUNT="${MCP_OUTPUT_ROOT}/.agentic-recon/artifacts:/artifacts"
```

## Included tools

`nmap`, `testssl.sh`, `nikto`, `httpx`, `nuclei`, `dig`, `whois`, `nslookup`, `curl`, `jq`

Artifacts are mounted at `/artifacts` inside the container.
