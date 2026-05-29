"""Result analysis agent — aggregate findings and generate reports."""

from __future__ import annotations

import json
from typing import Any


def generate_report(
    project_id: str,
    results: list[dict[str, Any]],
    project_request: dict,
) -> dict[str, Any]:
    normalized_results = [r["normalized"] for r in results if r.get("normalized")]
    all_findings: list[dict[str, Any]] = []
    open_ports: list[dict] = []
    tls_findings: list[dict] = []
    web_findings: list[dict] = []
    nuclei_findings: list[dict] = []

    for nr in normalized_results:
        tool_name = nr.get("tool", {}).get("name", "")
        findings = nr.get("findings", [])
        all_findings.extend(findings)
        if tool_name == "nmap":
            open_ports.extend(findings)
        elif tool_name == "testssl":
            tls_findings.extend(findings)
        elif tool_name in ("httpx", "nikto"):
            web_findings.extend(findings)
        elif tool_name == "nuclei":
            nuclei_findings.extend(findings)

    report = {
        "project_id": project_id,
        "project_summary": {
            "name": project_request.get("project", {}).get("name", project_id),
            "description": project_request.get("project", {}).get("description", ""),
            "total_findings": len(all_findings),
            "scans_completed": len(normalized_results),
        },
        "scope": project_request.get("scope", {}),
        "methodology": [
            "Scope validation via Scope Validator MCP",
            "Policy enforcement via Policy MCP",
            "Docker-only execution via VM Executor MCP",
            "Result normalization via Result Normalizer MCP",
        ],
        "discovered_assets": project_request.get("targets", {}),
        "open_ports": open_ports,
        "tls_findings": tls_findings,
        "web_findings": web_findings,
        "nuclei_findings": nuclei_findings,
        "recommendations": _build_recommendations(all_findings),
        "normalized_results": normalized_results,
    }
    report["markdown"] = _to_markdown(report)
    return report


def _build_recommendations(findings: list[dict[str, Any]]) -> list[str]:
    recs = set()
    for f in findings:
        rec = f.get("recommendation")
        if rec:
            recs.add(rec)
    if not recs:
        recs.add("Continue monitoring approved targets within defined scope.")
    return sorted(recs)


def _to_markdown(report: dict[str, Any]) -> str:
    lines = [
        f"# Security Recon Report — {report['project_id']}",
        "",
        "## Project Summary",
        f"- **Name:** {report['project_summary']['name']}",
        f"- **Findings:** {report['project_summary']['total_findings']}",
        f"- **Scans:** {report['project_summary']['scans_completed']}",
        "",
        "## Scope",
        f"```json\n{json.dumps(report['scope'], indent=2)}\n```",
        "",
        "## Methodology",
    ]
    for step in report["methodology"]:
        lines.append(f"- {step}")
    lines.extend(["", "## Open Ports", f"Total: {len(report['open_ports'])}"])
    for f in report["open_ports"][:20]:
        lines.append(f"- {f.get('title', 'finding')}")
    lines.extend(["", "## TLS Findings", f"Total: {len(report['tls_findings'])}"])
    for f in report["tls_findings"][:20]:
        lines.append(f"- {f.get('title', 'finding')}")
    lines.extend(["", "## Web Findings", f"Total: {len(report['web_findings'])}"])
    for f in report["web_findings"][:20]:
        lines.append(f"- {f.get('title', 'finding')}")
    lines.extend(["", "## Recommendations"])
    for rec in report["recommendations"]:
        lines.append(f"- {rec}")
    return "\n".join(lines) + "\n"
