"""Backward-compatible shim — see mcps/secrets/."""

import mcps.secrets.server as secrets_mcp
from mcps.secrets.server import *  # noqa: F403
