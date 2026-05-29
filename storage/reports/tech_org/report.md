# Security Recon Report — tech_org

## Project Summary
- **Name:** tech_org
- **Findings:** 3
- **Scans:** 6

## Scope
```json
{
  "allowed_domains": [
    "example.com"
  ],
  "allowed_cidrs": [
    "192.168.1.0/24"
  ],
  "blacklisted_urls": [
    "https://admin.example.com"
  ],
  "blacklisted_ips": [
    "192.168.1.1"
  ]
}
```

## Methodology
- Scope validation via Scope Validator MCP
- Policy enforcement via Policy MCP
- Docker-only execution via VM Executor MCP
- Result normalization via Result Normalizer MCP

## Open Ports
Total: 0

## TLS Findings
Total: 0

## Web Findings
Total: 0

## Recommendations
- Review discovered assets.
