# Tests (`tests/`)

Pytest suite for security gates, normalization, tool registry, and VM executor.

## Run

```bash
cd /path/to/security-Agents
pip install -e ".[dev]"
pytest -v
pytest tests/test_scope_validator.py -v   # single module
```

Tests use simulated Docker (`DOCKER_RUNNER_SIMULATE=true`) by default — no container required.

## Modules

| File | Covers |
|------|--------|
| `test_scope_validator.py` | Domain/IP/URL scope rules, CIDR, blacklist |
| `test_policy.py` | Agent permissions, wildcards, denials |
| `test_result_normalizer.py` | Nmap XML parsing, normalized JSON schema |
| `test_tool_registry.py` | List/register/disable tools, command profiles |
| `test_vm_executor.py` | Command allowlist, blocklist, simulated Docker |

## Configuration

Pytest paths and `pythonpath` are set in [`pyproject.toml`](../pyproject.toml).

Tests import via `app.mcp_servers` shims (which delegate to `mcps/`).
