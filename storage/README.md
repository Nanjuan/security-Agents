# Storage (`storage/`)

**Legacy development data** from early runs when `STORAGE_ROOT` pointed at `./storage`.

## Current behavior

By default, runtime data is written to your **AI workspace**, not this folder:

```
{MCP_OUTPUT_ROOT}/.agentic-recon/
├── outputs/
├── artifacts/
├── projects/
├── results/
└── reports/
```

Set explicitly:

```bash
export MCP_OUTPUT_ROOT="$(pwd)"
```

## This folder

Contains sample output from the `tech_org` smoke test (`projects/`, `results/`, `reports/`). Safe to delete or gitignore for local dev.

To force data back into `./storage`:

```bash
export STORAGE_ROOT="./storage"
export MCP_OUTPUT_ROOT=""   # unset or use STORAGE_ROOT override
```

## Git

`.agentic-recon/` is gitignored. This `storage/` folder may contain committed sample artifacts — prefer not adding new runtime data here.
