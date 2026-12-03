"""Recipe: KrakenUniq reports and the unique k-mer filter.

Guideline: ``MICROBIAL_PROFILING_GUIDELINES.md`` §6 (``MPROF-PROF-006``, parameter tiers):
KrakenUniq is filtered on the number of unique k-mers per taxon; ``--hll-precision`` only sets the
precision of that count and filters nothing. Thresholds per tier come from the table of §6 (strict
≥ 2000, balanced ≥ 1000, lenient ≥ 200 to 500; this module uses 500 for lenient). Studies calibrate
them on their in silico controls (``MPROF-PROF-004``).

Input: the report written by ``krakenuniq --report-file`` (comment lines starting with ``#``, then
a header ``%  reads  taxReads  kmers  dup  cov  taxID  rank  taxName``). The filter keeps the taxa
of one rank whose unique k-mer count reaches the threshold; ``reads`` (the clade count) is the
count of the taxon at that rank.
"""

from pathlib import Path

import pandas as pd

KMER_THRESHOLDS = {"strict": 2000, "balanced": 1000, "lenient": 500}
COLUMNS = {
    "%": "percent",
    "reads": "reads",
    "taxReads": "tax_reads",
    "kmers": "kmers",
    "dup": "dup",
    "cov": "cov",
    "taxID": "taxid",
    "rank": "rank",
    "taxName": "name",
}


def read_report(path: str | Path) -> pd.DataFrame:
    """Read a KrakenUniq report into a table with snake-case columns.

    Raises
    ------
    ValueError
        If the header line is missing or lacks the expected columns.
    """
    with open(path, encoding="utf-8") as handle:
        lines = [line.rstrip("\n") for line in handle if line.strip() and not line.startswith("#")]
    if not lines or not lines[0].startswith("%"):
        raise ValueError(f"{path}: no KrakenUniq header line starting with '%'")
    header = lines[0].split("\t")
    missing = set(COLUMNS) - set(header)
    if missing:
        raise ValueError(f"{path}: missing columns {sorted(missing)}")
    rows = [line.split("\t") for line in lines[1:]]
    table = pd.DataFrame(rows, columns=header).rename(columns=COLUMNS)
    for column in ("reads", "tax_reads", "kmers", "taxid"):
        table[column] = pd.to_numeric(table[column], errors="raise").astype("int64")
    for column in ("percent", "dup", "cov"):
        table[column] = pd.to_numeric(table[column], errors="coerce")
    table["name"] = table["name"].str.strip()
    table["rank"] = table["rank"].str.strip()
    return table


def kmer_filter(
    report: pd.DataFrame, rank: str, tier: str | None = "balanced", min_kmers: int | None = None
) -> pd.DataFrame:
    """Return the taxa of ``rank`` with a ``passes_kmers`` column.

    Parameters
    ----------
    report : pd.DataFrame
        Output of :func:`read_report`.
    rank : str
        Rank as written by KrakenUniq (``"genus"``, ``"species"``).
    tier : str | None
        Key of :data:`KMER_THRESHOLDS`; ignored when ``min_kmers`` is given.
    min_kmers : int | None
        Explicit threshold (calibrated by the study).

    Returns
    -------
    pd.DataFrame
        ``taxid``, ``name``, ``reads`` (clade count), ``kmers``, ``passes_kmers`` and the threshold
        used, one row per taxon of the rank.

    Raises
    ------
    ValueError
        For an unknown tier, a negative threshold, or a rank absent from the report.
    """
    if min_kmers is None:
        if tier not in KMER_THRESHOLDS:
            raise ValueError(f"unknown tier {tier!r}; use one of {sorted(KMER_THRESHOLDS)}")
        min_kmers = KMER_THRESHOLDS[tier]
    if min_kmers < 0:
        raise ValueError("min_kmers must be non-negative")
    at_rank = report.loc[report["rank"] == rank, ["taxid", "name", "reads", "kmers"]].copy()
    if at_rank.empty:
        raise ValueError(f"no taxa of rank {rank!r} in the report")
    at_rank["min_kmers"] = int(min_kmers)
    at_rank["passes_kmers"] = at_rank["kmers"] >= min_kmers
    return at_rank.reset_index(drop=True)
