"""Recipe: poly(A) tail length per isoform from Dorado estimates.

Guideline: ``RNASEQ_LONGREAD_GUIDELINES.md`` §13.

* ``LRRNA-DRNA-001``: tails estimated with Dorado ``--estimate-poly-a`` (0.9.0 or later) are
  summarized per isoform by the mode of their density (``maxpeak``) over at least 100 reads, not by
  the mean or median, because fragmentation makes tail distributions bimodal [Chang 2025].
* ``LRRNA-DRNA-002``: failed, zero-length and ceiling-censored estimates are excluded and counted;
  a mode near the detection floor is flagged, not read as deadenylation.

Inputs
------
* ``tails``: columns ``read_id`` and ``tail_length`` (integer, null when the read has no
  estimate). Dorado writes the estimate in the ``pt:i`` tag, which ``samtools fastq -T '*'`` and
  ``minimap2 -y`` carry to the alignment (``LRRNA-RAW-003``); :func:`tails_from_sam` reads it from
  ``samtools view`` output (primary alignments only). A missing tag or a negative value is treated
  as a failed estimate.
* ``assignments``: columns ``read_id`` and ``isoform``, one isoform per read (unique assignments,
  e.g. IsoQuant reads assigned as ``unique``); an optional ``chrom`` column selects the
  mitochondrial ceiling for reads on ``chrM``/``MT``.

Defaults and their source
-------------------------
``MIN_READS = 100`` and ``MIN_DORADO = 0.9.0`` [Chang 2025]. cDNA: ceilings of 400 nt (nuclear)
and 250 nt (mitochondrial), detection floor about 6 nt [Kouam 2026]. Direct RNA: the adapter sets
a floor near 10 nt and modes below 20 nt need 3′ degradation ruled out [Chang 2025]; no ceiling is
given in the sources, so none is applied unless passed. Bandwidth: Silverman's rule as in R's
``bw.nrd0`` (the default of ``density()``), on a 0.1 nt grid; a project may pass its own.

Limits
------
The mode of a smoothed density depends on the bandwidth; ``second_peak_ratio`` (height of the
second local maximum over the highest) shows when two peaks compete and the mode could move
between samples. The recipe does not estimate tails, align reads or assign them to isoforms.
"""

from collections.abc import Iterable

import numpy as np
import polars as pl

MIN_READS = 100
MIN_DORADO = (0, 9, 0)
GRID_STEP = 0.1
MITO_CONTIGS = frozenset({"chrM", "MT", "M", "chrMT"})
CHEMISTRY = {
    # ceiling_nuclear, ceiling_mito, review_below (nt)
    "cdna": (400, 250, 6.0),
    "drna": (None, None, 20.0),
}


def check_dorado_version(version: str) -> tuple[int, int, int]:
    """Parse a Dorado version (``1.2.0``, ``v0.9.1``, ``0.9.0+abc123``) and require 0.9.0 or later.

    Raises
    ------
    ValueError
        If the version cannot be parsed or is older than 0.9.0.
    """
    core = version.strip().lstrip("v").split("+")[0].split("-")[0]
    parts = core.split(".")
    if len(parts) < 2 or not all(p.isdigit() for p in parts[:3]):
        raise ValueError(f"cannot parse Dorado version {version!r}")
    parsed = tuple(int(p) for p in (parts + ["0"])[:3])
    if parsed < MIN_DORADO:
        raise ValueError(
            f"Dorado {version} is older than 0.9.0; tails from it are not reliable [Chang 2025]"
        )
    return parsed


def tails_from_sam(lines: Iterable[str]) -> pl.DataFrame:
    """Read ``pt:i`` tail estimates from SAM text (``samtools view``), one row per primary read.

    Secondary (0x100) and supplementary (0x800) alignments are skipped so that each read counts
    once. Reads without the tag get a null ``tail_length``.

    Raises
    ------
    ValueError
        If a line has fewer than 11 fields, a ``pt`` tag is not an integer, or a read has more than
        one primary alignment.
    """
    read_ids: list[str] = []
    tails: list[int | None] = []
    seen: set[str] = set()
    for number, line in enumerate(lines, start=1):
        line = line.rstrip("\n")
        if not line or line.startswith("@"):
            continue
        fields = line.split("\t")
        if len(fields) < 11:
            raise ValueError(f"line {number}: not a SAM record ({len(fields)} fields)")
        if int(fields[1]) & 0x900:
            continue
        name = fields[0]
        if name in seen:
            raise ValueError(f"read {name!r} has more than one primary alignment")
        seen.add(name)
        value = None
        for tag in fields[11:]:
            if tag.startswith("pt:"):
                kind, _, raw = tag[3:].partition(":")
                if kind != "i" or not raw.lstrip("-").isdigit():
                    raise ValueError(f"line {number}: pt tag is not an integer: {tag!r}")
                value = int(raw)
                break
        read_ids.append(name)
        tails.append(value)
    return pl.DataFrame(
        {"read_id": read_ids, "tail_length": tails},
        schema={"read_id": pl.Utf8, "tail_length": pl.Int64},
    )


def classify_reads(
    tails: pl.DataFrame,
    assignments: pl.DataFrame,
    chemistry: str = "cdna",
    ceiling_nuclear: float | None = None,
    ceiling_mito: float | None = None,
) -> pl.DataFrame:
    """Join tails to isoforms; label each read ``used``, ``failed``, ``zero`` or ``ceiling``.

    Ceilings default to those of ``chemistry`` (cDNA: 400 and 250 nt); values at or above the
    ceiling are censored. Reads of ``assignments`` without a row in ``tails`` are ``failed``.

    Raises
    ------
    ValueError
        If columns are missing, the chemistry is unknown, or a read is assigned to more than one
        isoform (keep unique assignments only).
    """
    if chemistry not in CHEMISTRY:
        raise ValueError(f"chemistry must be one of {sorted(CHEMISTRY)}")
    for name, table, cols in (
        ("tails", tails, ("read_id", "tail_length")),
        ("assignments", assignments, ("read_id", "isoform")),
    ):
        missing = [c for c in cols if c not in table.columns]
        if missing:
            raise ValueError(f"{name}: missing columns {missing}")
    if assignments["read_id"].is_duplicated().any():
        raise ValueError("a read is assigned to more than one isoform; keep unique assignments")
    if tails["read_id"].is_duplicated().any():
        raise ValueError("tails: a read appears more than once")
    default_nuclear, default_mito, _ = CHEMISTRY[chemistry]
    nuclear = default_nuclear if ceiling_nuclear is None else ceiling_nuclear
    mito = default_mito if ceiling_mito is None else ceiling_mito
    columns = ["read_id", "isoform"] + (["chrom"] if "chrom" in assignments.columns else [])
    reads = assignments.select(columns).join(
        tails.select("read_id", pl.col("tail_length").cast(pl.Int64)), on="read_id", how="left"
    )
    is_mito = (
        pl.col("chrom").cast(pl.Utf8).is_in(list(MITO_CONTIGS))
        if "chrom" in assignments.columns
        else pl.lit(False)
    )
    ceiling = (
        pl.when(is_mito)
        .then(pl.lit(mito, dtype=pl.Float64))
        .otherwise(pl.lit(nuclear, dtype=pl.Float64))
    )
    tail = pl.col("tail_length")
    reason = (
        pl.when(tail.is_null() | (tail < 0))
        .then(pl.lit("failed"))
        .when(tail == 0)
        .then(pl.lit("zero"))
        .when(ceiling.is_not_null() & (tail >= ceiling))
        .then(pl.lit("ceiling"))
        .otherwise(pl.lit("used"))
    )
    return reads.with_columns(reason.alias("reason"), is_mito.alias("mitochondrial"))


def nrd0_bandwidth(values: np.ndarray) -> float:
    """Silverman's rule of thumb as R's ``bw.nrd0``: ``0.9 * min(sd, IQR / 1.34) * n^(-1/5)``."""
    x = np.asarray(values, dtype=float)
    if x.size < 2:
        raise ValueError("need at least two values for a bandwidth")
    hi = float(np.std(x, ddof=1))
    q75, q25 = np.percentile(x, [75, 25])
    lo = min(hi, float(q75 - q25) / 1.34)
    if not lo:
        lo = hi or abs(float(x[0])) or 1.0
    return 0.9 * lo * x.size ** (-0.2)


def density_mode(values: np.ndarray, bandwidth: float | None = None) -> tuple[float, float, float]:
    """Mode of a Gaussian kernel density on a 0.1 nt grid.

    Returns
    -------
    tuple[float, float, float]
        Mode, bandwidth used, and the height of the second local maximum relative to the highest
        (0 when the density has one peak).
    """
    x = np.asarray(values, dtype=float)
    h = nrd0_bandwidth(x) if bandwidth is None else float(bandwidth)
    if not np.isfinite(h) or h <= 0:
        raise ValueError("bandwidth must be positive and finite")
    support, weights = np.unique(x, return_counts=True)
    lower = max(0.0, support[0] - 3 * h)
    grid = np.arange(lower, support[-1] + 3 * h + GRID_STEP, GRID_STEP)
    density = np.zeros_like(grid)
    for start in range(0, grid.size, 2048):
        block = grid[start : start + 2048, None]
        density[start : start + 2048] = (
            np.exp(-0.5 * ((block - support[None, :]) / h) ** 2) @ weights
        )
    top = int(np.argmax(density))
    interior = (density[1:-1] > density[:-2]) & (density[1:-1] >= density[2:])
    peaks = np.sort(density[1:-1][interior])[::-1]
    ratio = float(peaks[1] / peaks[0]) if peaks.size > 1 else 0.0
    return float(round(grid[top], 1)), float(h), ratio


def summarize_tails(
    tails: pl.DataFrame,
    assignments: pl.DataFrame,
    chemistry: str = "cdna",
    min_reads: int = MIN_READS,
    ceiling_nuclear: float | None = None,
    ceiling_mito: float | None = None,
    review_below: float | None = None,
    bandwidth: float | None = None,
) -> pl.DataFrame:
    """Per isoform: excluded reads by reason, and the density mode of the tails that remain.

    Returns
    -------
    pl.DataFrame
        ``isoform``, ``n_reads``, ``n_failed``, ``n_zero``, ``n_ceiling``, ``n_used``,
        ``mode_nt``, ``bandwidth_nt``, ``second_peak_ratio``, ``near_floor`` (mode below
        ``review_below``: 6 nt for cDNA, 20 nt for direct RNA by default) and ``status``
        (``summarized`` or ``too_few_reads``; the mode is null for the latter).
    """
    if min_reads < 2:
        raise ValueError("min_reads must be at least 2")
    reads = classify_reads(tails, assignments, chemistry, ceiling_nuclear, ceiling_mito)
    floor = CHEMISTRY[chemistry][2] if review_below is None else float(review_below)
    rows = []
    for (isoform,), part in reads.group_by("isoform", maintain_order=True):
        reasons = part["reason"]
        used = part.filter(pl.col("reason") == "used")["tail_length"].to_numpy()
        row = {
            "isoform": isoform,
            "n_reads": part.height,
            "n_failed": int((reasons == "failed").sum()),
            "n_zero": int((reasons == "zero").sum()),
            "n_ceiling": int((reasons == "ceiling").sum()),
            "n_used": int(used.size),
            "mode_nt": None,
            "bandwidth_nt": None,
            "second_peak_ratio": None,
            "near_floor": None,
            "status": "too_few_reads",
        }
        if used.size >= min_reads:
            mode, h, ratio = density_mode(used, bandwidth)
            row.update(
                mode_nt=mode,
                bandwidth_nt=h,
                second_peak_ratio=ratio,
                near_floor=mode < floor,
                status="summarized",
            )
        rows.append(row)
    schema = {
        "isoform": pl.Utf8,
        "n_reads": pl.Int64,
        "n_failed": pl.Int64,
        "n_zero": pl.Int64,
        "n_ceiling": pl.Int64,
        "n_used": pl.Int64,
        "mode_nt": pl.Float64,
        "bandwidth_nt": pl.Float64,
        "second_peak_ratio": pl.Float64,
        "near_floor": pl.Boolean,
        "status": pl.Utf8,
    }
    return pl.DataFrame(rows, schema=schema)
