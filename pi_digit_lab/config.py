"""Small helpers for dataclass-based component configuration."""

from __future__ import annotations

from dataclasses import MISSING, fields, is_dataclass
from typing import Any, get_args, get_origin


def dataclass_config_defaults(component_cls: type) -> dict[str, Any]:
    """Return default init values for a dataclass component."""
    if not is_dataclass(component_cls):
        return {}

    config: dict[str, Any] = {}
    for field in fields(component_cls):
        if not field.init:
            continue
        if field.default is not MISSING:
            config[field.name] = field.default
        elif field.default_factory is not MISSING:  # type: ignore[attr-defined]
            config[field.name] = field.default_factory()  # type: ignore[misc]
    return config


def field_type_name(annotation: Any) -> str:
    """Normalize simple Optional/Union annotations for UI widgets."""
    origin = get_origin(annotation)
    if origin is None:
        return getattr(annotation, "__name__", str(annotation))

    args = [arg for arg in get_args(annotation) if arg is not type(None)]
    if len(args) == 1:
        return field_type_name(args[0])
    return str(annotation)
