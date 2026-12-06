"""Recipe: the three-state count table of several profilers, host removal and depth units.

Guideline: ``MICROBIAL_PROFILING_GUIDELINES.md`` §7. ``MPROF-STD-003``: a count above 0; 0 when the
profiler ran on the sample and did not report the taxon; missing (NaN) when the profiler failed or
did not run. ``MPROF-STD-004``: rows are taxon identifiers, not names. ``MPROF-STD-005``: the host
lineage and unclassified reads leave the microbial table before any compositional transformation.

Inputs are long tables, e.g. built from taxpasta outputs at one rank (``MPROF-STD-001``):

* ``counts``: columns ``sample``, ``profiler``, ``taxid``, ``reads`` (non-negative integers);
* ``runs``: columns ``sample``, ``profiler``, ``status`` with values ``ok``, ``failed`` or
  ``not_run``.

The table has one row per taxon and a column MultiIndex ``(sample, profiler)``.
"""

from collections.abc import Iterable

import numpy as np
import pandas as pd

from recipes.microbial.taxonomy import is_descendant

RUN_STATUSES = ("ok", "failed", "not_run")
INT64_LIMIT = 2.0**63  # smallest float that does not fit in int64
UNCLASSIFIED_TAXID = 0


def three_state_table(counts: pd.DataFrame, runs: pd.DataFrame) -> pd.DataFrame:
    """Build the taxa x (sample, profiler) table with 0 for not reported and NaN for no run.

    Raises
    ------
    ValueError
        If columns are missing, statuses are unknown, a (sample, profiler) pair appears twice in
        ``runs``, counts exist for a pair whose run is not ``ok`` or is absent from ``runs``, reads
        are negative or not integers, or a taxon appears twice for one pair.
    """
    _require(counts, ("sample", "profiler", "taxid", "reads"), "counts")
    _require(runs, ("sample", "profiler", "status"), "runs")
    bad = set(runs["status"]) - set(RUN_STATUSES)
    if bad:
        raise ValueError(f"unknown run status {sorted(bad)}; use {RUN_STATUSES}")
    if runs.duplicated(["sample", "profiler"]).any():
        raise ValueError("runs lists a (sample, profiler) pair more than once")
    reads = pd.to_numeric(counts["reads"], errors="raise")
    values = reads.to_numpy(dtype=float)
    if (
        not np.all(np.isfinite(values))
        or np.any(values < 0)
        or np.any(values >= INT64_LIMIT)
        or np.any(values != np.round(values))
    ):
        raise ValueError("reads must be non-negative integers (raw counts of one profiler)")
    if counts.duplicated(["sample", "profiler", "taxid"]).any():
        raise ValueError("a taxon appears twice for one (sample, profiler); aggregate first")
    status = runs.set_index(["sample", "profiler"])["status"]
    pairs = pd.MultiIndex.from_frame(counts[["sample", "profiler"]].drop_duplicates())
    unknown = pairs.difference(status.index)
    if len(unknown):
        raise ValueError(f"counts for pairs absent from runs: {list(unknown)[:5]}")
    not_ok = [pair for pair in pairs if status[pair] != "ok"]
    if not_ok:
        raise ValueError(f"counts for runs that are not 'ok': {not_ok[:5]}")
    wide = counts.assign(reads=reads.round().astype("int64")).pivot_table(
        index="taxid", columns=["sample", "profiler"], values="reads", aggfunc="sum"
    )
    columns = status.index
    table = wide.reindex(columns=columns).astype("float64")
    ok_columns = status[status == "ok"].index
    table[ok_columns] = table[ok_columns].fillna(0.0)
    table.loc[:, status[status != "ok"].index] = np.nan
    table.columns = pd.MultiIndex.from_tuples(list(columns), names=["sample", "profiler"])
    table.index.name = "taxid"
    return table.sort_index(axis=1)


def remove_host_and_unclassified(
    table: pd.DataFrame,
    nodes: dict[int, tuple[int, str]],
    host_taxids: Iterable[int] = (9605,),
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split the table into microbial taxa and the removed rows (host lineage, unclassified).

    Parameters
    ----------
    table : pd.DataFrame
        Output of :func:`three_state_table`.
    nodes : dict[int, tuple[int, str]]
        Taxonomy (``recipes.microbial.taxonomy.read_nodes``).
    host_taxids : Iterable[int]
        Taxa whose clades are host (default: genus *Homo*, 9605, which contains 9606).

    Returns
    -------
    tuple[pd.DataFrame, pd.DataFrame] Microbial table and removed rows; the removed counts go to
        the QC table (``MPROF-HOST-004``).

    Raises
    ------
    KeyError
        If a taxid of the table is not in the taxonomy (other than 0, unclassified).
    """
    host = list(host_taxids)
    removed = [
        taxid
        for taxid in table.index
        if int(taxid) == UNCLASSIFIED_TAXID or is_descendant(int(taxid), host, nodes)
    ]
    return table.drop(index=removed), table.loc[removed]


def per_million_nonhost(table: pd.DataFrame, nonhost_reads: pd.Series) -> pd.DataFrame:
    """Express counts per million non-host reads of each sample (missing stays missing).

    Raises
    ------
    ValueError
        If a sample has no positive non-host read count.
    """
    samples = table.columns.get_level_values("sample")
    depth = nonhost_reads.reindex(samples).to_numpy(dtype=float)
    if not np.all(np.isfinite(depth) & (depth > 0)):
        raise ValueError("every sample needs a positive non-host read count")
    return table * (1e6 / depth)


def _require(frame: pd.DataFrame, columns: tuple[str, ...], name: str) -> None:
    missing = set(columns) - set(frame.columns)
    if missing:
        raise ValueError(f"{name} is missing columns {sorted(missing)}")
