"""Project MCP — project lifecycle and result storage."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from mcps.shared.paths import project_file_path, results_dir
from mcps.shared.json_store import read_json, write_json
from mcps.shared.time import utc_now_iso


def create_project(project_id: str, project_data: dict[str, Any]) -> dict[str, Any]:
    record = {
        "project_id": project_id,
        "created_at": utc_now_iso(),
        "updated_at": utc_now_iso(),
        **project_data,
    }
    write_json(project_file_path(project_id), record)
    return record


def update_project(project_id: str, updates: dict[str, Any]) -> dict[str, Any]:
    existing = read_json(project_file_path(project_id), default={})
    existing.update(updates)
    existing["updated_at"] = utc_now_iso()
    write_json(project_file_path(project_id), existing)
    return existing


def get_project(project_id: str) -> dict[str, Any]:
    return read_json(project_file_path(project_id), default={"error": "not_found"})


def update_phase_status(project_id: str, phase: str) -> dict[str, Any]:
    project = get_project(project_id)
    if "error" in project:
        return project
    project.setdefault("project", {})["phase"] = phase
    project["updated_at"] = utc_now_iso()
    write_json(project_file_path(project_id), project)
    return {"project_id": project_id, "phase": phase}


def store_result(project_id: str, result: dict[str, Any]) -> dict[str, Any]:
    result_id = result.get("result_id", "unknown")
    path = results_dir(project_id) / f"{result_id}.json"
    write_json(path, result)
    return {"status": "stored", "path": str(path), "result_id": result_id}


def list_projects() -> dict[str, Any]:
    from mcps.shared.paths import STORAGE_ROOT

    projects_root = STORAGE_ROOT / "projects"
    ids = []
    if projects_root.exists():
        for d in projects_root.iterdir():
            if d.is_dir() and (d / "project.json").exists():
                ids.append(d.name)
    return {"projects": ids}


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="project_create_project")
    def create_project_tool(project_id: str, project_data: dict) -> dict:
        return create_project(project_id, project_data)

    @mcp.tool(name="project_update_project")
    def update_project_tool(project_id: str, updates: dict) -> dict:
        return update_project(project_id, updates)

    @mcp.tool(name="project_get_project")
    def get_project_tool(project_id: str) -> dict:
        return get_project(project_id)

    @mcp.tool(name="project_update_phase_status")
    def update_phase_status_tool(project_id: str, phase: str) -> dict:
        return update_phase_status(project_id, phase)

    @mcp.tool(name="project_store_result")
    def store_result_tool(project_id: str, result: dict) -> dict:
        return store_result(project_id, result)

    @mcp.tool(name="project_list_projects")
    def list_projects_tool() -> dict:
        return list_projects()
