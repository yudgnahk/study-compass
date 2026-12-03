"""Adapter registry: every sibling module defining SOURCE_ID, EXPECTED, extract() and IDENTITY and/or SCHOLARSHIP is picked up."""

import importlib
import pkgutil
from types import ModuleType

REQUIRED = ("SOURCE_ID", "EXPECTED", "extract")
SUBJECTS = ("IDENTITY", "SCHOLARSHIP")  # a programme, a scholarship, or both


def load_adapters() -> dict[str, ModuleType]:
    found: dict[str, ModuleType] = {}
    for info in pkgutil.iter_modules(__path__):
        module = importlib.import_module(f"{__name__}.{info.name}")
        missing = [name for name in REQUIRED if not hasattr(module, name)]
        if missing or not any(hasattr(module, name) for name in SUBJECTS):
            raise ImportError(f"adapter {info.name} lacks {missing or SUBJECTS}")
        if module.SOURCE_ID in found:
            raise ImportError(f"duplicate adapter for {module.SOURCE_ID}")
        found[module.SOURCE_ID] = module
    return dict(sorted(found.items()))
