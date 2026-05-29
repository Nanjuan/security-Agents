# Configuration (`config/`)

Default JSON configuration for the `tech_org` example project. Read by [`mcps/config/`](../mcps/config/) and the orchestrator.

**No executable code** — edit these files or point `MCP_CONFIG_ROOT` at a custom directory.

## Files

| File | Purpose |
|------|---------|
| `project.config.json` | Example project request (targets, scope, constraints) |
| `scope.config.json` | Allowed domains, CIDRs, blacklists |
| `blacklist.config.json` | Global blocklist patterns |
| `policy.config.json` | Per-agent tool permissions |
| `cost-limits.config.json` | Max cost USD and token budget |
| `tool-registry.config.json` | Registered tools and safe command profiles |

## Use

Set the config root when running MCP services:

```bash
export MCP_CONFIG_ROOT="/path/to/security-Agents/config"
python -m mcps.config          # load/save via MCP tools
python -m app.mcp_stdio_server # orchestrator reads configs automatically
```

Load via MCP tool: `config_load_config` with `config_name` = `project`, `policy`, `scope`, etc.

## Override for another project

Copy this folder to your AI workspace and set:

```bash
export MCP_CONFIG_ROOT="$(pwd)/config"
```

Do **not** store raw API tokens here — use `secret://` references and [`mcps/secrets/`](../mcps/secrets/).
