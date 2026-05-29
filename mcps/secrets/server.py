"""Secrets MCP — secure secret storage with reference-only logging."""

from __future__ import annotations

import os
from typing import Any

from mcp.server.fastmcp import FastMCP

from mcps.shared.paths import SECRETS_ROOT, ensure_dir
from mcps.shared.json_store import read_json, write_json

ORCHESTRATOR_ONLY = {"orchestrator_agent"}


def _secret_path(ref: str) -> Any:
    """Map secret://namespace/key to filesystem path."""
    if not ref.startswith("secret://"):
        raise ValueError("Invalid secret reference format")
    parts = ref.replace("secret://", "").split("/")
    return ensure_dir(SECRETS_ROOT / parts[0]) / f"{parts[-1]}.json"


def set_secret(ref: str, value: str, actor: str = "orchestrator_agent") -> dict[str, Any]:
    if actor not in ORCHESTRATOR_ONLY:
        return {"status": "denied", "reason": "Only orchestrator_agent may set secrets"}
    path = _secret_path(ref)
    write_json(path, {"ref": ref, "value": value})
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return {"status": "stored", "ref": ref}


def get_secret_reference(ref: str) -> dict[str, Any]:
    path = _secret_path(ref)
    return {"ref": ref, "exists": path.exists()}


def read_secret(ref: str, actor: str = "orchestrator_agent") -> dict[str, Any]:
    if actor not in ORCHESTRATOR_ONLY:
        return {"status": "denied", "reason": "Only orchestrator_agent may read secrets"}
    path = _secret_path(ref)
    if not path.exists():
        return {"status": "not_found", "ref": ref}
    data = read_json(path, default={})
    return {"status": "ok", "ref": ref, "value": data.get("value", "")}


def delete_secret(ref: str, actor: str = "orchestrator_agent") -> dict[str, Any]:
    if actor not in ORCHESTRATOR_ONLY:
        return {"status": "denied", "reason": "Only orchestrator_agent may delete secrets"}
    path = _secret_path(ref)
    if path.exists():
        path.unlink()
    return {"status": "deleted", "ref": ref}


def list_secret_references() -> dict[str, Any]:
    refs: list[str] = []
    if SECRETS_ROOT.exists():
        for ns_dir in SECRETS_ROOT.iterdir():
            if ns_dir.is_dir():
                for f in ns_dir.glob("*.json"):
                    data = read_json(f, default={})
                    refs.append(data.get("ref", f"secret://{ns_dir.name}/{f.stem}"))
    return {"references": refs}


def register(mcp: FastMCP) -> None:
    @mcp.tool(name="secrets_set_secret")
    def set_secret_tool(ref: str, value: str, actor: str = "orchestrator_agent") -> dict:
        """Store a secret value; only orchestrator_agent may call this."""
        return set_secret(ref, value, actor)

    @mcp.tool(name="secrets_get_secret_reference")
    def get_secret_reference_tool(ref: str) -> dict:
        """Check whether a secret reference exists."""
        return get_secret_reference(ref)

    @mcp.tool(name="secrets_read_secret")
    def read_secret_tool(ref: str, actor: str = "orchestrator_agent") -> dict:
        """Read secret value; only orchestrator_agent may call this."""
        return read_secret(ref, actor)

    @mcp.tool(name="secrets_delete_secret")
    def delete_secret_tool(ref: str, actor: str = "orchestrator_agent") -> dict:
        """Delete a stored secret."""
        return delete_secret(ref, actor)

    @mcp.tool(name="secrets_list_secret_references")
    def list_secret_references_tool() -> dict:
        """List all secret references (not values)."""
        return list_secret_references()
