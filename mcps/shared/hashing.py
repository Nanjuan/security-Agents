"""Hashing utilities for run history."""

from __future__ import annotations

import hashlib
import json
from typing import Any


def sha256_data(data: Any) -> str:
    if isinstance(data, (dict, list)):
        payload = json.dumps(data, sort_keys=True, default=str)
    else:
        payload = str(data)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"
