"""Built-in statistical methods for pi digits."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import pairwise
from math import isfinite
from typing import ClassVar

from pi_digit_lab.methods.base import BaseMethod
from pi_digit_lab.models import MethodResult, PiDigitData


@dataclass
class DigitFrequencyMethod(BaseMethod):
    key: ClassVar[str] = "digit_frequency"
    label: ClassVar[str] = "Digit frequency"
    description: ClassVar[str] = "Counts the frequency of each digit and compares it with uniformity."

    def run(self, data: PiDigitData) -> MethodResult:
        counts = Counter(data.digits)
        total = data.length
        expected = total / 10 if total else 0
        chi_square = (
            sum(((counts[str(digit)] - expected) ** 2) / expected for digit in range(10))
            if expected
            else 0.0
        )
        rows = [
            {
                "digit": str(digit),
                "count": counts[str(digit)],
                "frequency": counts[str(digit)] / total if total else 0.0,
                "expected": expected,
            }
            for digit in range(10)
        ]
        return MethodResult(
            method_key=self.key,
            title="Digit frequency",
            summary="Distribution of individual decimal digits.",
            metrics={"digits": total, "chi_square_vs_uniform": round(chi_square, 4)},
            tables={"Digit counts": rows},
            series={"Digit counts": rows},
            visualizations=["metrics", "table", "bar_chart"],
        )


@dataclass
class NGramFrequencyMethod(BaseMethod):
    key: ClassVar[str] = "ngram_frequency"
    label: ClassVar[str] = "N-gram frequency"
    description: ClassVar[str] = "Counts repeated digit sequences of length n."

    n: int = 2
    top_n: int = 25

    def run(self, data: PiDigitData) -> MethodResult:
        n = max(1, int(self.n))
        top_n = max(1, int(self.top_n))
        grams = [data.digits[index : index + n] for index in range(max(0, data.length - n + 1))]
        counts = Counter(grams)
        rows = [
            {"ngram": gram, "count": count, "frequency": count / len(grams) if grams else 0.0}
            for gram, count in counts.most_common(top_n)
        ]
        return MethodResult(
            method_key=self.key,
            title=f"Top {n}-gram frequencies",
            summary=f"Most common contiguous digit sequences of length {n}.",
            metrics={"n": n, "windows": len(grams), "unique_ngrams": len(counts)},
            tables={"Top n-grams": rows},
            series={"Top n-grams": rows},
            visualizations=["metrics", "table", "bar_chart"],
        )


@dataclass
class RunningDigitBalanceMethod(BaseMethod):
    key: ClassVar[str] = "running_digit_balance"
    label: ClassVar[str] = "Running digit balance"
    description: ClassVar[str] = "Tracks cumulative observed minus expected counts for one digit."

    digit: str = "0"
    stride: int = 100

    def run(self, data: PiDigitData) -> MethodResult:
        digit = str(self.digit)[:1] if str(self.digit)[:1].isdigit() else "0"
        stride = max(1, int(self.stride))
        observed = 0
        rows = []
        for index, character in enumerate(data.digits, start=1):
            if character == digit:
                observed += 1
            if index % stride == 0 or index == data.length:
                expected = index / 10
                rows.append(
                    {
                        "position": index,
                        "balance": observed - expected,
                        "observed": observed,
                        "expected": expected,
                    }
                )
        return MethodResult(
            method_key=self.key,
            title=f"Running balance for digit {digit}",
            summary="Cumulative deviation from the count expected under a uniform digit model.",
            metrics={"digit": digit, "stride": stride, "points": len(rows)},
            tables={"Running balance": rows},
            series={"Running balance": rows},
            visualizations=["metrics", "table", "line_chart"],
        )


@dataclass
class TransitionMatrixMethod(BaseMethod):
    key: ClassVar[str] = "transition_matrix"
    label: ClassVar[str] = "Transition matrix"
    description: ClassVar[str] = "Counts transitions from one digit to the next."

    normalize: bool = False

    def run(self, data: PiDigitData) -> MethodResult:
        counts: dict[str, Counter[str]] = {str(digit): Counter() for digit in range(10)}
        for left, right in pairwise(data.digits):
            counts[left][right] += 1

        rows = []
        for left in map(str, range(10)):
            row_total = sum(counts[left].values())
            row = {"from": left}
            for right in map(str, range(10)):
                value = counts[left][right]
                row[right] = value / row_total if self.normalize and row_total else value
            rows.append(row)

        return MethodResult(
            method_key=self.key,
            title="Digit transition matrix",
            summary="How often each digit is followed by each other digit.",
            metrics={"transitions": max(0, data.length - 1), "normalized": self.normalize},
            tables={"Transition matrix": rows},
            matrices={"Transition matrix": rows},
            visualizations=["metrics", "table", "heatmap"],
        )


@dataclass
class RunLengthMethod(BaseMethod):
    key: ClassVar[str] = "run_lengths"
    label: ClassVar[str] = "Run lengths"
    description: ClassVar[str] = "Finds consecutive repeated digit runs."

    min_length: int = 2

    def run(self, data: PiDigitData) -> MethodResult:
        min_length = max(1, int(self.min_length))
        runs = []
        if data.digits:
            current = data.digits[0]
            start = 0
            for index, character in enumerate(data.digits[1:], start=1):
                if character != current:
                    length = index - start
                    if length >= min_length:
                        runs.append({"digit": current, "start": start, "length": length})
                    current = character
                    start = index
            length = data.length - start
            if length >= min_length:
                runs.append({"digit": current, "start": start, "length": length})

        max_length = max((run["length"] for run in runs), default=0)
        finite_average = sum(run["length"] for run in runs) / len(runs) if runs else 0.0
        average = finite_average if isfinite(finite_average) else 0.0
        return MethodResult(
            method_key=self.key,
            title="Repeated digit runs",
            summary="Consecutive repeated digits at or above the configured length.",
            metrics={"runs": len(runs), "max_length": max_length, "average_length": round(average, 3)},
            tables={"Runs": runs},
            series={"Runs": runs},
            visualizations=["metrics", "table", "bar_chart"],
        )
