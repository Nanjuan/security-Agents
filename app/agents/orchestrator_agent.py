"""Orchestrator agent — thin wrapper for orchestrator entrypoints."""

from __future__ import annotations

from app.orchestrator import run_workflow


def start(project_request: dict, auto_approve: bool = False) -> dict:
    return run_workflow(project_request, auto_approve=auto_approve)
