"""VM Executor MCP — Docker-only command execution."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from mcps.shared.output import format_response
from mcps.shared.paths import STORAGE_ROOT
from mcps.shared.docker_runner import CommandValidationError, get_docker_runner


def run_container_command(command: str) -> dict[str, Any]:
    try:
        result = get_docker_runner().run(command)
        return {
            "exit_code": result.exit_code,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "command": result.command,
            "simulated": result.simulated,
        }
    except CommandValidationError as exc:
        return {"exit_code": 1, "error": str(exc), "command": command}


def check_tool_installed(tool: str) -> dict[str, Any]:
    result = get_docker_runner().check_tool_installed(tool)
    return result


def read_artifact(path: str) -> dict[str, Any]:
    full = Path(path)
    if not full.is_absolute():
        full = STORAGE_ROOT / path.replace("storage/", "")
    if not full.exists():
        return {"status": "not_found", "path": str(full)}
    return {"status": "ok", "path": str(full), "content": full.read_text(errors="replace")[:10000]}


def write_artifact(path: str, content: str) -> dict[str, Any]:
    full = Path(path)
    if not full.is_absolute():
        full = STORAGE_ROOT / path.replace("storage/", "")
    full.parent.mkdir(parents=True, exist_ok=True)
    full.write_text(content)
    return {"status": "written", "path": str(full)}


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="vm_executor_run_container_command")
    def run_container_command_tool(command: str) -> dict:
        """Run an allowlisted command inside the tool-runner Docker container."""
        result = run_container_command(command)
        return format_response("vm_executor", "run_container_command", result)

    @mcp.tool(name="vm_executor_check_tool_installed")
    def check_tool_installed_tool(tool: str) -> dict:
        return check_tool_installed(tool)

    @mcp.tool(name="vm_executor_read_artifact")
    def read_artifact_tool(path: str) -> dict:
        return read_artifact(path)

    @mcp.tool(name="vm_executor_write_artifact")
    def write_artifact_tool(path: str, content: str) -> dict:
        return write_artifact(path, content)
