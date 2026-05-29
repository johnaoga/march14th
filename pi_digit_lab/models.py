"""Core dataclasses passed between loaders, preprocessors, methods, and views."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class PiDigitData:
    """Container for raw and normalized pi digit data."""

    source: str
    raw_text: str
    digits: str
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def length(self) -> int:
        return len(self.digits)

    def with_digits(
        self,
        digits: str,
        *,
        source: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> "PiDigitData":
        merged = dict(self.metadata)
        if metadata:
            merged.update(metadata)
        return PiDigitData(
            source=source or self.source,
            raw_text=self.raw_text,
            digits=digits,
            metadata=merged,
        )


@dataclass(slots=True)
class PreprocessReport:
    """One preprocessing step result plus lightweight audit metadata."""

    step_key: str
    step_label: str
    before_length: int
    after_length: int
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class MethodResult:
    """Structured result from an analysis method."""

    method_key: str
    title: str
    summary: str = ""
    metrics: dict[str, Any] = field(default_factory=dict)
    tables: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    series: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    matrices: dict[str, list[dict[str, Any]]] = field(default_factory=dict)
    visualizations: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
