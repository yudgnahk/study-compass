"""Adapter registry: every sibling module defining SOURCE_ID, IDENTITY and extract() is picked up."""

import importlib
import pkgutil
from types import ModuleType

REQUIRED = ("SOURCE_ID", "IDENTITY", "EXPECTED", "extract")


def load_adapters() -> dict[str, ModuleType]:
    found: dict[str, ModuleType] = {}
    for info in pkgutil.iter_modules(__path__):
        module = importlib.import_module(f"{__name__}.{info.name}")
        missing = [name for name in REQUIRED if not hasattr(module, name)]
        if missing:
            raise ImportError(f"adapter {info.name} lacks {missing}")
        if module.SOURCE_ID in found:
            raise ImportError(f"duplicate adapter for {module.SOURCE_ID}")
        found[module.SOURCE_ID] = module
    return dict(sorted(found.items()))
