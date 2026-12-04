"""Recipe: gene-group flags, nuclear fraction and adaptive per-capture cell filters.

Guideline: ``SCRNASEQ_GUIDELINES.md`` §4.1 (cell calling, nuclear fraction) and §4.2 (cell-level
filters, ``SC-QC-003``, ``SC-QC-015``, ``SC-QC-017``).

Procedure
---------
1. ``flag_gene_groups``: ``var["mt"]`` from the chromosome in the annotation (never from a symbol
   prefix); ``var["ribo"]`` and ``var["hb"]`` from explicit species-specific ID lists stored in
   the project. Targeted panels without mitochondrial genes pass ``require_mito=False``.
2. ``add_nuclear_fraction``: ``obs["nuclear_fraction"] = unspliced / (spliced + unspliced)`` from
   the STARsolo ``Velocyto`` layers.
3. ``qc_metrics`` on the raw ``counts`` layer (``SCRNASEQ_GUIDELINES.md`` §1.1 states the layer of
   each step): log1p total counts, log1p genes detected, mitochondrial fraction and the fraction of
   counts in the 20 most expressed genes of each cell (``top20_fraction``).
4. ``mad_outlier_flags``: per capture, flags cells more than ``n`` scaled MADs from the capture
   median. The MAD is scaled by 1.4826 so that it estimates the SD under normality: 5 scaled MADs
   = 7.41 unscaled MADs. Directions and scales:

   * log total counts and log genes detected: both tails;
   * mitochondrial fraction: upper tail only, on the logit scale
     (``logit(clip(f, MITO_LOGIT_EPS, 1 - MITO_LOGIT_EPS))``, after checking that every finite
     fraction lies in [0, 1], so percentages are refused rather than clipped), and a cell is
     flagged only when it is beyond the MAD threshold *and* above ``mito_floor`` (the project's
     floor for its tissue and assay);
   * fraction of counts in the top 20 genes: both tails;
   * nuclear fraction: lower tail.
5. ``mixture_outlier_flags`` (``SC-QC-017``), for captures where log total counts or log genes
   detected is bimodal: a per-capture Gaussian mixture on both metrics, its number of components
   chosen by ICL, replaces the count and gene thresholds of step 4. Lower-tail cells are flagged
   for removal; upper-tail cells are marked for review with the doublets, not removed.
   ``plot_mixture_qc`` draws the per-capture histogram by component with the flagged cells.
6. ``flagged_fraction_by_cluster``: after the first clustering, the fraction of cells flagged by
   each metric in each cluster, with the clusters that lose a much larger fraction than the others
   marked for inspection (``SC-QC-015``).

Policies that the caller sees in the report
-------------------------------------------
* **Non-finite values** (e.g. nuclear fraction of a barcode with no spliced or unspliced reads)
  cannot be evaluated: they are flagged ``qc_invalid_<metric>``, never counted as passing.
  ``qc_fail = qc_outlier | qc_invalid``.
* **Minimum MAD** for the fraction metrics (mitochondrial, top-20, nuclear): when the scaled MAD
  is below ``MIN_SCALED_MAD`` (1.5 percentage points), the minimum is used and the report says
  ``mad_floor_applied``; with a MAD of 0 (mitochondrial fraction in nuclei) the threshold would
  otherwise sit on the median and flag every cell above it. For the mitochondrial fraction the
  upper threshold is at least the median fraction plus ``n`` x the minimum. A MAD of 0 in log
  total counts or log genes is reported as ``not_evaluated_mad_zero`` with a warning: inspect the
  capture.
* ``max_mito_fraction``, when given, is applied in every capture in addition to the MAD rule.
* Without ``mito_floor`` the mitochondrial rule uses the MAD threshold alone, and the report says
  ``evaluated_no_floor``: the guide asks the project to state a floor.

Defaults
--------
``N_MADS_COUNTS = 5``, ``N_MADS_TOP20 = 5`` and ``N_MADS_MITO = 3`` are within the 3-5 range of the
guide; projects state their own values. ``N_SD_MIXTURE = 5``, ``MIXTURE_COMPONENTS = (1, 2, 3)``,
``MIXTURE_N_INIT = 5``, ``MIXTURE_SEED = 0``, ``MIXTURE_MIN_WEIGHT = 0.05`` and
``MIXTURE_MAX_SPREAD = 2`` follow ``SC-QC-017`` (one to three components, several
initializations, a fixed seed, the weight and spread for a component to count as a population);
``MIXTURE_MIN_CELLS = 100`` is a recipe default, below
which a mixture of up to three full-covariance components is poorly determined.
``CLUSTER_INSPECT_RATIO = 2`` and
``CLUSTER_INSPECT_MIN_DIFF = 0.05`` (a cluster is marked when its flagged fraction is at least
twice the median across clusters and at least 5 points above it) are project defaults: the guide
asks to inspect clusters that lose "a much larger fraction than the others" and gives no number.
"""

import logging
from dataclasses import dataclass

import anndata as ad
import numpy as np
import polars as pl
import scipy.sparse as sp
from scipy.stats import chi2
from sklearn.mixture import GaussianMixture

from recipes.common.gene_groups import default_gene_group
from recipes.common.gene_ids import MITOCHONDRIAL_CHROMOSOMES

logger = logging.getLogger(__name__)

N_MADS_COUNTS = 5
N_MADS_TOP20 = 5
N_MADS_MITO = 3
N_MADS_NUCLEAR = 3
MAD_SCALE = 1.4826  # makes the MAD a consistent estimator of the SD for normal data
MIN_SCALED_MAD = 0.015  # 1.5 percentage points: minimum MAD of fraction metrics (SC-QC-003)
FRACTION_METRICS = ("mito_fraction", "top20_fraction", "nuclear_fraction")
MITO_LOGIT_EPS = (
    1e-4  # pseudocount of the logit transform: fractions are clipped to [eps, 1 - eps]
)
TOP_N_GENES = 20
CLUSTER_INSPECT_RATIO = 2.0
CLUSTER_INSPECT_MIN_DIFF = 0.05
N_SD_MIXTURE = 5.0  # k of SC-QC-017, in SD units (comparable to N_MADS_COUNTS)
MIXTURE_COMPONENTS = (1, 2, 3)
MIXTURE_N_INIT = 5
MIXTURE_SEED = 0
MIXTURE_MIN_CELLS = 100  # below this many finite cells a capture is not evaluated
MIXTURE_MIN_WEIGHT = 0.05  # SC-QC-017: lighter components are not populations
MIXTURE_MAX_SPREAD = 2.0  # SC-QC-017: nor are components this many times broader than the heaviest
MIXTURE_SELECTION_SCHEMA = {
    "capture": pl.Utf8,
    "n_components": pl.Int64,
    "bic": pl.Float64,
    "entropy": pl.Float64,
    "icl": pl.Float64,
    "selected": pl.Boolean,
    "status": pl.Utf8,
    "n_cells": pl.Int64,
    "n_sd": pl.Float64,
    "seed": pl.Int64,
}
MIXTURE_COMPONENT_SCHEMA = {
    "capture": pl.Utf8,
    "component": pl.Int64,
    "weight": pl.Float64,
    "mean_log1p_total_counts": pl.Float64,
    "mean_log1p_n_genes": pl.Float64,
    "n_assigned": pl.Int64,
    "n_flagged_low": pl.Int64,
    "n_flagged_high": pl.Int64,
    "spread_ratio": pl.Float64,
    "population": pl.Boolean,
    "chi2_quantile": pl.Float64,
    "n_sd": pl.Float64,
    "seed": pl.Int64,
}
REPORT_SCHEMA = {
    "capture": pl.Utf8,
    "metric": pl.Utf8,
    "median": pl.Float64,
    "scaled_mad": pl.Float64,
    "lower": pl.Float64,
    "upper": pl.Float64,
    "scale": pl.Utf8,
    "floor": pl.Float64,
    "status": pl.Utf8,
    "n_flagged": pl.Int64,
    "n_invalid": pl.Int64,
    "n_cells": pl.Int64,
}
CLUSTER_REPORT_SCHEMA = {
    "cluster": pl.Utf8,
    "metric": pl.Utf8,
    "n_cells": pl.Int64,
    "n_flagged": pl.Int64,
    "fraction": pl.Float64,
    "median_fraction": pl.Float64,
    "inspect": pl.Boolean,
}


def flag_gene_groups(
    adata: ad.AnnData,
    annotation: pl.DataFrame,
    ribosomal_ids: list[str] | None = None,
    haemoglobin_ids: list[str] | None = None,
    require_mito: bool = True,
    species: str | None = None,
) -> dict[str, int]:
    """Add boolean ``var`` columns ``mt``, ``ribo`` and ``hb`` (in place).

    Parameters
    ----------
    adata : ad.AnnData
        ``var_names`` are stable Ensembl IDs (``recipes.common.gene_ids.set_var_gene_ids``).
    annotation : pl.DataFrame
        Annotation table with ``gene_id`` and ``chromosome``.
    ribosomal_ids, haemoglobin_ids : list[str] | None
        ID lists of the project. When None and ``species`` is given, the lists shipped with the
        recipes are used (``recipes.common.gene_groups``, ``SC-QC-006``).
    require_mito : bool
        Raise if no mitochondrial gene is present (whole-transcriptome data); False for targeted
        panels.
    species : str | None
        ``"human"`` or ``"mouse"``, for the default ribosomal and haemoglobin lists.

    Returns
    -------
    dict[str, int]
        Number of genes flagged per group (``mt``, ``ribo``, ``hb``) and, for ``ribo`` and ``hb``,
        the number of listed genes absent from the matrix (``ribo_missing``, ``hb_missing``).

    Raises
    ------
    ValueError
        If ``require_mito`` and no mitochondrial gene is found (wrong annotation or chromosome
        naming).
    """
    mito_ids = set(
        annotation.filter(pl.col("chromosome").is_in(MITOCHONDRIAL_CHROMOSOMES))[
            "gene_id"
        ].to_list()
    )
    if species is not None:
        if ribosomal_ids is None:
            ribosomal_ids = default_gene_group(species, "ribosomal")
        if haemoglobin_ids is None:
            haemoglobin_ids = default_gene_group(species, "haemoglobin")
    adata.var["mt"] = adata.var_names.isin(mito_ids)
    counts = {"mt": int(adata.var["mt"].sum())}
    present = set(adata.var_names)
    for group, ids in (("ribo", ribosomal_ids), ("hb", haemoglobin_ids)):
        listed = set(ids or [])
        adata.var[group] = adata.var_names.isin(listed)
        counts[group] = int(adata.var[group].sum())
        missing = sorted(listed - present)
        counts[f"{group}_missing"] = len(missing)
        if not listed:
            logger.warning(f"no {group} gene list given; its fraction is not evaluated")
        elif counts[group] == 0:
            logger.warning(f"no {group} gene of the list is in the matrix; fraction not evaluated")
        if missing:
            logger.info(
                f"{len(missing)} {group} genes of the list absent from the matrix: {missing}"
            )
    if counts["mt"] == 0 and require_mito:
        raise ValueError(
            f"no mitochondrial genes found on chromosomes {MITOCHONDRIAL_CHROMOSOMES}"
        )
    logger.info(f"gene groups flagged: {counts}")
    return counts


def add_nuclear_fraction(
    adata: ad.AnnData, spliced: str = "spliced", unspliced: str = "unspliced"
) -> None:
    """Add ``obs["nuclear_fraction"]`` = unspliced / (spliced + unspliced); NaN if both are 0."""
    s = np.asarray(adata.layers[spliced].sum(axis=1)).ravel().astype(float)
    u = np.asarray(adata.layers[unspliced].sum(axis=1)).ravel().astype(float)
    total = s + u
    with np.errstate(invalid="ignore", divide="ignore"):
        adata.obs["nuclear_fraction"] = np.where(total > 0, u / total, np.nan)


def qc_metrics(adata: ad.AnnData, layer: str = "counts") -> None:
    """Add ``obs`` QC columns (in place).

    ``log1p_total_counts``, ``log1p_n_genes``, ``top20_fraction`` (fraction of the cell's counts in
    its ``TOP_N_GENES`` most expressed genes), ``ribo_fraction`` and ``hb_fraction`` when
    ``flag_gene_groups`` has run (NaN if the group has no gene in the matrix: not evaluated, not 0;
    diagnostics, not filters) and, if mitochondrial genes exist, ``mito_fraction``. Fractions of
    cells with no counts are NaN.
    """
    x = adata.layers[layer]
    x = x.tocsr() if sp.issparse(x) else np.asarray(x)
    total = np.asarray(x.sum(axis=1)).ravel().astype(float)
    n_genes = np.asarray((x > 0).sum(axis=1)).ravel().astype(float)
    adata.obs["log1p_total_counts"] = np.log1p(total)
    adata.obs["log1p_n_genes"] = np.log1p(n_genes)
    top = _top_n_counts(x, TOP_N_GENES)
    with np.errstate(invalid="ignore", divide="ignore"):
        adata.obs["top20_fraction"] = np.where(total > 0, top / total, np.nan)
    for group in ("ribo", "hb"):
        # diagnostics (SC-QC-006): NaN, never 0, when the group has no gene in the matrix
        if group in adata.var:
            columns = np.flatnonzero(adata.var[group].to_numpy())
            fraction = np.full(adata.n_obs, np.nan)
            if columns.size:
                counts = np.asarray(x[:, columns].sum(axis=1)).ravel().astype(float)
                with np.errstate(invalid="ignore", divide="ignore"):
                    fraction = np.where(total > 0, counts / total, np.nan)
            adata.obs[f"{group}_fraction"] = fraction
    if "mt" in adata.var and adata.var["mt"].any():
        mito = (
            np.asarray(x[:, np.flatnonzero(adata.var["mt"].to_numpy())].sum(axis=1))
            .ravel()
            .astype(float)
        )
        with np.errstate(invalid="ignore", divide="ignore"):
            adata.obs["mito_fraction"] = np.where(total > 0, mito / total, np.nan)


def _top_n_counts(x: sp.csr_matrix | np.ndarray, n: int) -> np.ndarray:
    """Sum of the ``n`` largest values of each row."""
    if not sp.issparse(x):
        values = np.asarray(x, dtype=float)
        if values.shape[1] <= n:
            return values.sum(axis=1)
        return np.partition(values, values.shape[1] - n, axis=1)[:, -n:].sum(axis=1)
    out = np.zeros(x.shape[0], dtype=float)
    for row in range(x.shape[0]):
        data = x.data[x.indptr[row] : x.indptr[row + 1]].astype(float)
        if data.size > n:
            data = np.partition(data, data.size - n)[-n:]
        out[row] = data.sum()
    return out


def _logit(fraction: np.ndarray) -> np.ndarray:
    clipped = np.clip(fraction, MITO_LOGIT_EPS, 1 - MITO_LOGIT_EPS)
    return np.log(clipped / (1 - clipped))


def _expit(value: float) -> float:
    return float(1 / (1 + np.exp(-value)))


def _median_scaled_mad(values: np.ndarray) -> tuple[float, float]:
    finite = values[np.isfinite(values)]
    if finite.size == 0:
        return float("nan"), float("nan")
    median = float(np.median(finite))
    return median, MAD_SCALE * float(np.median(np.abs(finite - median)))


def mad_outlier_flags(
    adata: ad.AnnData,
    capture_key: str,
    n_mads_counts: float = N_MADS_COUNTS,
    n_mads_mito: float = N_MADS_MITO,
    n_mads_nuclear: float | None = N_MADS_NUCLEAR,
    max_mito_fraction: float | None = None,
    mito_floor: float | None = None,
    n_mads_top20: float | None = N_MADS_TOP20,
    min_scaled_mad: float = MIN_SCALED_MAD,
) -> pl.DataFrame:
    """Flag per-capture outliers and non-evaluable values (in place).

    Adds ``obs["qc_outlier_<metric>"]``, ``obs["qc_invalid_<metric>"]``, ``obs["qc_outlier"]``,
    ``obs["qc_invalid"]`` and ``obs["qc_fail"]``. Requires ``qc_metrics`` (and
    ``add_nuclear_fraction`` unless ``n_mads_nuclear`` is None). A rule is skipped when its column
    is absent (e.g. ``mito_fraction`` in panels without mitochondrial genes).

    Parameters
    ----------
    adata : ad.AnnData
        Cells of one or more captures.
    capture_key : str
        ``obs`` column identifying the capture (library); thresholds are computed within each
        capture.
    n_mads_counts, n_mads_mito, n_mads_nuclear, n_mads_top20 : float
        Width of the accepted interval in scaled MADs; ``n_mads_nuclear=None`` or
        ``n_mads_top20=None`` skips that filter.
    max_mito_fraction : float | None
        Absolute upper limit for the mitochondrial fraction, applied in every capture (project
        value).
    mito_floor : float | None
        Fixed floor of the mitochondrial rule (project value for its tissue and assay): a cell is
        flagged on the MAD rule only if its fraction is also above the floor.
    min_scaled_mad : float
        Minimum scaled MAD of the fraction metrics (``FRACTION_METRICS``), as a proportion; the
        mitochondrial upper threshold is at least the median fraction plus ``n`` x this value.

    Returns
    -------
    pl.DataFrame
        One row per capture x metric (schema ``REPORT_SCHEMA``). ``median``, ``lower`` and
        ``upper`` are on the scale of the ``obs`` column (the mitochondrial threshold is
        back-transformed from the logit scale); ``scaled_mad`` is on ``scale``. ``status`` is
        ``evaluated``, ``evaluated_no_floor``, ``mad_floor_applied`` (fraction metrics whose MAD is
        below ``min_scaled_mad``), ``not_evaluated_mad_zero`` (log metrics with MAD 0) or
        ``not_evaluated_no_values`` (no finite value in the capture).

    Raises
    ------
    ValueError
        If a fraction metric (``FRACTION_METRICS``) has finite values outside [0, 1] (e.g.
        percentages): the logit clip would hide them.
    """
    rules = [
        ("log1p_total_counts", n_mads_counts, True, True),
        ("log1p_n_genes", n_mads_counts, True, True),
    ]
    if "mito_fraction" in adata.obs:
        rules.append(("mito_fraction", n_mads_mito, False, True))
    if n_mads_top20 is not None and "top20_fraction" in adata.obs:
        rules.append(("top20_fraction", n_mads_top20, True, True))
    if n_mads_nuclear is not None:
        rules.append(("nuclear_fraction", n_mads_nuclear, True, False))
    for metric, *_ in rules:
        if metric in FRACTION_METRICS:
            values = adata.obs[metric].to_numpy(dtype=float)
            outside = np.isfinite(values) & ((values < 0) | (values > 1))
            if outside.any():
                raise ValueError(
                    f"{metric}: {int(outside.sum())} values outside [0, 1]; pass fractions, not "
                    "percentages (SC-QC-003)"
                )
    outlier = {metric: np.zeros(adata.n_obs, dtype=bool) for metric, *_ in rules}
    invalid = {metric: np.zeros(adata.n_obs, dtype=bool) for metric, *_ in rules}
    captures = adata.obs[capture_key].astype(str).to_numpy()
    rows = []
    for capture in np.unique(captures):
        in_capture = captures == capture
        for metric, n_mads, use_lower, use_upper in rules:
            values = adata.obs[metric].to_numpy(dtype=float)[in_capture]
            finite = np.isfinite(values)
            is_mito = metric == "mito_fraction"
            is_fraction = metric in FRACTION_METRICS
            scale = "logit" if is_mito else ("log1p" if metric.startswith("log1p") else "linear")
            scaled = _logit(values) if is_mito else values
            median, mad = _median_scaled_mad(scaled)
            status = "evaluated"
            lower = upper = None
            if not finite.any():
                status = "not_evaluated_no_values"
            elif is_mito:
                median_fraction, _ = _median_scaled_mad(values)
                if np.isfinite(median_fraction):
                    # fraction scale: logit MAD rule, at least median + n x minimum MAD
                    from_logit = _expit(median + n_mads * mad) if mad > 0 else -np.inf
                    minimum = median_fraction + n_mads * min_scaled_mad
                    upper = max(from_logit, minimum)
                    if upper == minimum and minimum > from_logit:
                        status = "mad_floor_applied"
                median = median_fraction
            elif is_fraction and np.isfinite(median):
                if not mad >= min_scaled_mad:
                    mad = min_scaled_mad
                    status = "mad_floor_applied"
                lower = median - n_mads * mad if use_lower else None
                upper = median + n_mads * mad if use_upper else None
            elif mad > 0:
                lower = median - n_mads * mad if use_lower else None
                upper = median + n_mads * mad if use_upper else None
            else:
                status = "not_evaluated_mad_zero"
            flagged = np.zeros(values.size, dtype=bool)
            if lower is not None:
                flagged |= finite & (values < lower)
            if upper is not None:
                flagged |= finite & (values > upper)
            if is_mito:
                if mito_floor is not None:
                    flagged &= values > mito_floor
                    if upper is not None:
                        upper = max(upper, mito_floor)
                elif status == "evaluated":
                    status = "evaluated_no_floor"
                if max_mito_fraction is not None:
                    flagged |= finite & (values > max_mito_fraction)
                    upper = max_mito_fraction if upper is None else min(upper, max_mito_fraction)
            if status == "not_evaluated_mad_zero":
                logger.warning(f"capture {capture}: MAD of {metric} is 0; metric not evaluated")
            elif status == "mad_floor_applied":
                logger.info(f"capture {capture}: MAD of {metric} below the minimum; minimum used")
            outlier[metric][in_capture] = flagged
            invalid[metric][in_capture] = ~finite
            rows.append(
                {
                    "capture": capture,
                    "metric": metric,
                    "median": median,
                    "scaled_mad": mad,
                    "lower": lower,
                    "upper": upper,
                    "scale": scale,
                    "floor": mito_floor if is_mito else None,
                    "status": status,
                    "n_flagged": int(flagged.sum()),
                    "n_invalid": int((~finite).sum()),
                    "n_cells": int(in_capture.sum()),
                }
            )

    any_outlier = np.zeros(adata.n_obs, dtype=bool)
    any_invalid = np.zeros(adata.n_obs, dtype=bool)
    for metric in outlier:
        adata.obs[f"qc_outlier_{metric}"] = outlier[metric]
        adata.obs[f"qc_invalid_{metric}"] = invalid[metric]
        any_outlier |= outlier[metric]
        any_invalid |= invalid[metric]
    adata.obs["qc_outlier"] = any_outlier
    adata.obs["qc_invalid"] = any_invalid
    adata.obs["qc_fail"] = any_outlier | any_invalid
    logger.info(
        f"QC: {int(any_outlier.sum())} outliers, {int(any_invalid.sum())} invalid, "
        f"of {adata.n_obs} cells"
    )
    return pl.DataFrame(rows, schema=REPORT_SCHEMA)


def flagged_fraction_by_cluster(
    adata: ad.AnnData,
    cluster_key: str,
    inspect_ratio: float = CLUSTER_INSPECT_RATIO,
    inspect_min_diff: float = CLUSTER_INSPECT_MIN_DIFF,
) -> pl.DataFrame:
    """Tabulate, per cluster, the fraction of cells flagged by each QC metric (``SC-QC-015``).

    Run it after the first clustering, before removing cells. Reads the ``qc_outlier_<metric>``
    and ``qc_fail`` columns written by ``mad_outlier_flags``.

    Parameters
    ----------
    adata : ad.AnnData
        Cells with ``obs[cluster_key]`` and the flags of ``mad_outlier_flags``.
    cluster_key : str
        ``obs`` column with the clusters.
    inspect_ratio, inspect_min_diff : float
        A cluster is marked ``inspect`` for a metric when its flagged fraction is at least
        ``inspect_ratio`` times the median fraction across clusters and at least
        ``inspect_min_diff`` above it.

    Returns
    -------
    pl.DataFrame
        One row per cluster x metric (schema ``CLUSTER_REPORT_SCHEMA``); the metric ``qc_fail``
        counts cells flagged by any metric or not evaluable.

    Raises
    ------
    ValueError
        If ``cluster_key`` is absent or no QC flag column is present.
    """
    if cluster_key not in adata.obs:
        raise ValueError(f"obs has no column {cluster_key!r}")
    columns = [c for c in adata.obs.columns if c.startswith("qc_outlier_")]
    if "qc_fail" in adata.obs:
        columns.append("qc_fail")
    if not columns:
        raise ValueError("no QC flags in obs; run mad_outlier_flags first")
    clusters = adata.obs[cluster_key].astype(str).to_numpy()
    names = np.unique(clusters)
    rows = []
    for column in columns:
        metric = column.removeprefix("qc_outlier_")
        flags = adata.obs[column].to_numpy(dtype=bool)
        fractions = {name: float(flags[clusters == name].mean()) for name in names}
        median = float(np.median(list(fractions.values())))
        for name in names:
            in_cluster = clusters == name
            fraction = fractions[name]
            inspect = fraction >= inspect_ratio * median and fraction - median >= inspect_min_diff
            rows.append(
                {
                    "cluster": name,
                    "metric": metric,
                    "n_cells": int(in_cluster.sum()),
                    "n_flagged": int(flags[in_cluster].sum()),
                    "fraction": fraction,
                    "median_fraction": median,
                    "inspect": bool(inspect),
                }
            )
            if inspect:
                logger.warning(
                    f"cluster {name}: {fraction:.1%} of cells flagged by {metric} "
                    f"(median across clusters {median:.1%}); inspect before removing"
                )
    return pl.DataFrame(rows, schema=CLUSTER_REPORT_SCHEMA)


@dataclass
class MixtureQC:
    """Result of ``mixture_outlier_flags``.

    ``selection``: one row per capture x number of components tried (schema
    ``MIXTURE_SELECTION_SCHEMA``), with BIC, entropy of the posterior assignments, ICL and whether
    that number was selected; captures not evaluated have one row with their status.
    ``components``: one row per capture x component of the selected mixture (schema
    ``MIXTURE_COMPONENT_SCHEMA``), components ordered by mean log genes detected (0 = lowest).
    """

    selection: pl.DataFrame
    components: pl.DataFrame


def _icl(model: GaussianMixture, x: np.ndarray) -> tuple[float, float, float]:
    """Return BIC, entropy of the posterior assignments and ICL = BIC + 2 x entropy."""
    bic = float(model.bic(x))
    posterior = model.predict_proba(x)
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(posterior > 0, posterior * np.log(posterior), 0.0)
    entropy = float(-terms.sum())
    return bic, entropy, bic + 2 * entropy


def _squared_mahalanobis(x: np.ndarray, mean: np.ndarray, covariance: np.ndarray) -> np.ndarray:
    """Squared Mahalanobis distance of each row of ``x`` to a Gaussian component."""
    centred = x - mean
    return np.einsum("ij,ij->i", centred, np.linalg.solve(covariance, centred.T).T)


def mixture_outlier_flags(
    adata: ad.AnnData,
    capture_key: str,
    captures: list[str] | None = None,
    n_sd: float = N_SD_MIXTURE,
    n_components: tuple[int, ...] = MIXTURE_COMPONENTS,
    n_init: int = MIXTURE_N_INIT,
    seed: int = MIXTURE_SEED,
    min_cells: int = MIXTURE_MIN_CELLS,
    min_weight: float = MIXTURE_MIN_WEIGHT,
    max_spread: float = MIXTURE_MAX_SPREAD,
) -> MixtureQC:
    """Flag count and gene outliers per capture with a Gaussian mixture (``SC-QC-017``, in place).

    For captures where log total counts or log genes detected is bimodal (e.g. neuronal and glial
    nuclei in brain snRNA-seq), this replaces the count and gene thresholds of
    ``mad_outlier_flags``; the other filters (mitochondrial, nuclear fraction, top-20) still apply.
    Per capture: fit a full-covariance mixture to (``log1p_total_counts``, ``log1p_n_genes``) for
    each number in ``n_components``; select the number by ICL = BIC + 2 x entropy of the posterior
    assignments [Biernacki 2000]. A component is not a population when its weight is below
    ``min_weight`` (a cluster of low-quality cells or multiplets) or its spread is more than
    ``max_spread`` times that of the heaviest component (a broad background over the outlying
    cells); the cells of such a component are measured against the nearest population component.
    The spread of a component is the geometric mean of its SDs, ``det(covariance) ** (1 / 4)``.
    Flag a cell when its squared Mahalanobis distance to its own population component (or the
    nearest one) exceeds ``n_sd**2`` *and* its log genes lie below the mean of the lowest
    population component (lower tail) or above that of the highest (upper tail). Cells between the
    modes are never flagged.

    Writes to ``obs``:

    * ``qc_mixture_component`` (component of the selected mixture, 0 = lowest mean log genes; -1
      where not evaluated) and ``qc_mixture_d2`` (squared Mahalanobis distance; NaN where not
      evaluated);
    * ``qc_outlier_mixture``: lower tail (low-quality cells, to remove);
    * ``qc_review_mixture_high``: upper tail, reviewed with the doublets (``SC-QC-010``) before
      removal; not part of ``qc_fail``;
    * ``qc_invalid_mixture``: non-finite metrics in an evaluated capture (excluded from the fit).

    In each evaluated capture, ``qc_outlier_log1p_total_counts`` and ``qc_outlier_log1p_n_genes``
    (from ``mad_outlier_flags``, if present) are set to False, and ``qc_outlier``, ``qc_invalid``
    and ``qc_fail`` are recomputed from every ``qc_outlier_*`` and ``qc_invalid_*`` column.
    Captures not evaluated keep their MAD flags.

    Parameters
    ----------
    adata : ad.AnnData
        Cells with the columns of ``qc_metrics``.
    capture_key : str
        ``obs`` column identifying the capture.
    captures : list[str] | None
        Captures to evaluate (those found bimodal); None evaluates every capture. When ICL selects
        one component, the rule is a two-sided Mahalanobis threshold on that component.
    n_sd : float
        $k$ in SD units (comparable to the scaled MADs of ``SC-QC-003``); the report gives the
        equivalent chi-square quantile with 2 degrees of freedom.
    n_components : tuple[int, ...]
        Numbers of components tried (guide: one to three).
    n_init, seed : int
        Initializations and seed of ``sklearn.mixture.GaussianMixture``.
    min_cells : int
        Captures with fewer finite cells are not evaluated (status
        ``not_evaluated_too_few_cells``).
    min_weight, max_spread : float
        Minimum weight and maximum relative spread of a population component (project
        parameters). Without them, a component placed on the low-quality cells (light and tight,
        or heavier and broad) becomes the lowest population, none of its cells is below its mean,
        and none is flagged.

    Returns
    -------
    MixtureQC
        Selection and component reports; ``n_sd``, the component grid and the seed are recorded
        in them.

    Raises
    ------
    ValueError
        If a metric column of ``qc_metrics`` is absent, a capture in ``captures`` does not exist,
        or ``n_components`` is empty or holds a number below 1, ``min_weight`` is not in
        [0, 1/max(n_components)] (at least one component must reach it) or ``max_spread`` is
        below 1.
    """
    metrics = ["log1p_total_counts", "log1p_n_genes"]
    missing = [m for m in metrics if m not in adata.obs]
    if missing:
        raise ValueError(f"obs lacks {missing}; run qc_metrics first")
    if not n_components or min(n_components) < 1:
        raise ValueError(f"n_components must hold numbers >= 1, got {n_components}")
    if not 0 <= min_weight <= 1 / max(n_components):
        raise ValueError(f"min_weight must lie in [0, 1/{max(n_components)}], got {min_weight}")
    if max_spread < 1:
        raise ValueError(f"max_spread must be at least 1, got {max_spread}")
    all_captures = adata.obs[capture_key].astype(str).to_numpy()
    names = np.unique(all_captures)
    if captures is not None:
        unknown = sorted(set(map(str, captures)) - set(names))
        if unknown:
            raise ValueError(f"captures not in obs[{capture_key!r}]: {unknown}")
        names = np.array(sorted(set(map(str, captures))))
    values = adata.obs[metrics].to_numpy(dtype=float)
    finite = np.isfinite(values).all(axis=1)
    component = np.full(adata.n_obs, -1, dtype=int)
    d2 = np.full(adata.n_obs, np.nan)
    low = np.zeros(adata.n_obs, dtype=bool)
    high = np.zeros(adata.n_obs, dtype=bool)
    invalid = np.zeros(adata.n_obs, dtype=bool)
    evaluated = np.zeros(adata.n_obs, dtype=bool)
    quantile = float(chi2.cdf(n_sd**2, df=len(metrics)))
    selection_rows, component_rows = [], []
    for name in names:
        in_capture = all_captures == name
        usable = in_capture & finite
        x = values[usable]
        common = {"capture": name, "n_sd": float(n_sd), "seed": seed}
        if x.shape[0] < max(min_cells, max(n_components)):
            logger.warning(f"capture {name}: {x.shape[0]} finite cells; mixture not evaluated")
            selection_rows.append(
                {
                    **common,
                    "n_components": None,
                    "bic": None,
                    "entropy": None,
                    "icl": None,
                    "selected": False,
                    "status": "not_evaluated_too_few_cells",
                    "n_cells": int(in_capture.sum()),
                }
            )
            continue
        fits = []
        for n in sorted(set(n_components)):
            model = GaussianMixture(
                n_components=n, covariance_type="full", n_init=n_init, random_state=seed
            ).fit(x)
            fits.append((n, model, *_icl(model, x)))
        best = min(fits, key=lambda fit: fit[4])
        for n, _, bic, entropy, icl in fits:
            selection_rows.append(
                {
                    **common,
                    "n_components": n,
                    "bic": bic,
                    "entropy": entropy,
                    "icl": icl,
                    "selected": n == best[0],
                    "status": "evaluated",
                    "n_cells": int(in_capture.sum()),
                }
            )
        model = best[1]
        order = np.argsort(model.means_[:, 1])  # by mean log genes
        rank = np.empty_like(order)
        rank[order] = np.arange(order.size)
        assigned = model.predict(x)
        spread = np.linalg.det(model.covariances_) ** (1 / (2 * len(metrics)))
        spread_ratio = spread / spread[np.argmax(model.weights_)]
        population = (model.weights_ >= min_weight) & (spread_ratio <= max_spread)
        to_populations = np.column_stack(
            [
                _squared_mahalanobis(x, model.means_[k], model.covariances_[k])
                for k in np.flatnonzero(population)
            ]
        )
        distance = to_populations.min(axis=1)  # cells of a light component: nearest population
        for column, k in enumerate(np.flatnonzero(population)):
            members = assigned == k
            distance[members] = to_populations[members, column]
        lowest = model.means_[population, 1].min()
        highest = model.means_[population, 1].max()
        if not population.all():
            logger.warning(
                f"capture {name}: {int((~population).sum())} component(s) below weight "
                f"{min_weight} or broader than {max_spread} x the heaviest treated as outlying "
                "cells, not populations"
            )
        beyond = distance > n_sd**2
        is_low = beyond & (x[:, 1] < lowest)
        is_high = beyond & (x[:, 1] > highest)
        component[usable] = rank[assigned]
        d2[usable] = distance
        low[usable] = is_low
        high[usable] = is_high
        invalid[in_capture & ~finite] = True
        evaluated[in_capture] = True
        for k in order:
            members = assigned == k
            component_rows.append(
                {
                    **common,
                    "component": int(rank[k]),
                    "weight": float(model.weights_[k]),
                    "mean_log1p_total_counts": float(model.means_[k, 0]),
                    "mean_log1p_n_genes": float(model.means_[k, 1]),
                    "n_assigned": int(members.sum()),
                    "n_flagged_low": int((is_low & members).sum()),
                    "n_flagged_high": int((is_high & members).sum()),
                    "spread_ratio": float(spread_ratio[k]),
                    "population": bool(population[k]),
                    "chi2_quantile": quantile,
                }
            )
        logger.info(
            f"capture {name}: {best[0]} component(s) by ICL; {int(is_low.sum())} cells in the "
            f"lower tail, {int(is_high.sum())} in the upper tail (review with doublets)"
        )

    adata.obs["qc_mixture_component"] = component
    adata.obs["qc_mixture_d2"] = d2
    adata.obs["qc_outlier_mixture"] = low
    adata.obs["qc_review_mixture_high"] = high
    adata.obs["qc_invalid_mixture"] = invalid
    for metric in metrics:
        column = f"qc_outlier_{metric}"
        if column in adata.obs:
            adata.obs[column] = adata.obs[column].to_numpy(dtype=bool) & ~evaluated
    outliers = [c for c in adata.obs.columns if c.startswith("qc_outlier_")]
    invalids = [c for c in adata.obs.columns if c.startswith("qc_invalid_")]
    adata.obs["qc_outlier"] = adata.obs[outliers].to_numpy(dtype=bool).any(axis=1)
    adata.obs["qc_invalid"] = adata.obs[invalids].to_numpy(dtype=bool).any(axis=1)
    adata.obs["qc_fail"] = adata.obs["qc_outlier"].to_numpy() | adata.obs["qc_invalid"].to_numpy()
    return MixtureQC(
        selection=pl.DataFrame(selection_rows, schema=MIXTURE_SELECTION_SCHEMA),
        components=pl.DataFrame(component_rows, schema=MIXTURE_COMPONENT_SCHEMA),
    )


def plot_mixture_qc(adata: ad.AnnData, capture_key: str, capture: str, ax=None):
    """Histogram of log genes detected in one capture, by mixture component, with flagged cells.

    Reads the columns written by ``mixture_outlier_flags``. Cells of the lower tail are drawn as
    a rug below the axis, those of the upper tail (to review with doublets) as a rug above it.

    Returns
    -------
    matplotlib.axes.Axes
        The axes drawn on (a new figure when ``ax`` is None).
    """
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots(figsize=(6, 3.5))
    in_capture = adata.obs[capture_key].astype(str).to_numpy() == str(capture)
    genes = adata.obs["log1p_n_genes"].to_numpy(dtype=float)[in_capture]
    component = adata.obs["qc_mixture_component"].to_numpy()[in_capture]
    if not (component >= 0).any():
        raise ValueError(f"capture {capture!r} was not evaluated by mixture_outlier_flags")
    finite = np.isfinite(genes)
    bins = np.histogram_bin_edges(genes[finite], bins=60)
    labels = sorted(set(component[component >= 0]))
    ax.hist(
        [genes[component == k] for k in labels],
        bins=bins,
        stacked=True,
        label=[f"component {k}" for k in labels],
    )
    for column, y, colour, label in (
        ("qc_outlier_mixture", -0.02, "black", "lower tail (remove)"),
        ("qc_review_mixture_high", 1.02, "red", "upper tail (review)"),
    ):
        flagged = adata.obs[column].to_numpy(dtype=bool)[in_capture]
        if flagged.any():
            ax.plot(
                genes[flagged],
                np.full(int(flagged.sum()), y),
                "|",
                color=colour,
                transform=ax.get_xaxis_transform(),
                clip_on=False,
                label=f"{label}: {int(flagged.sum())}",
            )
    ax.set_xlabel("log1p genes detected")
    ax.set_ylabel("cells")
    ax.set_title(f"{capture}: Gaussian mixture QC (SC-QC-017)")
    ax.legend(fontsize="small")
    return ax
