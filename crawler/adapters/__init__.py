"""Adapter registry: sibling modules defining SOURCE_ID with EXPECTED, extract() and IDENTITY and/or SCHOLARSHIP, or with PROGRAMMES and/or SCHOLARSHIPS."""

import importlib
import pkgutil
from types import ModuleType

REQUIRED = ("SOURCE_ID", "EXPECTED", "extract")
SUBJECTS = ("IDENTITY", "SCHOLARSHIP")  # a programme, a scholarship, or both
LISTS = ("PROGRAMMES", "SCHOLARSHIPS")  # one source, many rows


def _register(found: dict[str, ModuleType], module: ModuleType) -> None:
    if module.SOURCE_ID in found:
        raise ImportError(f"duplicate adapter for {module.SOURCE_ID}")
    found[module.SOURCE_ID] = module


def _check_lists(name: str, module: ModuleType) -> None:
    clash = [n for n in ("EXPECTED", "extract", *SUBJECTS) if hasattr(module, n)]
    ids = [e.identity.id for n in LISTS for e in getattr(module, n, [])]
    if not hasattr(module, "SOURCE_ID") or clash or not ids or len(ids) != len(set(ids)):
        raise ImportError(f"adapter {name}: {'/'.join(LISTS)} need SOURCE_ID, unique ids, and none of {clash or SUBJECTS}")


def load_adapters() -> dict[str, ModuleType]:
    found: dict[str, ModuleType] = {}
    for info in pkgutil.iter_modules(__path__):
        module = importlib.import_module(f"{__name__}.{info.name}")
        if any(hasattr(module, n) for n in LISTS):
            _check_lists(info.name, module)
            _register(found, module)
            continue
        missing = [name for name in REQUIRED if not hasattr(module, name)]
        if missing or not any(hasattr(module, name) for name in SUBJECTS):
            raise ImportError(f"adapter {info.name} lacks {missing or SUBJECTS}")
        _register(found, module)
    return dict(sorted(found.items()))
