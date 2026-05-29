# Workflow

## Phases

1. **Intake** — receive project request, create project record
2. **Scope validation** — Scope Validator MCP hard gate
3. **Policy check** — Policy MCP verifies orchestrator permissions
4. **Planning** — Planning agent builds scan plan from Tool Registry
5. **Recon** — DNS, WHOIS, reverse DNS via Recon MCP + Docker
6. **Scanning** — nmap, httpx, testssl via tool MCPs + VM Executor
7. **Normalization** — Result Normalizer MCP for all outputs
8. **Reporting** — JSON + Markdown reports
9. **History** — every action logged to JSONL

## Gate Ordering

Every scan action passes:

```
Scope Validator → Policy → Cost/Token Guard → Approval (if required) → Execute
```

## Approval Flow

Risky actions (nmap aggressive, nikto, nuclei, testssl full) create pending approval records. Use `approval_record_approval_decision` to approve or deny before execution proceeds.

## Example Project

Default example: `tech_org` — see `config/project.config.json`.
