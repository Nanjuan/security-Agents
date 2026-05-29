"""Result Normalizer MCP — universal result schema."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from mcps.shared.time import new_id, utc_now_iso


def _base_result(
    project_id: str,
    tool_name: str,
    mcp_server: str,
    target_type: str,
    target_value: str,
    summary: str,
    findings: list[dict[str, Any]],
    raw_artifact_path: str = "",
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    now = utc_now_iso()
    return {
        "result_id": new_id("result"),
        "project_id": project_id,
        "tool": {"name": tool_name, "version": "unknown", "mcp_server": mcp_server},
        "target": {"type": target_type, "value": target_value},
        "status": "success",
        "started_at": now,
        "completed_at": now,
        "summary": summary,
        "findings": findings,
        "raw_artifact_path": raw_artifact_path,
        "metadata": metadata or {"command_profile": "default", "cost_usd": 0.0, "tokens_used": 0},
    }


def _parse_nmap_xml(path: Path) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    if not path.exists():
        return findings
    try:
        root = ET.parse(path).getroot()
        for host in root.findall("host"):
            for port in host.findall(".//port"):
                state = port.find("state")
                if state is not None and state.get("state") == "open":
                    portid = port.get("portid", "")
                    protocol = port.get("protocol", "tcp")
                    service_el = port.find("service")
                    service = service_el.get("name", "unknown") if service_el is not None else "unknown"
                    findings.append({
                        "finding_id": new_id("finding"),
                        "title": f"Open port {portid}/{protocol}",
                        "severity": "informational",
                        "description": f"TCP port {portid} is open and running {service}.",
                        "evidence": {"port": int(portid) if portid.isdigit() else portid, "protocol": protocol, "service": service},
                        "recommendation": "Restrict access to trusted administrative networks.",
                    })
    except ET.ParseError:
        pass
    return findings


def normalize_nmap_result(project_id: str, target: str, artifact_path: str) -> dict[str, Any]:
    path = Path(artifact_path)
    findings = _parse_nmap_xml(path)
    return _base_result(
        project_id, "nmap", "nmap_mcp", "ip", target,
        "Open ports discovered." if findings else "No open ports found.",
        findings, artifact_path, {"command_profile": "nmap_safe_service_detection"},
    )


def normalize_testssl_result(project_id: str, target: str, artifact_path: str) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    path = Path(artifact_path)
    if path.exists():
        try:
            data = json.loads(path.read_text())
            for item in data if isinstance(data, list) else []:
                severity = item.get("severity", "informational")
                findings.append({
                    "finding_id": new_id("finding"),
                    "title": item.get("id", "TLS finding"),
                    "severity": severity,
                    "description": item.get("finding", ""),
                    "evidence": item,
                    "recommendation": "Review TLS configuration.",
                })
        except (json.JSONDecodeError, TypeError):
            pass
    return _base_result(
        project_id, "testssl", "testssl_mcp", "url", target,
        f"{len(findings)} TLS findings.", findings, artifact_path,
    )


def normalize_nikto_result(project_id: str, target: str, artifact_path: str) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    path = Path(artifact_path)
    if path.exists():
        try:
            data = json.loads(path.read_text())
            for item in data.get("vulnerabilities", []) if isinstance(data, dict) else []:
                findings.append({
                    "finding_id": new_id("finding"),
                    "title": item.get("msg", "Web finding"),
                    "severity": "medium",
                    "description": item.get("msg", ""),
                    "evidence": item,
                    "recommendation": "Review web server configuration.",
                })
        except (json.JSONDecodeError, TypeError):
            pass
    return _base_result(project_id, "nikto", "nikto_mcp", "url", target, f"{len(findings)} web findings.", findings, artifact_path)


def normalize_httpx_result(project_id: str, target: str, artifact_path: str) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    path = Path(artifact_path)
    if path.exists():
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            try:
                item = json.loads(line)
                findings.append({
                    "finding_id": new_id("finding"),
                    "title": f"HTTP {item.get('status_code', 'unknown')} — {item.get('title', target)}",
                    "severity": "informational",
                    "description": f"Host responded with status {item.get('status_code')}.",
                    "evidence": item,
                    "recommendation": "Review exposed web services.",
                })
            except json.JSONDecodeError:
                continue
    return _base_result(project_id, "httpx", "httpx_mcp", "url", target, f"{len(findings)} HTTP probes.", findings, artifact_path)


def normalize_nuclei_result(project_id: str, target: str, artifact_path: str) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    path = Path(artifact_path)
    if path.exists():
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            try:
                item = json.loads(line)
                findings.append({
                    "finding_id": new_id("finding"),
                    "title": item.get("info", {}).get("name", "Nuclei finding"),
                    "severity": item.get("info", {}).get("severity", "unknown"),
                    "description": item.get("info", {}).get("description", ""),
                    "evidence": item,
                    "recommendation": "Investigate and remediate vulnerability.",
                })
            except json.JSONDecodeError:
                continue
    return _base_result(project_id, "nuclei", "nuclei_mcp", "url", target, f"{len(findings)} nuclei findings.", findings, artifact_path)


def normalize_recon_result(project_id: str, target: str, raw_output: str, tool: str = "recon") -> dict[str, Any]:
    findings = [{
        "finding_id": new_id("finding"),
        "title": f"Recon output for {target}",
        "severity": "informational",
        "description": raw_output[:500],
        "evidence": {"output": raw_output[:2000]},
        "recommendation": "Review discovered assets.",
    }] if raw_output.strip() else []
    return _base_result(project_id, tool, "recon_mcp", "domain", target, "Recon completed.", findings)


def normalize_generic_result(project_id: str, tool: str, target: str, raw: Any) -> dict[str, Any]:
    return _base_result(
        project_id, tool, "generic", "unknown", target,
        "Generic normalization applied.",
        [{
            "finding_id": new_id("finding"),
            "title": f"{tool} result",
            "severity": "informational",
            "description": str(raw)[:500],
            "evidence": {"raw": str(raw)[:2000]},
            "recommendation": "Review raw output.",
        }],
    )


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="result_normalizer_normalize_nmap_result")
    def normalize_nmap_tool(project_id: str, target: str, artifact_path: str) -> dict:
        return normalize_nmap_result(project_id, target, artifact_path)

    @mcp.tool(name="result_normalizer_normalize_testssl_result")
    def normalize_testssl_tool(project_id: str, target: str, artifact_path: str) -> dict:
        return normalize_testssl_result(project_id, target, artifact_path)

    @mcp.tool(name="result_normalizer_normalize_nikto_result")
    def normalize_nikto_tool(project_id: str, target: str, artifact_path: str) -> dict:
        return normalize_nikto_result(project_id, target, artifact_path)

    @mcp.tool(name="result_normalizer_normalize_httpx_result")
    def normalize_httpx_tool(project_id: str, target: str, artifact_path: str) -> dict:
        return normalize_httpx_result(project_id, target, artifact_path)

    @mcp.tool(name="result_normalizer_normalize_nuclei_result")
    def normalize_nuclei_tool(project_id: str, target: str, artifact_path: str) -> dict:
        return normalize_nuclei_result(project_id, target, artifact_path)

    @mcp.tool(name="result_normalizer_normalize_recon_result")
    def normalize_recon_tool(project_id: str, target: str, raw_output: str, tool: str = "recon") -> dict:
        return normalize_recon_result(project_id, target, raw_output, tool)

    @mcp.tool(name="result_normalizer_normalize_generic_result")
    def normalize_generic_tool(project_id: str, tool: str, target: str, raw: str) -> dict:
        return normalize_generic_result(project_id, tool, target, raw)
