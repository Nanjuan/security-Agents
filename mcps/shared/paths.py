"""Path resolution — MCP folder stays clean; data written to workspace root."""

from __future__ import annotations

import os
from pathlib import Path

# Repo root (security-Agents/) — parent of mcp/
REPO_ROOT = Path(__file__).resolve().parents[2]

# Where Claude/Cursor/your AI workspace runs (defaults to current working directory)
OUTPUT_ROOT = Path(os.environ.get("MCP_OUTPUT_ROOT", os.getcwd()))

# All runtime data under the AI workspace, NOT inside mcp/
DATA_ROOT = Path(os.environ.get("MCP_DATA_ROOT", OUTPUT_ROOT / ".agentic-recon"))

# Legacy alias — points to workspace data dir
STORAGE_ROOT = Path(os.environ.get("STORAGE_ROOT", DATA_ROOT))

# Config defaults to repo; override when running from another project
CONFIG_ROOT = Path(os.environ.get("MCP_CONFIG_ROOT", os.environ.get("CONFIG_ROOT", REPO_ROOT / "config")))

SECRETS_ROOT = STORAGE_ROOT / "secrets"
SCHEMAS_ROOT = REPO_ROOT / "app" / "schemas"


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def project_dir(project_id: str) -> Path:
    return ensure_dir(STORAGE_ROOT / "projects" / project_id)


def project_history_path(project_id: str) -> Path:
    return project_dir(project_id) / "history.jsonl"


def project_file_path(project_id: str) -> Path:
    return project_dir(project_id) / "project.json"


def approvals_path(project_id: str) -> Path:
    return project_dir(project_id) / "approvals.json"


def results_dir(project_id: str) -> Path:
    return ensure_dir(STORAGE_ROOT / "results" / project_id)


def reports_dir(project_id: str) -> Path:
    return ensure_dir(STORAGE_ROOT / "reports" / project_id)


def artifacts_dir(project_id: str, tool: str) -> Path:
    return ensure_dir(STORAGE_ROOT / "artifacts" / project_id / tool)


def service_output_dir(service: str) -> Path:
    """Per-service JSON output directory under workspace .agentic-recon/outputs/."""
    return ensure_dir(STORAGE_ROOT / "outputs" / service)


def service_schema_dir(service: str) -> Path:
    return REPO_ROOT / "mcps" / service / "schemas"
