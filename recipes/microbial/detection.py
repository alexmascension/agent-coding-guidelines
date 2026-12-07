"""Recipe: detection limit (layer 0), strategy-aware vote and compositional flag score.

Guideline: ``MICROBIAL_PROFILING_GUIDELINES.md`` §8 and §9.

* ``MPROF-QC-003`` (layer 0): per profiler, taxa whose pooled abundance (reads per million non-host
  reads, over all samples) falls below the knee of the rank-ordered abundance curve are set to 0.
  The knee is the maximum of the Kneedle difference curve [Satopää 2011] on the normalized curve
  (offline, without Kneedle's sensitivity parameter), which is the point of maximum vertical
  distance from the chord joining the first and last points. A fixed floor is the fallback when
  there is no knee. The condition is never used. * ``MPROF-CONS-001`` option 1 (strategy-aware
  vote): a taxon is detected in a sample when profilers of at least ``min_strategies`` different
  strategies report it; optionally one strategy is required (e.g. ``protein``). Strategies with no
  profiler run in a sample do not count; when fewer strategies ran than ``min_strategies``, or the
  required strategy did not run, the call is missing (``pd.NA``). * ``MPROF-CONS-005`` (flag score
  in compositional form): +2 flags when one strategy only detects the taxon; +1 when the standard
  deviation across detecting profilers of its centred log-ratio (CLR) within the sample exceeds a
  threshold; taxa with 0 or 1 flags are kept. CLR is computed per (sample, profiler) over the taxa
  of the table after a pseudocount, so it does not depend on library size or on a profiler's
  overall assignment rate. Thresholds are calibrated on the in silico controls
  (``MPROF-CTRL-003``); the defaults here are placeholders, not recommendations.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd

KNEE_SHAPES = ("auto", "above", "below")


@dataclass
class Knee:
    """Result of :func:`knee_threshold`."""

    threshold: float | None
    rank: int | None
    side: str | None
    n_points: int


def knee_threshold(abundances: np.ndarray, shape: str = "auto", log: bool = True) -> Knee:
    """Return the abundance at the knee of the rank-ordered (decreasing) abundance curve.

    Parameters
    ----------
    abundances : np.ndarray
        One positive abundance per taxon (zeros and non-finite values are ignored).
    shape : str
        ``"above"``: the curve bulges above its chord (plateau, then a drop); ``"below"``: below it
        (a drop, then a flat tail); ``"auto"``: the side with the larger maximum distance.
    log : bool
        Use log10 abundances (default; abundances span orders of magnitude).

    Returns
    -------
    Knee Taxa with abundance below ``threshold`` are removed. Side ``above``: the knee is the last
        point before the drop and is kept (threshold = its abundance). Side ``below``: the knee is
        the first point of the flat tail, which is removed (threshold = abundance of the point
        before the knee). ``threshold`` is None when fewer than 3 distinct values exist or the
        curve is a straight line (no knee); use the fixed floor then.

    Raises
    ------
    ValueError
        For an unknown ``shape``.
    """
    if shape not in KNEE_SHAPES:
        raise ValueError(f"shape must be one of {KNEE_SHAPES}")
    values = np.asarray(abundances, dtype=float)
    values = np.sort(values[np.isfinite(values) & (values > 0)])[::-1]
    if np.unique(values).size < 3:
        return Knee(None, None, None, values.size)
    y = np.log10(values) if log else values
    x = np.arange(values.size, dtype=float)
    x_n = (x - x[0]) / (x[-1] - x[0])
    y_n = (y - y[-1]) / (y[0] - y[-1])  # 1 at the top-ranked taxon, 0 at the last
    difference = y_n - (1.0 - x_n)  # vertical distance from the chord
    above, below = difference.max(), -difference.min()
    side = shape if shape != "auto" else ("above" if above >= below else "below")
    distance = difference if side == "above" else -difference
    if distance.max() <= 1e-12:
        return Knee(None, None, None, values.size)
    rank = int(np.argmax(distance))
    if side == "below" and rank > 0:
        # the knee is the first point of the flat tail: keep only the taxa before it
        return Knee(float(values[rank - 1]), rank, side, values.size)
    return Knee(float(values[rank]), rank, side, values.size)


def apply_detection_limit(
    table: pd.DataFrame,
    nonhost_reads: pd.Series,
    floor_rpm: float = 1.0,
    shape: str = "auto",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Set to 0 the taxa below the knee (or floor) of each profiler; missing runs stay missing.

    Parameters
    ----------
    table : pd.DataFrame
        Microbial three-state table, columns ``(sample, profiler)``.
    nonhost_reads : pd.Series
        Non-host reads per sample (denominator of reads per million).
    floor_rpm : float
        Fallback threshold in pooled reads per million non-host reads.
    shape : str
        Passed to :func:`knee_threshold`.

    Returns
    -------
    tuple[pd.DataFrame, pd.DataFrame]
        Filtered table, and one row per profiler with the threshold, its source (``knee`` or
        ``floor``) and the number of taxa removed.
    """
    filtered = table.copy()
    rows = []
    for profiler in table.columns.get_level_values("profiler").unique():
        block = table.xs(profiler, axis=1, level="profiler")
        ran = block.columns[block.notna().any(axis=0)]
        if len(ran) == 0:
            rows.append(
                {
                    "profiler": profiler,
                    "threshold_rpm": floor_rpm,
                    "source": "floor",
                    "side": None,
                    "taxa_detected": 0,
                    "taxa_removed": 0,
                }
            )
            continue
        depth = nonhost_reads.reindex(ran).astype(float)
        if depth.isna().any() or not np.all(np.isfinite(depth)) or (depth <= 0).any():
            raise ValueError("nonhost_reads must be finite and positive for every sample that ran")
        pooled = block[ran].sum(axis=1) / depth.sum() * 1e6
        knee = knee_threshold(pooled.to_numpy(), shape=shape)
        threshold, source = (
            (knee.threshold, "knee")
            if knee.threshold is not None
            else (
                floor_rpm,
                "floor",
            )
        )
        low = pooled.index[(pooled < threshold) & (pooled > 0)]
        columns = [(sample, profiler) for sample in ran]
        filtered.loc[low, columns] = 0.0
        rows.append(
            {
                "profiler": profiler,
                "threshold_rpm": threshold,
                "source": source,
                "side": knee.side,
                "taxa_detected": int((pooled > 0).sum()),
                "taxa_removed": len(low),
            }
        )
    return filtered, pd.DataFrame(rows).set_index("profiler")


def strategy_vote(
    table: pd.DataFrame,
    strategies: dict[str, str],
    min_strategies: int = 2,
    require: str | None = None,
) -> pd.DataFrame:
    """Return detected (True/False/NA) per taxon and sample from the profilers' strategies.

    Parameters
    ----------
    table : pd.DataFrame
        Three-state table after layer 0.
    strategies : dict[str, str]
        Strategy of each profiler, e.g. ``{"kraken2": "kmer", "kaiju": "protein"}``.
    min_strategies : int
        Number of distinct strategies that must report the taxon.
    require : str | None
        A strategy that must be among them (e.g. ``"protein"``).

    Raises
    ------
    ValueError
        If a profiler of the table has no strategy, or ``require`` is not a strategy.
    """
    profilers = set(table.columns.get_level_values("profiler"))
    missing = profilers - set(strategies)
    if missing:
        raise ValueError(f"profilers without a strategy: {sorted(missing)}")
    if require is not None and require not in strategies.values():
        raise ValueError(f"required strategy {require!r} is not used by any profiler")
    samples = table.columns.get_level_values("sample").unique()
    result = pd.DataFrame(pd.NA, index=table.index, columns=samples, dtype="boolean")
    for sample in samples:
        block = table[sample]
        strategy_of = np.array([strategies[p] for p in block.columns])
        ran = block.notna().any(axis=0).groupby(strategy_of).any()
        if int(ran.sum()) < min_strategies or (
            require is not None and not ran.get(require, False)
        ):
            continue  # stays NA: not enough strategies (or not the required one) ran
        detected = (block.fillna(0) > 0).T.groupby(strategy_of).any().T  # taxa x strategies
        call = detected.sum(axis=1) >= min_strategies
        if require is not None:
            call &= detected[require]
        result[sample] = call.astype("boolean")
    return result


def clr(values: np.ndarray, pseudocount: float = 0.5) -> np.ndarray:
    """Return the centred log-ratio of a vector of counts after adding ``pseudocount``."""
    logged = np.log(np.asarray(values, dtype=float) + pseudocount)
    return logged - logged.mean()


def flag_scores(
    table: pd.DataFrame,
    strategies: dict[str, str],
    sd_threshold: float = 1.0,
    pseudocount: float = 0.5,
    min_strategies: int = 2,
) -> pd.DataFrame:
    """Return flags per taxon and sample, and whether the taxon is kept (0 or 1 flags).

    When fewer than ``min_strategies`` distinct strategies ran in a sample (e.g. a second strategy
    failed), agreement across strategies cannot be assessed: ``flags`` and ``kept`` stay missing
    (``pd.NA``) instead of rejecting detected taxa (``MPROF-STD-003``).

    Returns
    -------
    pd.DataFrame
        Long table: ``taxid``, ``sample``, ``n_strategies``, ``clr_sd``, ``flags``, ``kept``; only
        taxa detected by at least one profiler in the sample.

    Raises
    ------
    ValueError
        If a profiler of the table has no entry in ``strategies``.
    """
    profilers = set(table.columns.get_level_values("profiler"))
    missing = profilers - set(strategies)
    if missing:
        raise ValueError(f"profilers without a strategy: {sorted(missing)}")
    records = []
    for sample in table.columns.get_level_values("sample").unique():
        block = table[sample]
        ran = block.columns[block.notna().any(axis=0)]
        if len(ran) == 0:
            continue
        ran_strategies = len({strategies[p] for p in ran})
        evaluable = ran_strategies >= min_strategies
        clr_block = block[ran].apply(
            lambda col: pd.Series(clr(col.fillna(0), pseudocount), col.index)
        )
        for taxid in block.index:
            detecting = [p for p in ran if block.at[taxid, p] > 0]
            if not detecting:
                continue
            n_strategies = len({strategies[p] for p in detecting})
            sd = (
                float(np.std(clr_block.loc[taxid, detecting], ddof=1))
                if len(detecting) > 1
                else np.nan
            )
            if not evaluable:
                records.append((taxid, sample, n_strategies, sd, pd.NA, pd.NA))
                continue
            flags = (2 if n_strategies == 1 else 0) + (
                1 if np.isfinite(sd) and sd > sd_threshold else 0
            )
            records.append((taxid, sample, n_strategies, sd, flags, flags <= 1))
    out = pd.DataFrame(
        records, columns=["taxid", "sample", "n_strategies", "clr_sd", "flags", "kept"]
    )
    out["flags"] = out["flags"].astype("Int64")
    out["kept"] = out["kept"].astype("boolean")
    return out
