"""Base class for analysis methods."""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from typing import ClassVar

from pi_digit_lab.models import MethodResult, PiDigitData
from pi_digit_lab.registry import ComponentRegistry

method_registry: ComponentRegistry[type["BaseMethod"]] = ComponentRegistry("method")


@dataclass
class BaseMethod(ABC):
    """Implement this class to add a pi analysis method."""

    key: ClassVar[str | None] = None
    label: ClassVar[str] = "Method"
    description: ClassVar[str] = ""

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if getattr(cls, "key", None):
            method_registry.register(cls)

    def run(self, data: PiDigitData) -> MethodResult:
        raise NotImplementedError
