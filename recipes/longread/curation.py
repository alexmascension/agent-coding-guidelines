"""Recipe: the curation loss table and the expression filter with subgroup recurrence.

Guideline: ``RNASEQ_LONGREAD_GUIDELINES.md`` §7.

* ``LRRNA-IQC-005``: count the models that enter and leave each curation step (raw,
  artefact-filtered, rescued, expression-filtered) by structural category, with mono-exonic models
  in their own rows (``LRRNA-ASM-009``). :func:`attrition_table` takes one classification table
  per step, in order.
* ``LRRNA-IQC-007``: a whole-transcriptome filter of median CPM above 1 across samples hides
  isoforms restricted to a subgroup (30 CPM in two of ten donors has median 0).
  :func:`expression_filter` also tests recurrence above the threshold in at least ``min_samples``
  samples of one group and
  labels each isoform ``robust``, ``subgroup`` or ``below``; :func:`threshold_sensitivity` repeats
  it over several thresholds, because results must be shown to be stable to the threshold.

Inputs
------
* Classification tables (SQANTI3 ``*_classification.txt`` read with :func:`read_classification`,
  or any table with ``isoform``, ``structural_category`` and ``exons``). Category names may be
  SQANTI3's (``full-splice_match``) or their abbreviations (``FSM``).
* Counts: one row per isoform, column ``isoform`` plus one column per sample, non-negative. Use
  unique-read counts as in SALRR [Kouam 2026]; the guide's threshold applies to them.
* Samples: columns ``sample`` and the group column (e.g. ``diagnosis``).

Defaults and their source
-------------------------
``MIN_CPM = 1.0`` (median CPM above 1 [Kouam 2026; Aguzzoli Heberle 2024]; depth-dependent, a
placeholder until the pilot calibrates it, ``LRRNA-DES-008``). ``MIN_SAMPLES = 2``: one sample is
a candidate, not a finding (``LRRNA-DES-002``), so recurrence needs at least two. CPM uses the
column totals of the counts table unless library sizes are given; the denominator is returned.

Limits
------
The expression filter does not apply the technical filters of ``LRRNA-IQC-002``; run it on the
models that passed them. A subgroup label is a candidate for follow-up with per-donor evidence,
not a finding.
"""

from collections.abc import Mapping, Sequence

import numpy as np
import polars as pl

MIN_CPM = 1.0
MIN_SAMPLES = 2

CATEGORY_ALIASES = {
    "full-splice_match": "FSM",
    "fsm": "FSM",
    "incomplete-splice_match": "ISM",
    "ism": "ISM",
    "novel_in_catalog": "NIC",
    "nic": "NIC",
    "novel_not_in_catalog": "NNC",
    "nnc": "NNC",
    "genic": "genic",
    "genic_intron": "genic_intron",
    "antisense": "antisense",
    "fusion": "fusion",
    "intergenic": "intergenic",
    "moreJunctions": "moreJunctions",
}
CATEGORY_ORDER = (
    "FSM",
    "ISM",
    "NIC",
    "NNC",
    "genic",
    "genic_intron",
    "antisense",
    "fusion",
    "intergenic",
    "moreJunctions",
)
STATUSES = ("robust", "subgroup", "below")


def read_classification(path: str) -> pl.DataFrame:
    """Read a SQANTI3 classification file: ``isoform``, ``structural_category`` and ``exons``.

    Raises
    ------
    ValueError
        If the file lacks one of those columns.
    """
    table = pl.read_csv(path, separator="\t", infer_schema_length=10000)
    _require(table, ("isoform", "structural_category", "exons"), path)
    return table.select("isoform", "structural_category", "exons")


def _require(table: pl.DataFrame, columns: Sequence[str], name: str) -> None:
    missing = [c for c in columns if c not in table.columns]
    if missing:
        raise ValueError(f"{name}: missing columns {missing}")


def _canonical_categories(table: pl.DataFrame, step: str) -> pl.DataFrame:
    _require(table, ("isoform", "structural_category", "exons"), f"step {step!r}")
    if table["isoform"].is_duplicated().any():
        raise ValueError(f"step {step!r}: an isoform appears more than once")
    exons = table["exons"]
    if exons.null_count() or not exons.dtype.is_integer() or (exons < 1).any():
        raise ValueError(f"step {step!r}: exons must be integers of at least 1")
    raw = table["structural_category"].cast(pl.Utf8)
    mapped = [CATEGORY_ALIASES.get(v) or CATEGORY_ALIASES.get(str(v).lower()) for v in raw]
    unknown = sorted({v for v, m in zip(raw, mapped, strict=True) if m is None})
    if unknown:
        raise ValueError(f"step {step!r}: unknown structural categories {unknown}")
    return table.select(
        pl.col("isoform").cast(pl.Utf8),
        pl.Series("category", mapped, dtype=pl.Utf8),
        pl.when(pl.col("exons") == 1)
        .then(pl.lit("mono-exonic"))
        .otherwise(pl.lit("multi-exonic"))
        .alias("exon_class"),
    )


def attrition_table(steps: Sequence[tuple[str, pl.DataFrame]]) -> pl.DataFrame:
    """Count models per step, structural category and exon class, with entries and exits.

    Parameters
    ----------
    steps : Sequence[tuple[str, pl.DataFrame]]
        Ordered ``(step name, classification table)`` pairs, e.g. raw, filtered, rescued,
        expression-filtered. A model is identified by ``isoform`` across steps; a model whose
        category changes between steps (rescue can reassign) is counted in its category at
        each step.

    Returns
    -------
    pl.DataFrame
        One row per step, category and exon class: ``n_models``; ``n_entered`` (models of the row
        absent from the previous step, e.g. rescued; equal to ``n_models`` at the first step);
        ``n_left`` (models of that category and exon class at the previous step that are absent
        from this one; 0 at the first step); ``n_reclassified_in`` and ``n_reclassified_out``
        (models present at both steps that moved into or out of the row's category or exon
        class). Each row balances: ``n_models`` equals the previous ``n_models`` plus entries and
        reclassifications in, minus exits and reclassifications out. Rows that are zero in every
        column are omitted.

    Raises
    ------
    ValueError
        If fewer than one step is given, step names repeat, or a table is malformed.
    """
    if not steps:
        raise ValueError("give at least one step")
    names = [name for name, _ in steps]
    if len(set(names)) != len(names):
        raise ValueError(f"step names repeat: {names}")
    rows = []
    previous = None
    for order, (name, table) in enumerate(steps):
        current = _canonical_categories(table, name)
        if previous is None:
            joined = current.with_columns(
                pl.lit(None, dtype=pl.Utf8).alias("prev_category"),
                pl.lit(None, dtype=pl.Utf8).alias("prev_exon_class"),
            )
        else:
            joined = current.join(
                previous.rename({"category": "prev_category", "exon_class": "prev_exon_class"}),
                on="isoform",
                how="left",
            )
        counts = joined.group_by("category", "exon_class").agg(
            pl.len().alias("n_models"),
            pl.col("prev_category").is_null().sum().alias("n_entered"),
            (
                pl.col("prev_category").is_not_null()
                & (
                    (pl.col("prev_category") != pl.col("category"))
                    | (pl.col("prev_exon_class") != pl.col("exon_class"))
                )
            )
            .sum()
            .alias("n_reclassified_in"),
        )
        if previous is None:
            left = pl.DataFrame(
                schema={"category": pl.Utf8, "exon_class": pl.Utf8, "n_left": pl.UInt32}
            )
            moved = pl.DataFrame(
                schema={
                    "category": pl.Utf8,
                    "exon_class": pl.Utf8,
                    "n_reclassified_out": pl.UInt32,
                }
            )
        else:
            left = (
                previous.join(current.select("isoform"), on="isoform", how="anti")
                .group_by("category", "exon_class")
                .agg(pl.len().alias("n_left"))
            )
            moved = (
                previous.join(current, on="isoform", how="inner", suffix="_now")
                .filter(
                    (pl.col("category") != pl.col("category_now"))
                    | (pl.col("exon_class") != pl.col("exon_class_now"))
                )
                .group_by("category", "exon_class")
                .agg(pl.len().alias("n_reclassified_out"))
            )
        keys = ["category", "exon_class"]
        step_rows = counts.join(left, on=keys, how="full", coalesce=True).join(
            moved, on=keys, how="full", coalesce=True
        )
        rows.append(
            step_rows.with_columns(
                pl.lit(name).alias("step"),
                pl.lit(order).alias("step_order"),
            )
        )
        previous = current
    table = pl.concat(rows, how="vertical_relaxed").with_columns(
        pl.col("n_models", "n_entered", "n_reclassified_in", "n_left", "n_reclassified_out")
        .fill_null(0)
        .cast(pl.Int64)
    )
    rank = {c: i for i, c in enumerate(CATEGORY_ORDER)}
    return (
        table.with_columns(
            pl.col("category").replace_strict(rank, return_dtype=pl.Int64).alias("_rank")
        )
        .sort("step_order", "_rank", "exon_class")
        .select(
            "step",
            "category",
            "exon_class",
            "n_models",
            "n_entered",
            "n_left",
            "n_reclassified_in",
            "n_reclassified_out",
        )
    )


def _cpm(counts: pl.DataFrame, library_sizes: Mapping[str, float] | None) -> tuple:
    _require(counts, ("isoform",), "counts")
    if counts["isoform"].is_duplicated().any():
        raise ValueError("counts: an isoform appears more than once")
    samples = [c for c in counts.columns if c != "isoform"]
    if not samples:
        raise ValueError("counts: no sample columns")
    values = counts.select(samples).to_numpy().astype(float)
    if not np.all(np.isfinite(values)) or np.any(values < 0):
        raise ValueError("counts must be finite and non-negative")
    if library_sizes is None:
        sizes = values.sum(axis=0)
        source = "column totals of the counts table"
    else:
        absent = [s for s in samples if s not in library_sizes]
        if absent:
            raise ValueError(f"library_sizes lacks samples {absent}")
        sizes = np.array([float(library_sizes[s]) for s in samples])
        source = "library_sizes"
    if not np.all(np.isfinite(sizes)) or np.any(sizes <= 0):
        raise ValueError("every sample needs a positive library size")
    return samples, values / sizes * 1e6, dict(zip(samples, sizes.tolist(), strict=True)), source


def expression_filter(
    counts: pl.DataFrame,
    samples: pl.DataFrame,
    group: str,
    min_cpm: float = MIN_CPM,
    min_samples: int = MIN_SAMPLES,
    library_sizes: Mapping[str, float] | None = None,
) -> tuple[pl.DataFrame, dict]:
    """Label isoforms robust (median CPM above ``min_cpm``), subgroup or below.

    Parameters
    ----------
    counts : pl.DataFrame
        ``isoform`` plus one column per sample (unique-read counts).
    samples : pl.DataFrame
        ``sample`` and the ``group`` column; every count column must be listed once.
    group : str
        Column of ``samples`` that defines the subgroups (e.g. diagnosis, region, cell type).
    min_cpm : float
        CPM threshold, compared strictly (above, as in the sources).
    min_samples : int
        Samples of one group above ``min_cpm`` needed for the ``subgroup`` label (at least 2).
    library_sizes : Mapping[str, float] | None
        Denominators per sample; default: column totals of ``counts``.

    Returns
    -------
    tuple[pl.DataFrame, dict]
        Per isoform: ``median_cpm``, ``n_samples_above``, ``best_group`` and
        ``n_above_in_best_group`` (the group with most samples above, ties by name), ``status``.
        The dict records the threshold, ``min_samples``, group sizes, the denominators and their
        source.

    Raises
    ------
    ValueError
        If ``min_samples`` is below 2, no group has ``min_samples`` samples, samples are missing,
        duplicated or unassigned, or counts are invalid.
    """
    if min_samples < 2:
        raise ValueError(
            "min_samples must be at least 2: one sample is a candidate (LRRNA-DES-002)"
        )
    if not np.isfinite(min_cpm) or min_cpm < 0:
        raise ValueError("min_cpm must be finite and non-negative")
    _require(samples, ("sample", group), "samples")
    if samples["sample"].is_duplicated().any():
        raise ValueError("samples lists a sample more than once")
    if samples[group].null_count():
        raise ValueError(f"samples: missing values in {group!r}")
    names, cpm, sizes, source = _cpm(counts, library_sizes)
    meta = dict(zip(samples["sample"].cast(pl.Utf8), samples[group].cast(pl.Utf8), strict=True))
    unassigned = [s for s in names if s not in meta]
    if unassigned:
        raise ValueError(f"count columns not in samples: {unassigned}")
    groups = sorted({meta[s] for s in names})
    group_sizes = {g: sum(meta[s] == g for s in names) for g in groups}
    if max(group_sizes.values()) < min_samples:
        raise ValueError(
            f"no group has {min_samples} samples ({group_sizes}); the subgroup test cannot pass"
        )
    above = cpm > min_cpm
    per_group = np.column_stack(
        [above[:, [i for i, s in enumerate(names) if meta[s] == g]].sum(axis=1) for g in groups]
    )
    best = per_group.argmax(axis=1)
    n_best = per_group.max(axis=1)
    median = np.median(cpm, axis=1)
    status = np.where(
        median > min_cpm, "robust", np.where(n_best >= min_samples, "subgroup", "below")
    )
    result = pl.DataFrame(
        {
            "isoform": counts["isoform"].cast(pl.Utf8),
            "median_cpm": median,
            "n_samples_above": above.sum(axis=1).astype(np.int64),
            "best_group": [groups[i] for i in best],
            "n_above_in_best_group": n_best.astype(np.int64),
            "status": status,
        }
    )
    record = {
        "min_cpm": float(min_cpm),
        "comparison": "strictly above",
        "min_samples": int(min_samples),
        "group": group,
        "group_sizes": group_sizes,
        "library_sizes": sizes,
        "library_size_source": source,
    }
    return result, record


def threshold_sensitivity(
    counts: pl.DataFrame,
    samples: pl.DataFrame,
    group: str,
    thresholds: Sequence[float] = (0.5, 1.0, 2.0, 5.0),
    min_samples: int = MIN_SAMPLES,
    library_sizes: Mapping[str, float] | None = None,
    categories: pl.DataFrame | None = None,
) -> pl.DataFrame:
    """Count isoforms per status at each CPM threshold, optionally per structural category.

    ``categories`` is a classification table (see :func:`attrition_table`) of the same isoforms;
    isoforms without a category are counted as ``unclassified``.

    Returns
    -------
    pl.DataFrame
        ``min_cpm``, (``category``, ``exon_class``), ``status`` and ``n_isoforms``, with zeros for
        statuses that no isoform reached.
    """
    if not thresholds:
        raise ValueError("give at least one threshold")
    keys = ["min_cpm", "status"]
    labels = None
    if categories is not None:
        labels = _canonical_categories(categories, "categories")
        keys = ["min_cpm", "category", "exon_class", "status"]
    parts = []
    for threshold in thresholds:
        result, _ = expression_filter(
            counts, samples, group, float(threshold), min_samples, library_sizes
        )
        result = result.with_columns(pl.lit(float(threshold)).alias("min_cpm"))
        if labels is not None:
            result = result.join(labels, on="isoform", how="left").with_columns(
                pl.col("category").fill_null("unclassified"),
                pl.col("exon_class").fill_null("unclassified"),
            )
        parts.append(result)
    stacked = pl.concat(parts)
    observed = stacked.group_by(keys).agg(pl.len().alias("n_isoforms"))
    frame = stacked.select([k for k in keys if k != "status"]).unique()
    grid = frame.join(pl.DataFrame({"status": list(STATUSES)}), how="cross")
    order = {s: i for i, s in enumerate(STATUSES)}
    return (
        grid.join(observed, on=keys, how="left")
        .with_columns(
            pl.col("n_isoforms").fill_null(0).cast(pl.Int64),
            pl.col("status").replace_strict(order, return_dtype=pl.Int64).alias("_order"),
        )
        .sort([k for k in keys if k != "status"] + ["_order"])
        .drop("_order")
    )
