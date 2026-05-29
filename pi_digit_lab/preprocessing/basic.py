"""Built-in preprocessing steps."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from pi_digit_lab.models import PiDigitData
from pi_digit_lab.preprocessing.base import BasePreprocessor


@dataclass
class DigitsOnlyPreprocessor(BasePreprocessor):
    key: ClassVar[str] = "digits_only"
    label: ClassVar[str] = "Digits only"
    description: ClassVar[str] = "Removes anything that is not a digit."

    def apply(self, data: PiDigitData) -> PiDigitData:
        digits = "".join(character for character in data.raw_text if character.isdigit())
        return data.with_digits(digits, metadata={"digits_only": True})


@dataclass
class DropLeadingIntegerPreprocessor(BasePreprocessor):
    key: ClassVar[str] = "drop_leading_integer"
    label: ClassVar[str] = "Drop leading 3"
    description: ClassVar[str] = "Removes the leading integer digit when data starts with 3."

    def apply(self, data: PiDigitData) -> PiDigitData:
        digits = data.digits[1:] if data.digits.startswith("3") else data.digits
        return data.with_digits(digits, metadata={"leading_integer_removed": True})


@dataclass
class LimitDigitsPreprocessor(BasePreprocessor):
    key: ClassVar[str] = "limit_digits"
    label: ClassVar[str] = "Limit digits"
    description: ClassVar[str] = "Keeps at most the first max_digits digits."

    max_digits: int = 1000

    def apply(self, data: PiDigitData) -> PiDigitData:
        limit = max(0, int(self.max_digits))
        return data.with_digits(
            data.digits[:limit],
            metadata={"max_digits": limit, "truncated": data.length > limit},
        )


@dataclass
class WindowDigitsPreprocessor(BasePreprocessor):
    key: ClassVar[str] = "window_digits"
    label: ClassVar[str] = "Window digits"
    description: ClassVar[str] = "Keeps a contiguous digit window."

    start: int = 0
    length: int = 1000

    def apply(self, data: PiDigitData) -> PiDigitData:
        start = max(0, int(self.start))
        end = start + max(0, int(self.length))
        return data.with_digits(
            data.digits[start:end],
            metadata={"window_start": start, "window_end": end},
        )
