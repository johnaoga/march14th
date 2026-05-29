"""Component discovery for built-ins and installed extension packages."""

from __future__ import annotations

from importlib import import_module
from importlib.metadata import entry_points
from types import ModuleType
from typing import Iterable

_LOADED = False

BUILTIN_MODULES = (
    "pi_digit_lab.data_sources.text",
    "pi_digit_lab.preprocessing.basic",
    "pi_digit_lab.methods.statistics",
    "pi_digit_lab.visualization.builtin",
)

ENTRY_POINT_GROUPS = (
    "pi_digit_lab.data_loaders",
    "pi_digit_lab.preprocessors",
    "pi_digit_lab.methods",
    "pi_digit_lab.visualizers",
)


def ensure_components_loaded() -> None:
    """Import built-ins and installed entry points once."""
    global _LOADED
    if _LOADED:
        return

    for module_name in BUILTIN_MODULES:
        import_module(module_name)

    for group in ENTRY_POINT_GROUPS:
        for entry_point in _iter_entry_points(group):
            loaded = entry_point.load()
            if isinstance(loaded, ModuleType):
                continue
            # Loading a class is enough because subclasses auto-register on import.

    _LOADED = True


def _iter_entry_points(group: str) -> Iterable[object]:
    discovered = entry_points()
    if hasattr(discovered, "select"):
        return discovered.select(group=group)
    return discovered.get(group, [])
