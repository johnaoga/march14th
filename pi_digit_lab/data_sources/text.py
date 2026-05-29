"""Plain text pi digit loader."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pi_digit_lab.data_sources.base import BaseDataLoader
from pi_digit_lab.models import PiDigitData


@dataclass
class TextPiLoader(BaseDataLoader):
    key: ClassVar[str] = "text"
    label: ClassVar[str] = "Plain text"
    description: ClassVar[str] = "Loads pi digits from text, keeping only numeric characters."
    extensions: ClassVar[tuple[str, ...]] = ("txt", "csv", "dat")

    def load_text(self, text: str, *, source: str = "text input") -> PiDigitData:
        digits = "".join(character for character in text if character.isdigit())
        return PiDigitData(
            source=source,
            raw_text=text,
            digits=digits,
            metadata={
                "loader": self.key,
                "raw_characters": len(text),
                "digit_characters": len(digits),
            },
        )
