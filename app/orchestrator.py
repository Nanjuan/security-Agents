"""Main orchestrator workflow engine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.mcp_servers import (
    config_mcp,
    httpx_mcp,
    nmap_mcp,
    project_mcp,
    recon_mcp,
    result_normalizer_mcp,
    run_history_mcp,
    scope_validator_mcp,
    testssl_mcp,
    tool_registry_mcp,
)
from app.settings import reports_dir
from app.utils.json_store import write_json
from app.utils.time import utc_now_iso
from app.workflow_state import get_workflow, set_workflow, stop_workflow


@dataclass
class GateResult:
    allowed: bool
    gate: str = ""
    details: dict | None = None


def check_budget(project_id: str) -> GateResult:
    limits = config_mcp.get_cost_limits()
    spent = run_history_mcp.get_cumulative_cost(project_id)
    if spent["estimated_usd"] >= float(limits.get("max_cost_usd", 10)):
        return GateResult(False, "cost", {"reason": "Cost budget exceeded", "spent": spent})
    if spent["tokens_used"] >= int(limits.get("max_tokens", 50000)):
        return GateResult(False, "cost", {"reason": "Token budget exceeded", "spent": spent})
    return GateResult(True)


def enforce_gates(
    agent_id: str,
    tool: str,
    project_id: str,
    targets: dict[str, list[str]],
    scope: dict[str, Any],
) -> GateResult:
    scope_result = scope_validator_mcp.validate_target_list(project_id, targets, scope)
    if scope_result["status"] != "allowed":
        run_history_mcp.record_error(project_id, agent_id, "Scope validation failed", scope_result)
        return GateResult(False, "scope", scope_result)

    from app.mcp_servers import policy_mcp

    policy_result = policy_mcp.check_tool_permission(agent_id, tool)
    if not policy_result["allowed"]:
        run_history_mcp.record_error(project_id, agent_id, "Policy denied", policy_result)
        return GateResult(False, "policy", policy_result)

    cost_result = check_budget(project_id)
    if not cost_result.allowed:
        run_history_mcp.record_error(project_id, agent_id, "Cost limit exceeded", cost_result.details)
        return cost_result

    return GateResult(True)


def run_workflow(project_request: dict, auto_approve: bool = False) -> dict[str, Any]:
    """
    Main workflow:
    1. Create or load project
    2. Load config
    3. Validate scope
    4. Check policy
    5. Discover available tools from Tool Registry MCP
    6. Build execution plan
    7. For each planned action: gates → execute → normalize → store → history
    8. Generate final report
    """
    project_id = project_request.get("project_id") or project_request.get("project", {}).get("name", "tech_org")
    scope = project_request.get("scope", config_mcp.get_allowed_scope(project_id))
    targets = project_request.get("targets", {"domains": [], "ips": [], "urls": []})
    constraints = project_request.get("constraints", {})

    set_workflow(project_id, {"project_id": project_id, "status": "running", "phase": "intake", "started_at": utc_now_iso()})

    run_history_mcp.record_event(project_id, "orchestrator_agent", "workflow_started", "orchestrator_mcp")

    project_mcp.create_project(project_id, project_request)
    project_mcp.update_phase_status(project_id, "scope_validation")

    scope_result = scope_validator_mcp.validate_target_list(project_id, targets, scope)
    run_history_mcp.record_tool_call(
        project_id, "orchestrator_agent", "scope_validator_mcp", "validate_target_list", targets, scope_result
    )
    if scope_result["status"] != "allowed":
        set_workflow(project_id, {"project_id": project_id, "status": "denied", "reason": scope_result["reason"]})
        return {"status": "denied", "phase": "scope_validation", "details": scope_result}

    policy_gate = enforce_gates("orchestrator_agent", "*", project_id, targets, scope)
    if not policy_gate.allowed:
        return {"status": "denied", "phase": "policy", "details": policy_gate.details}

    project_mcp.update_phase_status(project_id, "planning")
    registry = tool_registry_mcp.list_tools()
    allowed_tool_names = set(constraints.get("allowed_tools", []))

    from app.agents.planning_agent import build_plan

    plan = build_plan(targets, registry.get("tools", []), allowed_tool_names)
    run_history_mcp.record_event(project_id, "planning_agent", "plan_created", metadata={"steps": len(plan)})

    results: list[dict[str, Any]] = []
    project_mcp.update_phase_status(project_id, "recon")

    from app.agents.recon_agent import run_recon_phase
    from app.agents.nmap_agent import run_nmap_phase
    from app.agents.web_scan_agent import run_web_scan_phase

    recon_results = run_recon_phase(project_id, targets, scope, auto_approve=auto_approve)
    results.extend(recon_results)

    project_mcp.update_phase_status(project_id, "scanning")
    nmap_results = run_nmap_phase(project_id, targets, scope, auto_approve=auto_approve)
    results.extend(nmap_results)

    web_results = run_web_scan_phase(project_id, targets, scope, auto_approve=auto_approve)
    results.extend(web_results)

    for result in results:
        normalized = result.get("normalized")
        if normalized:
            project_mcp.store_result(project_id, normalized)

    project_mcp.update_phase_status(project_id, "reporting")
    from app.agents.result_analysis_agent import generate_report

    report = generate_report(project_id, results, project_request)
    report_json_path = reports_dir(project_id) / "report.json"
    report_md_path = reports_dir(project_id) / "report.md"
    write_json(report_json_path, report)
    report_md_path.write_text(report.get("markdown", ""), encoding="utf-8")

    project_mcp.update_phase_status(project_id, "completed")
    set_workflow(project_id, {"project_id": project_id, "status": "completed", "completed_at": utc_now_iso()})
    run_history_mcp.record_event(project_id, "orchestrator_agent", "workflow_completed", "orchestrator_mcp")

    return {
        "status": "completed",
        "project_id": project_id,
        "results_count": len(results),
        "report_json": str(report_json_path),
        "report_md": str(report_md_path),
        "scope_validation": scope_result,
    }


def run_phase(project_id: str, phase: str, context: dict | None = None) -> dict[str, Any]:
    project = project_mcp.get_project(project_id)
    if "error" in project:
        return project
    set_workflow(project_id, {"project_id": project_id, "status": "running", "phase": phase})
    run_history_mcp.record_event(project_id, "orchestrator_agent", f"phase_{phase}", "orchestrator_mcp")
    return {"status": "running", "project_id": project_id, "phase": phase, "context": context or {}}


def dispatch_agent_task(project_id: str, agent_id: str, task: str, payload: dict) -> dict[str, Any]:
    run_history_mcp.record_event(project_id, agent_id, task, "orchestrator_mcp", metadata=payload)
    return {"status": "dispatched", "agent_id": agent_id, "task": task, "payload": payload}


def get_workflow_status(project_id: str) -> dict[str, Any]:
    return get_workflow(project_id)
