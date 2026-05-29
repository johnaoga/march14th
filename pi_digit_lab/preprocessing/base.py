"""Base class for preprocessing steps."""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from typing import ClassVar

from pi_digit_lab.models import PiDigitData
from pi_digit_lab.registry import ComponentRegistry

preprocessor_registry: ComponentRegistry[type["BasePreprocessor"]] = ComponentRegistry(
    "preprocessor"
)


@dataclass
class BasePreprocessor(ABC):
    """Implement this class to add a chainable preprocessing step."""

    key: ClassVar[str | None] = None
    label: ClassVar[str] = "Preprocessor"
    description: ClassVar[str] = ""

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if getattr(cls, "key", None):
            preprocessor_registry.register(cls)

    def apply(self, data: PiDigitData) -> PiDigitData:
        raise NotImplementedError
