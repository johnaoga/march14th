"""Data loading extension point."""

from pi_digit_lab.data_sources.base import BaseDataLoader, data_loader_registry

__all__ = ["BaseDataLoader", "data_loader_registry"]
