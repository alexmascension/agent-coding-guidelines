"""Recipe: calibration of profiler parameters on synthetic references.

Guideline: ``MICROBIAL_PROFILING_GUIDELINES.md`` §6, *Calibration on synthetic references*
(``MPROF-CAL-001`` to ``MPROF-CAL-007``). The reads themselves are simulated by external tools
(InSilicoSeq, ART, Polyester); this module covers what those tools do not: the design of the
synthetic panel, the truth table at a rank, the scoring of a profiler run against it, and the
choice of a parameter setting under a false-positive ceiling fixed in advance.

* :func:`split_panel` assigns whole genera to a calibration or a held-out set, so that settings
  chosen on one set are scored on taxa they never saw (``MPROF-CAL-005``).
* :func:`dilution_design` draws, for each synthetic library, the reads of each taxon at a given
  microbial fraction of a host background, with replicates (``MPROF-CAL-002``). Fractions of 0
  are host-only negative controls (``MPROF-CTRL-004``).
* :func:`truth_at_rank` turns the design into expected reads per taxon at a rank. A taxon held out
  of the database (``in_database`` False) is expected at the rank only if its ancestor at that
  rank is in the database; otherwise its reads have no correct target at that rank and any
  assignment of them is a false positive (``MPROF-CAL-001``).
* :func:`score_run` compares observed reads per taxon with the truth, per library: true and false
  positive taxa, false negatives, precision, recall, F1, false-positive taxa per million host
  reads, and the L1 distance between observed and true relative abundance of the microbial part.
* :func:`select_setting` keeps the settings whose false-positive rate on the host-only controls
  stays under a ceiling, picks the best on the objective among them, and among settings within a
  tolerance of the best prefers the strictest (``MPROF-CAL-003``, ``MPROF-CAL-004``).

All randomness goes through ``numpy.random.default_rng(seed)``; the same seed gives the same
design.
"""

from collections.abc import Iterable

import numpy as np
import pandas as pd

from recipes.microbial.taxonomy import lineage


def split_panel(
    panel: pd.DataFrame, heldout_fraction: float = 0.3, seed: int = 0, group: str = "genus"
) -> pd.DataFrame:
    """Assign every taxon of ``panel`` to ``calibration`` or ``heldout`` by whole ``group``.

    Parameters
    ----------
    panel : pandas.DataFrame
        One row per synthetic taxon, with a ``taxid`` column and the ``group`` column (a genus
        taxid or name). Taxa of one group never end up in both sets.
    heldout_fraction : float
        Fraction of groups held out, rounded to the nearest whole group, at least one when there
        are two or more groups.
    seed : int
        Seed of the random permutation of the groups.

    Returns
    -------
    pandas.DataFrame
        ``panel`` with a ``set`` column.

    Raises
    ------
    ValueError
        If ``heldout_fraction`` is outside [0, 1) or columns are missing.
    """
    if not 0 <= heldout_fraction < 1:
        raise ValueError("heldout_fraction must be in [0, 1)")
    missing = {"taxid", group} - set(panel.columns)
    if missing:
        raise ValueError(f"panel lacks columns {sorted(missing)}")
    groups = np.array(sorted(panel[group].unique(), key=str), dtype=object)
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(groups))
    n_held = int(round(heldout_fraction * len(groups)))
    if heldout_fraction > 0 and len(groups) >= 2:
        n_held = min(max(n_held, 1), len(groups) - 1)
    held = set(groups[order[:n_held]])
    out = panel.copy()
    out["set"] = np.where(out[group].isin(held), "heldout", "calibration")
    return out


def dilution_design(
    panel: pd.DataFrame,
    fractions: Iterable[float],
    replicates: int,
    reads_per_library: int,
    seed: int = 0,
) -> pd.DataFrame:
    """Return the reads per taxon and of host background of each synthetic library.

    Parameters
    ----------
    panel : pandas.DataFrame
        One row per taxon with ``taxid`` and ``weight`` (relative abundance within the microbial
        part, any positive scale).
    fractions : iterable of float
        Microbial fractions of the library, each in [0, 1]; 0 gives a host-only control.
    replicates : int
        Libraries per fraction, each drawn independently.
    reads_per_library : int
        Total reads (host plus microbial) per library.
    seed : int
        Seed of the generator.

    Returns
    -------
    pandas.DataFrame
        Long table ``library, fraction, replicate, taxid, reads``; the host background is the row
        with ``taxid`` ``-1``. Microbial reads are a multinomial draw of
        ``round(fraction * reads_per_library)`` reads over the weights.

    Raises
    ------
    ValueError
        On fractions outside [0, 1], non-positive weights, fewer than one replicate or read.
    """
    fractions = [float(f) for f in fractions]
    if any(not 0 <= f <= 1 for f in fractions):
        raise ValueError("fractions must be in [0, 1]")
    if replicates < 1 or reads_per_library < 1:
        raise ValueError("replicates and reads_per_library must be at least 1")
    weights = panel["weight"].to_numpy(dtype=float)
    if (weights <= 0).any() or len(weights) == 0:
        raise ValueError("weights must be positive and the panel not empty")
    p = weights / weights.sum()
    taxids = panel["taxid"].to_numpy()
    rng = np.random.default_rng(seed)
    rows = []
    for fraction in fractions:
        for rep in range(1, replicates + 1):
            library = f"f{fraction:g}_r{rep}"
            n_microbial = int(round(fraction * reads_per_library))
            draw = rng.multinomial(n_microbial, p) if n_microbial else np.zeros(len(p), dtype=int)
            rows.append((library, fraction, rep, -1, reads_per_library - n_microbial))
            rows.extend(
                (library, fraction, rep, int(t), int(n))
                for t, n in zip(taxids, draw, strict=True)
                if n
            )
    return pd.DataFrame(rows, columns=["library", "fraction", "replicate", "taxid", "reads"])


def ancestor_at_rank(taxid: int, rank: str, nodes: dict[int, tuple[int, str]]) -> int | None:
    """Return the ancestor of ``taxid`` (or the taxon itself) at ``rank``, or None."""
    for t in lineage(taxid, nodes):
        if nodes[t][1] == rank:
            return t
    return None


def truth_at_rank(
    design: pd.DataFrame,
    panel: pd.DataFrame,
    nodes: dict[int, tuple[int, str]],
    rank: str,
) -> pd.DataFrame:
    """Return the expected reads per library and taxon at ``rank``.

    ``panel`` has ``taxid`` and ``in_database`` (bool). A taxon in the database is expected at its
    ancestor at ``rank``. A taxon out of the database is expected at that ancestor only if some
    taxon of the panel in the database shares it (its genus is represented); otherwise it has no
    target and does not appear in the truth.

    Returns
    -------
    pandas.DataFrame
        ``library, taxid, reads`` at ``rank`` (host background excluded).
    """
    in_db = panel.set_index("taxid")["in_database"].astype(bool)
    targets = {t: ancestor_at_rank(int(t), rank, nodes) for t in panel["taxid"]}
    represented = {targets[t] for t, ok in in_db.items() if ok and targets[t] is not None}
    rows = design[design["taxid"] != -1].copy()
    rows["target"] = rows["taxid"].map(targets)
    keep = rows["target"].notna() & (rows["taxid"].map(in_db) | rows["target"].isin(represented))
    rows = rows[keep]
    out = rows.groupby(["library", "target"], as_index=False)["reads"].sum()
    return out.rename(columns={"target": "taxid"}).astype({"taxid": "int64"})


def score_run(observed: pd.DataFrame, truth: pd.DataFrame, host_reads: pd.Series) -> pd.DataFrame:
    """Score one profiler run against the truth, per library.

    Parameters
    ----------
    observed : pandas.DataFrame
        ``library, taxid, reads`` at the same rank as ``truth``, host and unclassified removed
        (``MPROF-STD-005``); taxa with 0 reads may be absent.
    truth : pandas.DataFrame
        Output of :func:`truth_at_rank`.
    host_reads : pandas.Series
        Host background reads per library (index = library); every library to score.

    Returns
    -------
    pandas.DataFrame
        One row per library: ``tp, fp, fn, precision, recall, f1, fp_per_million_host,
        false_read_fraction, l1``. Precision is NaN when nothing was reported; recall, F1 and L1
        are NaN for host-only libraries (no truth).
    """
    rows = []
    for library, host in host_reads.items():
        obs = observed[(observed["library"] == library) & (observed["reads"] > 0)]
        obs = obs.groupby("taxid")["reads"].sum()
        tru = truth[truth["library"] == library].groupby("taxid")["reads"].sum()
        tru = tru[tru > 0]
        tp_taxa = obs.index.intersection(tru.index)
        tp, fp, fn = len(tp_taxa), len(obs) - len(tp_taxa), len(tru) - len(tp_taxa)
        precision = tp / (tp + fp) if tp + fp else np.nan
        recall = tp / (tp + fn) if tp + fn else np.nan
        f1 = (
            2 * precision * recall / (precision + recall)
            if tp and not np.isnan(precision) and not np.isnan(recall)
            else (0.0 if tp + fn else np.nan)
        )
        false_reads = obs.drop(tp_taxa).sum()
        if len(tru) and obs.sum() > 0:
            union = obs.index.union(tru.index)
            l1 = float(
                (
                    obs.reindex(union, fill_value=0) / obs.sum()
                    - tru.reindex(union, fill_value=0) / tru.sum()
                )
                .abs()
                .sum()
            )
        else:
            l1 = np.nan
        rows.append(
            {
                "library": library,
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "precision": precision,
                "recall": recall,
                "f1": f1,
                "fp_per_million_host": fp / host * 1e6 if host > 0 else np.nan,
                "false_read_fraction": false_reads / obs.sum() if obs.sum() > 0 else np.nan,
                "l1": l1,
            }
        )
    return pd.DataFrame(rows).set_index("library")


def select_setting(
    summary: pd.DataFrame,
    objective: str = "recall",
    fp_column: str = "fp_per_million_host",
    max_fp: float = 1.0,
    tolerance: float = 0.0,
    strictness: str = "strictness",
) -> tuple[object, pd.DataFrame]:
    """Choose a parameter setting: best objective under a false-positive ceiling, ties to strict.

    Parameters
    ----------
    summary : pandas.DataFrame
        One row per setting (index = setting), with the ``objective`` measured on the
        calibration taxa, ``fp_column`` measured on the host-only controls, and a numeric
        ``strictness`` (higher = stricter, e.g. the rank of the setting in the tier table).
    objective : str
        Column to maximize (recall, F1, ...), fixed in advance (``MPROF-CAL-003``).
    max_fp : float
        Ceiling on ``fp_column``; settings above it are infeasible.
    tolerance : float
        Settings whose objective is within ``tolerance`` of the best feasible one are treated as
        equal, and the strictest of them is chosen (``MPROF-CAL-004``).

    Returns
    -------
    tuple
        The chosen setting (index label) and ``summary`` with ``feasible`` and ``chosen`` columns.

    Raises
    ------
    ValueError
        If no setting is feasible: the ceiling cannot be met, which is reported, not relaxed.
    """
    table = summary.copy()
    table["feasible"] = table[fp_column] <= max_fp
    feasible = table[table["feasible"] & table[objective].notna()]
    if feasible.empty:
        raise ValueError(f"no setting has {fp_column} <= {max_fp}; report it instead of relaxing")
    best = feasible[objective].max()
    near = feasible[feasible[objective] >= best - tolerance]
    chosen = near.sort_values([strictness, objective], ascending=[False, False]).index[0]
    table["chosen"] = table.index == chosen
    return chosen, table
