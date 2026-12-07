"""Recipe: contaminant annotation and batch-structured contaminant screen.

Guideline: ``MICROBIAL_PROFILING_GUIDELINES.md`` §10.

* ``MPROF-CONT-004``: every reported genus is annotated against published contaminant lists. The
  shipped list (``data/contaminant_genera.tsv``) holds the genera of Table 1 of [Salter 2014]
  (detected in sequenced negative controls) and *Cutibacterium* [Mollerup 2016]. A listed genus is
  not a contaminant by definition; it needs the evidence of §11 before a claim.
* ``MPROF-CONT-001``: without blanks, flag taxa whose presence tracks technical batches rather than
  condition. For each taxon, presence is tested against batch with a chi-square test of the
  presence x batch table (Benjamini-Hochberg across taxa) and the association is measured with
  Cramér's V; the taxon is flagged when the adjusted p-value is below ``alpha`` and its association
  with batch is stronger than with condition. The function also reports Cramér's V between batch
  and condition: when they are confounded (``STAT-BATCH-004``), the screen cannot separate them.

The chi-square approximation is poor for small expected counts; the screen is a flag for review,
not a test of a hypothesis about the taxon.
"""

from collections.abc import Iterable
from importlib import resources

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from statsmodels.stats.multitest import multipletests


def load_contaminant_genera() -> pd.DataFrame:
    """Return the shipped contaminant genera with their source and note."""
    path = resources.files("recipes.microbial").joinpath("data/contaminant_genera.tsv")
    with path.open(encoding="utf-8") as handle:
        table = pd.read_csv(handle, sep="\t", comment="#")
    if table["genus"].duplicated().any():
        raise ValueError("contaminant_genera.tsv lists a genus twice")
    return table


def annotate_genera(genera: Iterable[str], listed: pd.DataFrame | None = None) -> pd.DataFrame:
    """Annotate genus names: ``listed`` (bool) and ``source`` (keys of the references).

    Names are compared exactly after stripping whitespace; a project MAY add genera to ``listed``
    (e.g. genera found in its blanks), keeping the columns ``genus`` and ``source``.
    """
    reference = load_contaminant_genera() if listed is None else listed
    sources = reference.groupby("genus")["source"].agg("; ".join)
    names = [str(name).strip() for name in genera]
    return pd.DataFrame(
        {
            "genus": names,
            "listed": [name in sources.index for name in names],
            "source": [sources.get(name, "") for name in names],
        }
    )


def cramers_v(table: np.ndarray) -> float:
    """Return Cramér's V of a contingency table (NaN when a margin has a single level)."""
    table = np.asarray(table, dtype=float)
    table = table[table.sum(axis=1) > 0][:, table.sum(axis=0) > 0]
    if min(table.shape) < 2:
        return float("nan")
    chi2 = chi2_contingency(table, correction=False)[0]
    return float(np.sqrt(chi2 / (table.sum() * (min(table.shape) - 1))))


def batch_screen(
    presence: pd.DataFrame,
    batch: pd.Series,
    condition: pd.Series | None = None,
    alpha: float = 0.05,
) -> tuple[pd.DataFrame, float]:
    """Flag taxa whose presence tracks batch more than condition.

    Parameters
    ----------
    presence : pd.DataFrame Taxa x samples, True/False (e.g.
        :func:`recipes.microbial.detection.strategy_vote`); missing calls are left out of each
        taxon's tables. batch : pd.Series Technical batch per sample (extraction, library,
        sequencing run or center). condition : pd.Series | None Condition per sample, used only to
        compare associations; None skips that comparison. alpha : float Threshold on the
        BH-adjusted p-value.

    Returns
    -------
    tuple[pd.DataFrame, float] Per taxon: ``p_batch``, ``q_batch``, ``v_batch``, ``v_condition``,
        ``batch_structured``; taxa present in all or no samples are not testable (NaN). Second
        element: Cramér's V between batch and condition (NaN without condition).

    Raises
    ------
    ValueError
        If a sample of ``presence`` has no batch, or has no condition when ``condition`` is given.
    """
    samples = presence.columns
    batch = batch.reindex(samples)
    if batch.isna().any():
        raise ValueError("every sample needs a batch")
    cond = condition.reindex(samples) if condition is not None else None
    if cond is not None and cond.isna().any():
        raise ValueError("every sample needs a condition when condition is provided")
    confounding = (
        cramers_v(pd.crosstab(batch, cond).to_numpy()) if cond is not None else float("nan")
    )
    rows = []
    for taxid, row in presence.iterrows():
        called = row.dropna().astype(bool)
        if called.nunique() < 2:
            rows.append((taxid, np.nan, np.nan, np.nan))
            continue
        tab = pd.crosstab(called, batch[called.index]).to_numpy()
        if min(tab.shape) < 2:
            rows.append((taxid, np.nan, np.nan, np.nan))
            continue
        p = float(chi2_contingency(tab, correction=False)[1])
        v_cond = (
            cramers_v(pd.crosstab(called, cond[called.index]).to_numpy())
            if cond is not None
            else np.nan
        )
        rows.append((taxid, p, cramers_v(tab), v_cond))
    result = pd.DataFrame(rows, columns=["taxid", "p_batch", "v_batch", "v_condition"]).set_index(
        "taxid"
    )
    testable = result["p_batch"].notna()
    result["q_batch"] = np.nan
    if testable.any():
        result.loc[testable, "q_batch"] = multipletests(
            result.loc[testable, "p_batch"], method="fdr_bh"
        )[1]
    if cond is None:
        stronger = result["v_batch"].notna()
    else:
        stronger = result["v_condition"].notna() & (result["v_batch"] > result["v_condition"])
    result["batch_structured"] = (result["q_batch"] < alpha) & stronger
    return result, confounding
