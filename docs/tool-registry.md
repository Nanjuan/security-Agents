# Tool Registry

## Registered Tools

| Tool | Server | Risk | Scope Required | Approval Required |
|------|--------|------|----------------|-------------------|
| nmap.scan | nmap_mcp | medium | yes | safe: no, aggressive: yes |
| testssl.scan | testssl_mcp | low | yes | safe: no, full: yes |
| nikto.scan | nikto_mcp | medium | yes | yes |
| httpx.probe | httpx_mcp | low | yes | no |
| nuclei.scan | nuclei_mcp | high | yes | yes |
| recon.dns | recon_mcp | low | yes | no |
| recon.whois | recon_mcp | low | yes | no |

## Command Profiles

Profiles in `config/tool-registry.config.json` define safe command templates. Commands are never built from raw user input — only from registered templates with `{project_id}` and `{target}` placeholders.

## MCP Tools

- `tool_registry_list_tools` — discover available tools
- `tool_registry_get_tool_metadata` — get risk/approval flags
- `tool_registry_register_tool` — add new tool entries
- `tool_registry_disable_tool` / `tool_registry_enable_tool`
