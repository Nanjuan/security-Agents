"""VM executor and docker runner tests."""

import os

import pytest

from app.mcp_servers import vm_executor_mcp
from app.utils.docker_runner import CommandValidationError, build_command_from_template, validate_command


def test_validate_command_allowed():
    validate_command("nmap -sV 192.168.1.10")


def test_validate_command_blocked_sudo():
    with pytest.raises(CommandValidationError):
        validate_command("sudo nmap 192.168.1.10")


def test_validate_command_blocked_binary():
    with pytest.raises(CommandValidationError):
        validate_command("masscan 192.168.1.0/24")


def test_build_command_from_template():
    cmd = build_command_from_template(
        "nmap -oX /artifacts/{project_id}/nmap/{target}.xml {target}",
        project_id="tech_org",
        target="192.168.1.10",
    )
    assert "tech_org" in cmd
    assert "192.168.1.10" in cmd


def test_run_container_command_simulated(monkeypatch):
    monkeypatch.setenv("DOCKER_RUNNER_SIMULATE", "true")
    from app.utils import docker_runner

    docker_runner._default_runner = None
    result = vm_executor_mcp.run_container_command("dig +short example.com")
    assert result["exit_code"] == 0
    assert "simulated" in result.get("stdout", "").lower() or result.get("simulated")


def test_check_tool_installed_simulated(monkeypatch):
    monkeypatch.setenv("DOCKER_RUNNER_SIMULATE", "true")
    from app.utils import docker_runner

    docker_runner._default_runner = None
    result = vm_executor_mcp.check_tool_installed("nmap")
    assert "installed" in result
