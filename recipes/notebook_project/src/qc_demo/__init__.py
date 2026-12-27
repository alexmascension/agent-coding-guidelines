"""Shared transformations for the synthetic depth example."""

import csv
from pathlib import Path


def load_counts(path: Path) -> dict[str, int]:
    """Read unique sample IDs and non-negative integer read counts from a CSV file."""
    counts = {}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            sample = row["sample"].strip()
            reads = int(row["reads"])
            if not sample or sample in counts or reads < 0:
                raise ValueError(f"Invalid or duplicate sample: {sample!r}")
            counts[sample] = reads
    return counts


def retain(counts: dict[str, int], minimum: int) -> dict[str, int]:
    """Keep samples meeting the inclusive minimum number of reads."""
    if type(minimum) is not int or minimum < 0:
        raise ValueError("min_reads must be a non-negative integer")
    return {sample: n for sample, n in counts.items() if n >= minimum}


def save_counts(counts: dict[str, int], path: Path) -> None:
    """Write counts in input order to a new CSV file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["sample", "reads"])
        writer.writerows(counts.items())
