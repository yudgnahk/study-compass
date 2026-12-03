"""Writes JSON Schemas for all models to schemas/*.schema.json."""

import json
from pathlib import Path

from models import MODELS

SCHEMAS_DIR = Path(__file__).resolve().parent.parent / "schemas"


def render(name: str) -> str:
    return json.dumps(MODELS[name].model_json_schema(), indent=2, sort_keys=True) + "\n"


def main() -> None:
    SCHEMAS_DIR.mkdir(exist_ok=True)
    for name in MODELS:
        (SCHEMAS_DIR / f"{name}.schema.json").write_text(render(name))


if __name__ == "__main__":
    main()
