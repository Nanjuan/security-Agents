"""JSON Schema validation wrapper."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema
from jsonschema import Draft202012Validator

from mcps.shared.paths import REPO_ROOT, service_schema_dir

_validators: dict[str, Draft202012Validator] = {}


def _schema_path(schema_name: str, service: str | None = None) -> Path:
    if service:
        local = service_schema_dir(service) / schema_name
        if local.exists():
            return local
    return REPO_ROOT / "app" / "schemas" / schema_name


def _get_validator(schema_name: str, service: str | None = None) -> Draft202012Validator:
    key = f"{service}:{schema_name}" if service else schema_name
    if key not in _validators:
        path = _schema_path(schema_name, service)
        with path.open("r", encoding="utf-8") as f:
            schema = json.load(f)
        _validators[key] = Draft202012Validator(schema)
    return _validators[key]


def validate_data(schema_name: str, data: Any, service: str | None = None) -> None:
    _get_validator(schema_name, service).validate(data)


def is_valid(schema_name: str, data: Any, service: str | None = None) -> bool:
    try:
        validate_data(schema_name, data)
        return True
    except jsonschema.ValidationError:
        return False
