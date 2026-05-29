"""Write tool responses as JSON files in the AI workspace for other tools to consume."""

from __future__ import annotations

from typing import Any

from mcps.shared.json_store import write_json
from mcps.shared.paths import service_output_dir, service_schema_dir
from mcps.shared.time import new_id, utc_now_iso


def format_response(
    service: str,
    tool: str,
    data: dict[str, Any],
    schema_file: str | None = None,
    write_file: bool = True,
) -> dict[str, Any]:
    """
    Wrap tool output with metadata and optionally persist to workspace.

    Output path: {MCP_OUTPUT_ROOT or cwd}/.agentic-recon/outputs/{service}/{tool}_{id}.json
    """
    output_id = new_id("out")
    schema_name = schema_file or f"{tool}.output.schema.json"
    schema_path = service_schema_dir(service) / schema_name
    schema_uri = f"file://{schema_path}" if schema_path.exists() else None

    envelope: dict[str, Any] = {
        "output_id": output_id,
        "service": service,
        "tool": tool,
        "timestamp": utc_now_iso(),
        "schema": schema_uri,
        "schema_file": schema_name,
        "data": data,
    }

    if write_file:
        out_dir = service_output_dir(service)
        out_path = out_dir / f"{tool}_{output_id}.json"
        write_json(out_path, envelope)
        envelope["output_file"] = str(out_path.resolve())
        envelope["output_dir"] = str(out_dir.resolve())

    return envelope
