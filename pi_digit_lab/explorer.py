"""High-level managers that compose loading, preprocessing, methods, and output."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

from pi_digit_lab.config import dataclass_config_defaults
from pi_digit_lab.data_sources.base import BaseDataLoader, data_loader_registry
from pi_digit_lab.discovery import ensure_components_loaded
from pi_digit_lab.methods.base import BaseMethod, method_registry
from pi_digit_lab.models import MethodResult, PiDigitData, PreprocessReport
from pi_digit_lab.preprocessing.base import BasePreprocessor, preprocessor_registry
from pi_digit_lab.visualization.base import BaseVisualizer, visualizer_registry


@dataclass
class DataManager:
    """Loads pi data from registered formats."""

    def available(self) -> dict[str, type[BaseDataLoader]]:
        ensure_components_loaded()
        return data_loader_registry.all()

    def create(self, key: str, **config: Any) -> BaseDataLoader:
        loader_cls = data_loader_registry.get(key)
        return loader_cls(**config)

    def guess_loader_key(self, path: str | Path) -> str:
        for key, loader_cls in self.available().items():
            if loader_cls.supports_path(path):
                return key
        return next(iter(self.available()))

    def load_path(self, path: str | Path, loader_key: str | None = None, **config: Any) -> PiDigitData:
        key = loader_key or self.guess_loader_key(path)
        return self.create(key, **config).load_path(path)

    def load_text(self, text: str, loader_key: str = "text", **config: Any) -> PiDigitData:
        return self.create(loader_key, **config).load_text(text)


@dataclass
class PreprocessingManager:
    """Builds and applies preprocessing cascades."""

    reports: list[PreprocessReport] = field(default_factory=list)

    def available(self) -> dict[str, type[BasePreprocessor]]:
        ensure_components_loaded()
        return preprocessor_registry.all()

    def create(self, key: str, **config: Any) -> BasePreprocessor:
        preprocessor_cls = preprocessor_registry.get(key)
        defaults = dataclass_config_defaults(preprocessor_cls)
        defaults.update(config)
        return preprocessor_cls(**defaults)

    def apply(
        self,
        data: PiDigitData,
        steps: Sequence[str | BasePreprocessor | tuple[str, dict[str, Any]]],
    ) -> PiDigitData:
        self.reports.clear()
        current = data
        for step in steps:
            preprocessor = self._coerce(step)
            before = current.length
            current = preprocessor.apply(current)
            self.reports.append(
                PreprocessReport(
                    step_key=preprocessor.key or preprocessor.__class__.__name__,
                    step_label=preprocessor.label,
                    before_length=before,
                    after_length=current.length,
                )
            )
        return current

    def _coerce(self, step: str | BasePreprocessor | tuple[str, dict[str, Any]]) -> BasePreprocessor:
        if isinstance(step, BasePreprocessor):
            return step
        if isinstance(step, tuple):
            key, config = step
            return self.create(key, **config)
        return self.create(step)


@dataclass
class MethodManager:
    """Runs registered methods."""

    def available(self) -> dict[str, type[BaseMethod]]:
        ensure_components_loaded()
        return method_registry.all()

    def create(self, key: str, **config: Any) -> BaseMethod:
        method_cls = method_registry.get(key)
        defaults = dataclass_config_defaults(method_cls)
        defaults.update(config)
        return method_cls(**defaults)

    def run(self, key: str, data: PiDigitData, **config: Any) -> MethodResult:
        return self.create(key, **config).run(data)


@dataclass
class VisualizationManager:
    """Finds compatible visualizers for a method result."""

    def available(self) -> dict[str, type[BaseVisualizer]]:
        ensure_components_loaded()
        return visualizer_registry.all()

    def compatible(self, result: MethodResult) -> dict[str, type[BaseVisualizer]]:
        return {
            key: visualizer_cls
            for key, visualizer_cls in self.available().items()
            if visualizer_cls.supports(result)
        }

    def create(self, key: str, **config: Any) -> BaseVisualizer:
        visualizer_cls = visualizer_registry.get(key)
        return visualizer_cls(**config)


@dataclass
class PiDigitExplorer:
    """Facade for programmatic use and for the Streamlit app."""

    data: DataManager = field(default_factory=DataManager)
    preprocessing: PreprocessingManager = field(default_factory=PreprocessingManager)
    methods: MethodManager = field(default_factory=MethodManager)
    visualization: VisualizationManager = field(default_factory=VisualizationManager)
