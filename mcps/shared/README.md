# Shared MCP utilities (`mcps/shared/`)

Common code used by all MCP services. Not runnable standalone.

## Modules

| Module | Purpose |
|--------|---------|
| `paths.py` | `MCP_OUTPUT_ROOT`, `DATA_ROOT`, `.agentic-recon/` directory layout |
| `output.py` | `format_response()` — JSON envelope + write `output_file` |
| `json_store.py` | Atomic JSON read/write, JSONL append |
| `docker_runner.py` | Allowlisted command execution in tool-runner container |
| `tool_helpers.py` | Scope/policy/approval gates + profile execution |
| `validation.py` | JSON Schema validation |
| `runner.py` | `run_stdio()` helper for `python -m mcps.<service>` |

## Output paths

With `MCP_OUTPUT_ROOT=/your/workspace`:

```
/your/workspace/.agentic-recon/outputs/{service}/{tool}_{output_id}.json
```

Import in services:

```python
from mcps.shared.output import format_response
from mcps.shared.paths import STORAGE_ROOT, CONFIG_ROOT
```
