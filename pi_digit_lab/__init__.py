"""Extensible tools for exploring pi digits."""

from pi_digit_lab.discovery import ensure_components_loaded
from pi_digit_lab.explorer import PiDigitExplorer

ensure_components_loaded()

__all__ = ["PiDigitExplorer", "ensure_components_loaded"]
