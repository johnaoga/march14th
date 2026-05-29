"""Built-in Streamlit visualizers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, ClassVar

from pi_digit_lab.models import MethodResult
from pi_digit_lab.visualization.base import BaseVisualizer


def _pd() -> Any:
    import pandas as pd

    return pd


def _first_mapping(mapping: dict[str, list[dict[str, Any]]]) -> tuple[str, list[dict[str, Any]]] | None:
    return next(iter(mapping.items()), None)


def _first_present(columns: list[str], candidates: tuple[str, ...], fallback_index: int) -> str:
    for candidate in candidates:
        if candidate in columns:
            return candidate
    return columns[min(fallback_index, len(columns) - 1)]


@dataclass
class MetricsVisualizer(BaseVisualizer):
    key: ClassVar[str] = "metrics"
    label: ClassVar[str] = "Metrics"
    description: ClassVar[str] = "Renders scalar metrics."

    def render(self, result: MethodResult, st_module: object) -> None:
        if not result.metrics:
            st_module.info("No metrics for this method.")
            return
        columns = st_module.columns(min(4, max(1, len(result.metrics))))
        for index, (name, value) in enumerate(result.metrics.items()):
            columns[index % len(columns)].metric(name.replace("_", " ").title(), value)


@dataclass
class TableVisualizer(BaseVisualizer):
    key: ClassVar[str] = "table"
    label: ClassVar[str] = "Table"
    description: ClassVar[str] = "Renders result tables."

    def render(self, result: MethodResult, st_module: object) -> None:
        pd = _pd()
        for title, rows in result.tables.items():
            st_module.subheader(title)
            st_module.dataframe(pd.DataFrame(rows), use_container_width=True)


@dataclass
class BarChartVisualizer(BaseVisualizer):
    key: ClassVar[str] = "bar_chart"
    label: ClassVar[str] = "Bar chart"
    description: ClassVar[str] = "Renders the first available series as a bar chart."

    def render(self, result: MethodResult, st_module: object) -> None:
        item = _first_mapping(result.series)
        if not item:
            st_module.info("No series available for a bar chart.")
            return
        pd = _pd()
        title, rows = item
        frame = pd.DataFrame(rows)
        st_module.subheader(title)
        if frame.shape[1] >= 2:
            columns = list(frame.columns)
            x_column = _first_present(columns, ("digit", "ngram", "start", "position"), 0)
            y_column = _first_present(columns, ("count", "length", "frequency", "balance"), 1)
            st_module.bar_chart(frame, x=x_column, y=y_column)
        else:
            st_module.dataframe(frame, use_container_width=True)


@dataclass
class LineChartVisualizer(BaseVisualizer):
    key: ClassVar[str] = "line_chart"
    label: ClassVar[str] = "Line chart"
    description: ClassVar[str] = "Renders the first available series as a line chart."

    def render(self, result: MethodResult, st_module: object) -> None:
        item = _first_mapping(result.series)
        if not item:
            st_module.info("No series available for a line chart.")
            return
        pd = _pd()
        title, rows = item
        frame = pd.DataFrame(rows)
        st_module.subheader(title)
        if frame.shape[1] >= 2:
            columns = list(frame.columns)
            x_column = _first_present(columns, ("position", "start"), 0)
            y_column = _first_present(columns, ("balance", "count", "length", "frequency"), 1)
            st_module.line_chart(frame, x=x_column, y=y_column)
        else:
            st_module.dataframe(frame, use_container_width=True)


@dataclass
class HeatmapVisualizer(BaseVisualizer):
    key: ClassVar[str] = "heatmap"
    label: ClassVar[str] = "Heatmap"
    description: ClassVar[str] = "Renders a numeric matrix with a color gradient."

    def render(self, result: MethodResult, st_module: object) -> None:
        item = _first_mapping(result.matrices)
        if not item:
            st_module.info("No matrix available for a heatmap.")
            return
        pd = _pd()
        title, rows = item
        frame = pd.DataFrame(rows).set_index("from")
        st_module.subheader(title)
        st_module.dataframe(frame.style.background_gradient(axis=None), use_container_width=True)
