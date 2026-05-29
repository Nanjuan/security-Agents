"""Application settings — re-exports from mcps.shared.paths."""

from mcps.shared.paths import (  # noqa: F401
    CONFIG_ROOT,
    DATA_ROOT,
    OUTPUT_ROOT,
    REPO_ROOT,
    SCHEMAS_ROOT,
    SECRETS_ROOT,
    STORAGE_ROOT,
    approvals_path,
    artifacts_dir,
    ensure_dir,
    project_dir,
    project_file_path,
    project_history_path,
    reports_dir,
    results_dir,
    service_output_dir,
    service_schema_dir,
)

ROOT_DIR = REPO_ROOT
