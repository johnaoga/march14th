"""Base class for pi digit data loaders."""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

from pi_digit_lab.models import PiDigitData
from pi_digit_lab.registry import ComponentRegistry

data_loader_registry: ComponentRegistry[type["BaseDataLoader"]] = ComponentRegistry(
    "data loader"
)


@dataclass
class BaseDataLoader(ABC):
    """Implement this class to support another data format."""

    key: ClassVar[str | None] = None
    label: ClassVar[str] = "Data loader"
    description: ClassVar[str] = ""
    extensions: ClassVar[tuple[str, ...]] = ()

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if getattr(cls, "key", None):
            data_loader_registry.register(cls)

    @classmethod
    def supports_path(cls, path: str | Path) -> bool:
        suffix = Path(path).suffix.lower().lstrip(".")
        return not cls.extensions or suffix in cls.extensions

    def load_path(self, path: str | Path) -> PiDigitData:
        text = Path(path).read_text(encoding="utf-8")
        return self.load_text(text, source=str(path))

    def load_text(self, text: str, *, source: str = "text input") -> PiDigitData:
        raise NotImplementedError
