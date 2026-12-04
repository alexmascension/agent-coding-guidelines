"""Recipe: design-based gene filter, pydeseq2 DE with a standard results table, and VST.

Guidelines: ``RNASEQ_BULK_GUIDELINES.md`` §5 (filtering), §6 (VST), §8 (differential expression);
used by
``recipes/scrnaseq/pseudobulk.py`` for ``SCRNASEQ_GUIDELINES.md`` §10.

Procedure
---------
1. ``filter_genes``: keep genes with at least ``min_count`` counts in at least as many samples as
   the smallest
   **observed** group of ``group_col``. The rule depends on group sizes only.
2. ``run_deseq2``: ``pydeseq2`` with the given design; Wald test for one two-level contrast of a
   main effect,
   optionally against a minimum effect ``lfc_null`` (``alt_hypothesis="greaterAbs"``, the DESeq2
   ``lfcThreshold``
   test). Returns unshrunken and shrunken log fold changes in the column names of the guide.
   Meta-analyses use the
   unshrunken estimates and their standard errors (``META_ANALYSIS_GUIDELINES.md``).
   Shrinkage is fitted on the outlier-replaced counts for refitted genes (``shrink_lfc``), and the
   shrunken estimates are checked against the unshrunken ones (``shrinkage_problems``).
3. ``vst``: variance-stabilized matrix for exploration, ``use_design=False`` by default (QC).

Input contract
--------------
Counts are non-negative, finite and within the int64 range. Integers are checked exactly (no
tolerance). Non-integer values are accepted only with ``allow_non_integer=True``, for
``lengthScaledTPM`` counts from tximport (rounded, as DESeq2 users do); normalized or transformed
values MUST NOT be
passed: rounding does not make them counts.

Limits of ``pydeseq2`` 0.5
--------------------------
No likelihood-ratio test (use DESeq2 in R for factors with several levels or time courses); no
gene-level offsets
(import Salmon with ``lengthScaledTPM``); shrinkage only for a main-effect coefficient of the
treatment-coded design,
so designs with interactions involving the contrasted variable are rejected here.

Shrinkage after outlier replacement
-----------------------------------
With at least ``min_replicates`` (7) samples per cell of the design, ``deseq2()`` replaces counts
with a large Cook's distance and refits dispersions and log fold changes of those genes on the
replaced counts, but keeps the original counts in ``dds.X``. ``pydeseq2`` 0.5 to 0.7.0 shrinks on
``dds.X``, so a refitted gene pairs its outlier with a dispersion fitted without it, and the
shrunken log fold change can be large and of opposite sign to the unshrunken one (DESeq2
GitHub issue #136; fixed in PyDESeq2 by commit 09966e1, PR #565). ``shrink_lfc`` fits those genes
on the replaced counts unless the installed ``pydeseq2`` already does (``PYDESEQ2_SHRINK_FIX``).
"""

import logging
from importlib.metadata import version as installed_version

import numpy as np
import pandas as pd
import polars as pl
from packaging.version import Version
from pydeseq2.dds import DeseqDataSet
from pydeseq2.ds import DeseqStats

logger = logging.getLogger(__name__)

MIN_COUNT = 10
INT64_LIMIT = 2.0**63  # smallest float that does not fit in int64
# First pydeseq2 release that shrinks refitted genes on their replaced counts (scverse/PyDESeq2
# commit 09966e1, PR #565). None while no release contains it: shrink_lfc then fits them itself.
# TODO: set to that release once it is published (after 0.7.0) and widen the ``bulk`` pin.
PYDESEQ2_SHRINK_FIX: str | None = None
SHRINK_TOLERANCE = 0.01  # log2 units; shrinkage may not grow |LFC| or change its sign beyond this
RESULT_COLUMNS = [
    "gene_id",
    "base_mean",
    "log2_fold_change",
    "lfc_se",
    "log2_fold_change_shrunk",
    "stat",
    "p_value",
    "p_adjusted",
    "contrast",
]


def filter_genes(
    counts: pd.DataFrame, metadata: pd.DataFrame, group_col: str, min_count: int = MIN_COUNT
) -> pd.Index:
    """Return genes passing the design-based filter.

    Parameters
    ----------
    counts : pd.DataFrame
        Samples x genes, raw counts.
    metadata : pd.DataFrame
        Samples x variables, same index as ``counts``.
    group_col : str
        Column defining the groups of the design (e.g. condition).
    min_count : int
        Minimum count per sample.

    Returns
    -------
    pd.Index
        Genes kept.

    Raises
    ------
    ValueError
        If indices differ, metadata is empty, or fewer than two groups are observed.
    """
    if metadata.empty or not counts.index.equals(metadata.index):
        raise ValueError(
            "counts and metadata must be non-empty with the same sample index, in the same order"
        )
    group_sizes = (
        metadata[group_col].astype(str).value_counts()
    )  # observed levels only (unused categories dropped)
    if group_sizes.size < 2:
        raise ValueError(
            f"fewer than two observed groups in {group_col!r}: {group_sizes.to_dict()}"
        )
    n_required = int(group_sizes.min())
    keep = (counts >= min_count).sum(axis=0) >= n_required
    logger.info(
        f"gene filter: {int(keep.sum())}/{keep.size} genes"
        f" (>= {min_count} counts in >= {n_required} samples)"
    )
    return counts.columns[keep.to_numpy()]


def validated_counts(counts: pd.DataFrame, allow_non_integer: bool = False) -> pd.DataFrame:
    """Return integer counts after checking that the input is a count matrix.

    The integer check is exact (no relative or absolute tolerance): float storage represents
    integer counts exactly (float64 up to 2**53), so any fractional part means the values are not
    counts. ``allow_non_integer=True`` rounds them (``lengthScaledTPM`` only).

    Raises
    ------
    ValueError
        If values are negative or non-finite, at or above 2**63 (outside the int64 range), or
        non-integer while ``allow_non_integer`` is False.
    """
    values = counts.to_numpy(dtype=float)
    if not np.all(np.isfinite(values)) or np.any(values < 0):
        raise ValueError("counts contain negative or non-finite values")
    if np.any(values >= INT64_LIMIT):
        raise ValueError(f"counts at or above 2**63 ({INT64_LIMIT:.3g}) do not fit in int64")
    if not allow_non_integer:
        fractional = values != np.round(values)
        if fractional.any():
            raise ValueError(
                f"non-integer counts ({int(fractional.sum())} values, e.g. "
                f"{values[fractional][0]!r}); pass allow_non_integer=True only for "
                "lengthScaledTPM counts"
            )
    return counts.round().astype(np.int64)


def coefficient_name(design_columns: list[str], variable: str, tested: str) -> str:
    """Exact formulaic name of the treatment-coded coefficient ``variable[T.tested]``.

    Raises
    ------
    ValueError
        If the coefficient is absent or the variable takes part in an interaction.
    """
    interactions = [
        c
        for c in design_columns
        if ":" in c and any(part.startswith(f"{variable}[") for part in c.split(":"))
    ]
    if interactions:
        raise ValueError(
            f"{variable!r} is in interactions {interactions}; specify the contrast in R (DESeq2)"
        )
    name = f"{variable}[T.{tested}]"
    if name not in design_columns:
        raise ValueError(f"coefficient {name!r} not in the design matrix columns {design_columns}")
    return name


def run_deseq2(
    counts: pd.DataFrame,
    metadata: pd.DataFrame,
    design: str,
    contrast: tuple[str, str, str],
    lfc_null: float = 0.0,
    alpha: float = 0.05,
    n_cpus: int = 1,
    shrink: bool = True,
    allow_non_integer: bool = False,
) -> tuple[pl.DataFrame, DeseqDataSet]:
    """Fit pydeseq2 and return the standard results table for one Wald contrast.

    Parameters
    ----------
    counts : pd.DataFrame
        Samples x genes counts, already filtered (see module docstring for the input contract).
    metadata : pd.DataFrame
        Samples x covariates. Numeric columns enter the design as slopes; string or categorical
        columns as factors.
    design : str
        Formula, e.g. ``"~ batch + sex + age + condition"``.
    contrast : tuple[str, str, str]
        ``(variable, tested_level, reference_level)``; the reference becomes the first level of
        ``variable``.
    lfc_null : float
        Minimum absolute log2 fold change tested (0 tests for any change).
    alpha : float
        FDR level used by independent filtering.
    n_cpus : int
        CPUs for pydeseq2.
    shrink : bool
        Whether to add apeGLM-type shrunken log fold changes.
    allow_non_integer : bool
        Accept non-integer counts (``lengthScaledTPM``) and round them.

    Returns
    -------
    results : pl.DataFrame
        Columns ``RESULT_COLUMNS`` (``gene_symbol`` is added by the caller from the annotation).
    dds : DeseqDataSet
        Fitted object (for VST or further contrasts).

    Raises
    ------
    ValueError
        If there are no genes, the counts violate the input contract, a covariate has missing
        values, or a level is absent.
    """
    variable, tested, reference = contrast
    if counts.shape[1] == 0:
        raise ValueError("no genes to test: the gene filter kept none")
    integer_counts = validated_counts(counts, allow_non_integer)
    metadata = metadata.copy()
    if metadata.isna().any().any():
        raise ValueError(
            f"metadata has missing values in {metadata.columns[metadata.isna().any()].to_list()}"
        )
    present = set(metadata[variable].astype(str))
    if not {tested, reference} <= present:
        raise ValueError(
            f"levels {tested!r} and {reference!r} must be present in {variable!r}; found {present}"
        )
    levels = [reference] + sorted(present - {reference})
    metadata[variable] = pd.Categorical(
        metadata[variable].astype(str), categories=levels
    )  # reference level first
    dds = DeseqDataSet(
        counts=integer_counts, metadata=metadata, design=design, n_cpus=n_cpus, quiet=True
    )
    coeff = (
        coefficient_name(list(dds.obsm["design_matrix"].columns), variable, tested)
        if shrink
        else None
    )
    dds.deseq2()
    stats = DeseqStats(
        dds,
        contrast=[variable, tested, reference],
        alpha=alpha,
        lfc_null=lfc_null,
        alt_hypothesis="greaterAbs" if lfc_null > 0 else None,
        n_cpus=n_cpus,
        quiet=True,
    )
    stats.summary()
    raw = stats.results_df.copy()
    shrunk = pd.Series(np.nan, index=raw.index)
    if shrink:
        shrunk = shrink_lfc(stats, dds, coeff)
    results = pl.DataFrame(
        {
            "gene_id": raw.index.to_list(),
            "base_mean": raw["baseMean"].to_numpy(),
            "log2_fold_change": raw["log2FoldChange"].to_numpy(),
            "lfc_se": raw["lfcSE"].to_numpy(),
            "log2_fold_change_shrunk": shrunk.reindex(raw.index).to_numpy(),
            "stat": raw["stat"].to_numpy(),
            "p_value": raw["pvalue"].to_numpy(),
            "p_adjusted": raw["padj"].to_numpy(),
            "contrast": f"{variable}_{tested}_vs_{reference}",
        }
    )
    if shrink:
        problems = shrinkage_problems(results, alpha)
        if problems["sign_flips"] or problems["larger_magnitude"]:
            logger.warning(
                f"shrinkage check: {problems['sign_flips']} genes with a shrunken log fold change"
                f" of opposite sign to the unshrunken one ({problems['sign_flips_significant']}"
                f" with p_adjusted < {alpha}), {problems['larger_magnitude']} with a larger"
                f" magnitude (tolerance {SHRINK_TOLERANCE}); do not rank or plot by"
                " log2_fold_change_shrunk until explained (RNASEQ_BULK_GUIDELINES.md BULK-DE-003)"
            )
    return results.select(RESULT_COLUMNS), dds


def shrink_uses_replaced_counts() -> bool:
    """Whether the installed ``pydeseq2`` shrinks refitted genes on their replaced counts."""
    if PYDESEQ2_SHRINK_FIX is None:
        return False
    return Version(installed_version("pydeseq2")) >= Version(PYDESEQ2_SHRINK_FIX)


def shrink_lfc(stats: DeseqStats, dds: DeseqDataSet, coeff: str) -> pd.Series:
    """Shrunken log2 fold changes, fitted on the outlier-replaced counts for refitted genes.

    When ``deseq2()`` refitted genes after replacing outliers and the installed ``pydeseq2`` does
    not shrink on the replaced counts, the replaced counts of those genes are put in ``dds.X`` for
    the duration of ``lfc_shrink`` and the original counts are restored afterwards. Genes whose
    counts became all zero after replacement keep a log fold change of 0, as in ``summary()``.
    Genes without refitting are fitted on their original counts, so results are unchanged when no
    count was replaced.

    Parameters
    ----------
    stats : DeseqStats
        Statistics object after ``summary()``.
    dds : DeseqDataSet
        The fitted dataset of ``stats``.
    coeff : str
        Coefficient to shrink.

    Returns
    -------
    pd.Series
        Shrunken log2 fold changes indexed by gene.
    """
    refitted = dds.var.get("refitted", pd.Series(False, index=dds.var_names))
    patch = bool(refitted.any()) and not shrink_uses_replaced_counts()
    original = dds.X
    if patch:
        replaced = np.array(original, copy=True)
        columns = dds.var_names.get_indexer(dds.counts_to_refit.var_names)
        replaced[:, columns] = np.asarray(dds.counts_to_refit.X)
        dds.X = replaced
        logger.info(
            f"shrinkage: {int(refitted.sum())} genes refitted after outlier replacement are shrunk"
            " on their replaced counts"
        )
    try:
        stats.lfc_shrink(coeff=coeff)
    finally:
        if patch:
            dds.X = original
    shrunk = stats.results_df["log2FoldChange"].copy()
    if patch:
        all_zero = [g for g in getattr(dds, "new_all_zeroes_genes", []) if g in shrunk.index]
        shrunk.loc[all_zero] = 0.0
    return shrunk


def shrinkage_problems(
    results: pl.DataFrame, alpha: float = 0.05, tolerance: float = SHRINK_TOLERANCE
) -> dict[str, int]:
    """Count genes whose shrunken log fold change contradicts the unshrunken estimate.

    Shrinkage towards zero cannot change the sign of an estimate or increase its magnitude
    (``STATISTICS_GUIDELINES.md`` STAT-EFF-006); either, beyond ``tolerance``, points to a fit on
    different data than the test (e.g. original counts after outlier replacement) or a failed fit.

    Parameters
    ----------
    results : pl.DataFrame
        Table with ``log2_fold_change``, ``log2_fold_change_shrunk`` and ``p_adjusted``.
    alpha : float
        Level for counting significant genes.
    tolerance : float
        Absolute tolerance in log2 units.

    Returns
    -------
    dict[str, int]
        ``sign_flips`` (both estimates beyond ``tolerance`` from zero, opposite signs),
        ``sign_flips_significant`` (of those, ``p_adjusted < alpha``) and ``larger_magnitude``
        (``|shrunk| > |unshrunk| + tolerance``). Genes with a missing estimate are not counted.
    """
    table = results.select("log2_fold_change", "log2_fold_change_shrunk", "p_adjusted")
    mle = table["log2_fold_change"].to_numpy().astype(float)
    shrunk = table["log2_fold_change_shrunk"].to_numpy().astype(float)
    padj = table["p_adjusted"].to_numpy().astype(float)
    finite = np.isfinite(mle) & np.isfinite(shrunk)
    flips = (
        finite
        & (np.abs(mle) > tolerance)
        & (np.abs(shrunk) > tolerance)
        & (np.sign(mle) != np.sign(shrunk))
    )
    larger = finite & (np.abs(shrunk) > np.abs(mle) + tolerance)
    return {
        "sign_flips": int(flips.sum()),
        "sign_flips_significant": int((flips & (padj < alpha)).sum()),
        "larger_magnitude": int(larger.sum()),
    }


def vst(dds: DeseqDataSet, use_design: bool = False) -> pd.DataFrame:
    """Variance-stabilized expression (samples x genes) from a pydeseq2 object."""
    dds.vst(use_design=use_design)
    return pd.DataFrame(dds.layers["vst_counts"], index=dds.obs_names, columns=dds.var_names)
