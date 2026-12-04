"""Recipe: read-level validation of candidate taxa, pooled across samples.

Guideline: ``MICROBIAL_PROFILING_GUIDELINES.md`` §9 (``MPROF-CONS-006``) and §11
(``MPROF-VAL-001``). Before a taxon enters a presence or association claim, its reads are
re-aligned to its reference genomes and to the host, pooled across samples (or per group) when
per-sample depth is too low, and the alignment must show the coverage of a genome that is present
rather than of a few regions that attract reads from elsewhere.

External steps (the guide's tools; not run here)
------------------------------------------------
1. Extract the reads the profilers assigned to the taxon in each sample (e.g. KrakenTools
   ``extract_kraken_reads.py``) and pool them across samples or per group.
2. Align them competitively to one reference holding the taxon's genomes, the host (primary
   assembly and T2T-CHM13), vectors and the genomes of related taxa, e.g. ``bowtie2`` or
   ``minimap2 -ax sr``, keeping one primary alignment per read.
3. ``samtools view -F 0x904 aln.bam | cut -f 1,3,5`` gives the primary target of each mapped read
   (read, contig, MAPQ); ``samtools depth -a -r <taxon contigs> s1.bam s2.bam ...`` gives the depth
   at every position of the taxon's contigs, one column per BAM. Use the BAMs of the reads
   extracted for that taxon, so that its depth does not include reads extracted for another.
4. A BED file of the regions of the taxon's genomes shared with the host, vectors or other taxa
   (e.g. from aligning the host and vector sequences to the genomes, or from low-complexity and
   rRNA annotation).

What this module computes
-------------------------
* :func:`read_depth` and :func:`pool_depth`: the depth table of ``samtools depth`` summed over
  BAMs, all together or per group of samples.
* :func:`competitive_assignment`: per taxon, the share of its mapped reads whose primary alignment
  falls on its own genomes rather than on the host, a vector or another taxon.
* :func:`coverage_evidence`: per genome, mean depth, breadth (positions with depth >= 1), the
  breadth expected if the same depth were spread at random, ``1 - exp(-mean depth)``
  (Lander-Waterman), their ratio, the share of depth on masked (shared) regions, the share of
  depth in the most covered window, and the Gini coefficient of window depths.
* :func:`validate_taxa`: per taxon, ``confirmed``, ``not_confirmed`` (with the failed criteria) or
  ``insufficient_reads``, on the genome with the most reads.

Defaults
--------
``MIN_READS = 50``, ``MIN_OWN_FRACTION = 0.8``, ``MIN_BREADTH_RATIO = 0.5``, ``MAX_MASKED_SHARE =
0.5`` and ``MAX_WINDOW_SHARE = 0.25`` are placeholders, not recommendations: the guide asks for
breadth, evenness and the absence of pile-ups but gives no numbers. Calibrate them on the in silico
controls (``MPROF-CTRL-003``, ``MPROF-CTRL-004``): true taxa of the positive control at the
study's depth, and the taxa reported on host-only reads.

Limits: depth from RNA follows expression, so even a present organism covers its genome unevenly
(highly expressed genes, rRNA operons); the breadth ratio and window share separate a genome
covered across many regions from reads piled on a few, not a present organism from an absent one
in every case. Transcript classes (``MPROF-VAL-002``) and the number of donors (``MPROF-VAL-003``)
are separate checks.
"""

import io
from collections.abc import Iterable, Mapping
from pathlib import Path

import numpy as np
import pandas as pd

MIN_READS = 50
MIN_OWN_FRACTION = 0.8
MIN_BREADTH_RATIO = 0.5
MAX_MASKED_SHARE = 0.5
MAX_WINDOW_SHARE = 0.25
WINDOW = 1000
ORIGINS = ("taxon", "host", "vector", "other_taxon")


def _text(source: str | Path | Iterable[str]) -> str:
    """Return the text of a path, of a string holding the content, or of lines."""
    if isinstance(source, Path):
        return source.read_text()
    if isinstance(source, str):
        return source if "\n" in source or "\t" in source else Path(source).read_text()
    return "\n".join(source)


def read_depth(source: str | Path, samples: list[str] | None = None) -> pd.DataFrame:
    """Read the output of ``samtools depth -a`` (one depth column per BAM).

    Parameters
    ----------
    source : str | Path
        Path to the file, or its text.
    samples : list[str] | None
        Names of the depth columns, in the order of the BAMs; default ``s1``, ``s2``, ...

    Returns
    -------
    pd.DataFrame
        Columns ``contig``, ``pos`` (1-based, as samtools writes it) and one integer column per
        sample.

    Raises
    ------
    ValueError
        If ``samples`` does not match the number of depth columns, or a depth is negative.
    """
    table = pd.read_csv(io.StringIO(_text(source)), sep="\t", header=None, comment="#")
    n = table.shape[1] - 2
    if n < 1:
        raise ValueError("expected contig, position and at least one depth column")
    names = samples if samples is not None else [f"s{i + 1}" for i in range(n)]
    if len(names) != n:
        raise ValueError(f"{n} depth columns but {len(names)} sample names")
    table.columns = ["contig", "pos", *names]
    table["contig"] = table["contig"].astype(str)
    if (table[names] < 0).to_numpy().any():
        raise ValueError("negative depth")
    return table


def pool_depth(depth: pd.DataFrame, groups: Mapping[str, str] | None = None) -> pd.DataFrame:
    """Sum the depth of several samples, all together or per group (``MPROF-CONS-006``).

    Parameters
    ----------
    depth : pd.DataFrame
        Output of :func:`read_depth`.
    groups : Mapping[str, str] | None
        Sample to group; None pools every sample into one column ``pooled``. Every depth column
        must have a group.

    Returns
    -------
    pd.DataFrame
        ``contig``, ``pos`` and one depth column per group (or ``pooled``).
    """
    samples = [c for c in depth.columns if c not in ("contig", "pos")]
    out = depth[["contig", "pos"]].copy()
    if groups is None:
        out["pooled"] = depth[samples].sum(axis=1)
        return out
    missing = sorted(set(samples) - set(groups))
    if missing:
        raise ValueError(f"samples without a group: {missing}")
    for group in sorted(set(groups[s] for s in samples)):
        members = [s for s in samples if groups[s] == group]
        out[group] = depth[members].sum(axis=1)
    return out


def competitive_assignment(
    assignments: pd.DataFrame, contigs: pd.DataFrame, min_mapq: int = 0
) -> pd.DataFrame:
    """Share of each taxon's mapped reads whose primary alignment is on its own genomes.

    Parameters
    ----------
    assignments : pd.DataFrame
        One row per mapped read of the pooled extraction: ``read``, ``taxon`` (the candidate the
        read was extracted for), ``contig`` (primary alignment target) and optionally ``mapq``.
    contigs : pd.DataFrame
        One row per contig of the competitive reference: ``contig``, ``origin`` (one of
        ``ORIGINS``), ``taxon`` (for ``taxon`` and ``other_taxon`` contigs) and ``genome``.
    min_mapq : int
        Reads below this MAPQ count as ``ambiguous`` (multi-mapping between near-identical
        targets).

    Returns
    -------
    pd.DataFrame
        One row per candidate taxon: reads on its own genomes, on the host, on vectors, on other
        taxa, ambiguous, total mapped, and ``own_fraction`` (own / total mapped).

    Raises
    ------
    ValueError
        If an origin is unknown or a read aligns to a contig absent from ``contigs``.
    """
    unknown = sorted(set(contigs["origin"]) - set(ORIGINS))
    if unknown:
        raise ValueError(f"unknown origins {unknown}; expected {ORIGINS}")
    table = assignments.merge(
        contigs.rename(columns={"taxon": "contig_taxon"}), on="contig", how="left"
    )
    if table["origin"].isna().any():
        missing = sorted(table.loc[table["origin"].isna(), "contig"].unique())
        raise ValueError(f"reads aligned to contigs not in the reference table: {missing[:5]}")
    own = (table["origin"] == "taxon") & (table["contig_taxon"] == table["taxon"])
    category = np.where(
        own,
        "own",
        np.where(table["origin"] == "taxon", "other_taxon", table["origin"]),
    )
    if "mapq" in table and min_mapq > 0:
        category = np.where(table["mapq"] < min_mapq, "ambiguous", category)
    table["category"] = category
    counts = (
        table.groupby(["taxon", "category"])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=["own", "host", "vector", "other_taxon", "ambiguous"], fill_value=0)
    )
    counts["mapped"] = counts.sum(axis=1)
    counts["own_fraction"] = counts["own"] / counts["mapped"]
    return counts.reset_index()


def _mask_vector(positions: np.ndarray, intervals: pd.DataFrame | None) -> np.ndarray:
    """Mark the 1-based ``positions`` covered by BED intervals (0-based, half-open)."""
    masked = np.zeros(positions.size, dtype=bool)
    if intervals is None:
        return masked
    for start, end in intervals[["start", "end"]].itertuples(index=False):
        masked |= (positions > start) & (positions <= end)
    return masked


def gini(values: np.ndarray) -> float:
    """Return the Gini coefficient of non-negative values (0 equal, near 1 concentrated)."""
    values = np.sort(np.asarray(values, dtype=float))
    if values.size == 0 or values.sum() == 0:
        return float("nan")
    n = values.size
    ranks = np.arange(1, n + 1)
    return float((2 * (ranks * values).sum()) / (n * values.sum()) - (n + 1) / n)


def coverage_evidence(
    depth: pd.DataFrame,
    contigs: pd.DataFrame,
    column: str = "pooled",
    mask: pd.DataFrame | None = None,
    window: int = WINDOW,
) -> pd.DataFrame:
    """Breadth, expected breadth, masked share and evenness of coverage per genome.

    Parameters
    ----------
    depth : pd.DataFrame
        ``contig``, ``pos`` and ``column`` (e.g. from :func:`pool_depth`), with every position of
        each contig (``samtools depth -a``).
    contigs : pd.DataFrame
        ``contig``, ``genome`` and ``taxon`` of the taxon contigs to evaluate.
    column : str
        Depth column to use.
    mask : pd.DataFrame | None
        BED intervals (``contig``, ``start``, ``end``; 0-based, half-open) of regions shared with
        the host, vectors or other taxa.
    window : int
        Window size in bases for the window share and the Gini coefficient; windows are taken per
        contig, the last one shorter.

    Returns
    -------
    pd.DataFrame
        One row per genome: ``taxon``, ``genome``, ``length``, ``mean_depth``, ``breadth``,
        ``expected_breadth``, ``breadth_ratio``, ``masked_share`` (share of the depth on masked
        positions), ``max_window_share`` (share of the depth in the most covered window) and
        ``window_gini``.
    """
    table = depth.merge(contigs[["contig", "genome", "taxon"]], on="contig", how="inner")
    rows = []
    for (taxon, genome), part in table.groupby(["taxon", "genome"], sort=True):
        part = part.reset_index(drop=True)
        values = part[column].to_numpy(dtype=float)
        masked = np.zeros(values.size, dtype=bool)
        windows = []
        for contig, piece in part.groupby("contig", sort=False):
            index = piece.index.to_numpy()
            positions = piece["pos"].to_numpy()
            intervals = None if mask is None else mask[mask["contig"] == contig]
            masked[index] = _mask_vector(positions, intervals)
            depth_here = piece[column].to_numpy(dtype=float)
            bins = (positions - positions.min()) // window
            windows.extend(np.bincount(bins, weights=depth_here))
        total = values.sum()
        length = values.size
        mean_depth = total / length if length else 0.0
        breadth = float((values >= 1).mean()) if length else 0.0
        expected = 1 - np.exp(-mean_depth)
        windows = np.asarray(windows)
        rows.append(
            {
                "taxon": taxon,
                "genome": genome,
                "length": int(length),
                "mean_depth": float(mean_depth),
                "breadth": breadth,
                "expected_breadth": float(expected),
                "breadth_ratio": float(breadth / expected) if expected > 0 else float("nan"),
                "masked_share": float(values[masked].sum() / total) if total else float("nan"),
                "max_window_share": float(windows.max() / total) if total else float("nan"),
                "window_gini": gini(windows),
            }
        )
    return pd.DataFrame(rows)


def validate_taxa(
    competitive: pd.DataFrame,
    coverage: pd.DataFrame,
    read_length: int,
    min_reads: int = MIN_READS,
    min_own_fraction: float = MIN_OWN_FRACTION,
    min_breadth_ratio: float = MIN_BREADTH_RATIO,
    max_masked_share: float = MAX_MASKED_SHARE,
    max_window_share: float = MAX_WINDOW_SHARE,
) -> pd.DataFrame:
    """Decide, per candidate taxon, whether read-level evidence confirms it (``MPROF-VAL-001``).

    The genome with the most depth is evaluated (the reference closest to the reads); its reads
    are estimated as total depth / ``read_length``.

    Parameters
    ----------
    competitive : pd.DataFrame
        Output of :func:`competitive_assignment`.
    coverage : pd.DataFrame
        Output of :func:`coverage_evidence`.
    read_length : int
        Aligned read length, to convert depth into reads.
    min_reads, min_own_fraction, min_breadth_ratio, max_masked_share, max_window_share
        Thresholds (module defaults are placeholders; calibrate them on the in silico controls).

    Returns
    -------
    pd.DataFrame
        One row per taxon of ``competitive``: the criteria, ``status`` (``confirmed``,
        ``not_confirmed`` or ``insufficient_reads``) and ``failed`` (the criteria not met, ``;``
        separated). A taxon with no row in ``coverage`` has no reads on its genomes.
    """
    if read_length <= 0:
        raise ValueError("read_length must be positive")
    best = (
        coverage.assign(_reads=coverage["mean_depth"] * coverage["length"] / read_length)
        .sort_values(["taxon", "_reads"], ascending=[True, False])
        .drop_duplicates("taxon")
        .rename(columns={"_reads": "genome_reads"})
    )
    table = competitive.merge(best, on="taxon", how="left")
    table["genome_reads"] = table["genome_reads"].fillna(0.0)
    statuses, failures = [], []
    for row in table.itertuples(index=False):
        failed = []
        if row.own < min_reads or row.genome_reads < min_reads:
            statuses.append("insufficient_reads")
            failures.append("")
            continue
        if not row.own_fraction >= min_own_fraction:
            failed.append("own_fraction")
        if not row.breadth_ratio >= min_breadth_ratio:
            failed.append("breadth_ratio")
        if not row.masked_share <= max_masked_share:
            failed.append("masked_share")
        if not row.max_window_share <= max_window_share:
            failed.append("max_window_share")
        statuses.append("not_confirmed" if failed else "confirmed")
        failures.append(";".join(failed))
    table["status"] = statuses
    table["failed"] = failures
    thresholds = {
        "min_reads": min_reads,
        "min_own_fraction": min_own_fraction,
        "min_breadth_ratio": min_breadth_ratio,
        "max_masked_share": max_masked_share,
        "max_window_share": max_window_share,
    }
    for name, value in thresholds.items():
        table[name] = value
    return table


def mask_from_bed(source: str | Path | Iterable[str]) -> pd.DataFrame:
    """Read the first three columns of a BED file (``contig``, ``start``, ``end``; 0-based)."""
    lines = _text(source).splitlines()
    rows = [
        line.split("\t")[:3]
        for line in lines
        if line.strip() and not line.startswith(("#", "track", "browser"))
    ]
    table = pd.DataFrame(rows, columns=["contig", "start", "end"])
    table[["start", "end"]] = table[["start", "end"]].astype(int)
    if ((table["start"] < 0) | (table["end"] <= table["start"])).any():
        raise ValueError("BED intervals need 0 <= start < end")
    return table
