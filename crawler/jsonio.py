"""Deterministic JSON output: 2-space indent, sorted keys, trailing newline, integral floats as ints."""

import json
from pathlib import Path
from typing import Any


def canon(value: Any) -> Any:
    if isinstance(value, float) and value == int(value):
        return int(value)
    if isinstance(value, dict):
        return {k: canon(v) for k, v in value.items()}
    if isinstance(value, list):
        return [canon(v) for v in value]
    return value


def dumps(value: Any) -> str:
    return json.dumps(canon(value), indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def write(path: Path, value: Any) -> None:
    path.write_text(dumps(value))
