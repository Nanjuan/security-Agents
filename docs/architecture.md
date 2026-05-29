# Architecture

## Overview

The MCP Agentic Recon Orchestrator implements the Model Context Protocol architecture where Cursor acts as the MCP host, connecting to this project as an MCP server via stdio or HTTP transport.

## Components

### Transport Layer

- `app/mcp_stdio_server.py` — stdio transport for local Cursor integration
- `app/mcp_http_server.py` — streamable HTTP transport on port 8080

### Orchestration

- `app/orchestrator.py` — main workflow engine (`run_workflow`)
- `app/agents/` — role-based handlers (planning, recon, nmap, web scan, analysis)

### MCP Server Modules (`app/mcp_servers/`)

| Server | Purpose |
|--------|---------|
| orchestrator_mcp | Workflow coordination tools |
| scope_validator_mcp | Hard gate — deny out-of-scope targets |
| policy_mcp | Agent/tool permission enforcement |
| approval_mcp | Manual approval for risky scans |
| tool_registry_mcp | Tool discovery and metadata |
| result_normalizer_mcp | Universal result schema |
| run_history_mcp | JSONL audit log |
| secrets_mcp | Secure secret storage |
| config_mcp | Configuration management |
| project_mcp | Project lifecycle |
| vm_executor_mcp | Docker-only command execution |
| recon/nmap/testssl/nikto/httpx/nuclei | Security tool wrappers |

## Data Flow

```
Project intake → scope validation → policy check → approval (if needed)
→ planning → recon → scanning → normalization → analysis → reporting → history
```

## Internal vs External Calls

Cursor connects to unified transport entrypoints that register all tools. The orchestrator calls MCP handler functions **in-process** for gate ordering and performance — no MCP loopback.

## Storage Layout

```
storage/
├── projects/{project_id}/project.json
├── projects/{project_id}/history.jsonl
├── results/{project_id}/
├── reports/{project_id}/report.json
└── artifacts/{project_id}/{tool}/
```
