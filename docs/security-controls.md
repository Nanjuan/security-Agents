# Security Controls

## Enforced Controls

| Control | Implementation |
|---------|----------------|
| Scope validation required | `scope_validator_mcp` — deny-by-default |
| Policy check required | `policy_mcp` — per-agent tool permissions |
| Approval for risky actions | `approval_mcp` — pending until approved |
| Docker-only execution | `vm_executor_mcp` + `docker_runner.py` |
| No raw host commands | Command allowlist + blocklist patterns |
| Secrets not logged | Run history logs reference names only |
| Normalized results required | All tool output via Result Normalizer MCP |
| Run history required | JSONL at `storage/projects/{id}/history.jsonl` |

## Allowed Binaries (Docker only)

`nmap`, `testssl.sh`, `nikto`, `httpx`, `nuclei`, `dig`, `whois`, `nslookup`, `curl`

## Blocked Patterns

`rm -rf`, `sudo`, `chmod 777`, `masscan`, `hydra`, `sqlmap`, `nc -e`, `bash -i`, reverse shell patterns, `mkfifo`, `/dev/tcp`

## Secrets

- Project config stores only `secret://` references
- Only `orchestrator_agent` may read secrets
- Secrets stored under `storage/secrets/` with restricted permissions

## Defensive Defaults

- Out-of-scope targets blocked
- Agents cannot bypass orchestrator workflow
- No API tokens in project JSON files
