"""Simple typed registry used by all extension points."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Generic, Iterable, TypeVar

T = TypeVar("T", bound=type)


@dataclass
class ComponentRegistry(Generic[T]):
    group: str
    _items: dict[str, T] = field(default_factory=dict)

    def register(self, component_cls: T) -> T:
        key = getattr(component_cls, "key", None)
        if not key:
            raise ValueError(f"{component_cls.__name__} must define a non-empty key")
        if key in self._items and self._items[key] is not component_cls:
            raise ValueError(f"Duplicate {self.group} key: {key}")
        self._items[key] = component_cls
        return component_cls

    def get(self, key: str) -> T:
        try:
            return self._items[key]
        except KeyError as exc:
            available = ", ".join(self._items) or "none"
            raise KeyError(f"Unknown {self.group} '{key}'. Available: {available}") from exc

    def all(self) -> dict[str, T]:
        return dict(self._items)

    def keys(self) -> Iterable[str]:
        return self._items.keys()
