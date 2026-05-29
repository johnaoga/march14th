"""Base class for output visualizers."""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from typing import ClassVar

from pi_digit_lab.models import MethodResult
from pi_digit_lab.registry import ComponentRegistry

visualizer_registry: ComponentRegistry[type["BaseVisualizer"]] = ComponentRegistry(
    "visualizer"
)


@dataclass
class BaseVisualizer(ABC):
    """Implement this class to render a MethodResult in Streamlit."""

    key: ClassVar[str | None] = None
    label: ClassVar[str] = "Visualizer"
    description: ClassVar[str] = ""

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if getattr(cls, "key", None):
            visualizer_registry.register(cls)

    @classmethod
    def supports(cls, result: MethodResult) -> bool:
        return bool(cls.key and cls.key in result.visualizations)

    def render(self, result: MethodResult, st_module: object) -> None:
        raise NotImplementedError
