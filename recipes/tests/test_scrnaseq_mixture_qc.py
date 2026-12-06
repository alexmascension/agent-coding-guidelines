"""Tests for the per-capture Gaussian mixture filter of recipes/scrnaseq/qc.py (SC-QC-017)."""

import anndata as ad
import matplotlib
import numpy as np
import pandas as pd
import pytest
import scipy.sparse as sp

from recipes.scrnaseq.qc import mad_outlier_flags, mixture_outlier_flags, plot_mixture_qc

matplotlib.use("Agg")

COV = np.array([[0.09, 0.08], [0.08, 0.09]])  # log total counts and log genes, correlated
GLIA = [np.log1p(1500), np.log1p(900)]
NEURON = [np.log1p(12000), np.log1p(5000)]


def _brain_capture(seed=1, low="cluster", n_low=60, n_high=30, n_valley=0, name="c1"):
    """Glial and neuronal nuclei with low-quality cells below and multiplets above."""
    rng = np.random.default_rng(seed)
    parts = [rng.multivariate_normal(GLIA, COV, 3000), rng.multivariate_normal(NEURON, COV, 1500)]
    if low == "cluster":
        parts.append(rng.multivariate_normal([np.log1p(150), np.log1p(110)], COV * 0.3, n_low))
    else:  # a continuous tail below the glial mode
        t = rng.uniform(4.5, 6.3, n_low)
        parts.append(np.c_[t, t - 0.5 + rng.normal(0, 0.1, n_low)])
    parts.append(rng.multivariate_normal([np.log1p(60000), np.log1p(14000)], COV * 0.3, n_high))
    # the valley between the modes, on the line joining them
    parts.append(np.linspace(np.add(GLIA, 0.9), np.subtract(NEURON, 0.9), n_valley))
    x = np.vstack(parts)
    kind = ["glia"] * 3000 + ["neuron"] * 1500 + ["low"] * n_low + ["multiplet"] * n_high
    kind += ["valley"] * n_valley
    return pd.DataFrame(
        {"capture": name, "log1p_total_counts": x[:, 0], "log1p_n_genes": x[:, 1], "kind": kind},
        index=[f"{name}_{i}" for i in range(len(kind))],
    )


def _adata(*captures):
    obs = pd.concat(captures)
    return ad.AnnData(X=sp.csr_matrix((len(obs), 2)), obs=obs)


def _by_kind(adata, column):
    return adata.obs.groupby("kind", observed=True)[column].sum().to_dict()


@pytest.mark.parametrize("low", ["cluster", "tail"])
def test_bimodal_capture_flags_low_tail_and_marks_high_tail_for_review(low):
    adata = _adata(_brain_capture(low=low, n_valley=40))
    result = mixture_outlier_flags(adata, "capture")
    low_flags = _by_kind(adata, "qc_outlier_mixture")
    high_flags = _by_kind(adata, "qc_review_mixture_high")
    assert low_flags["low"] >= (55 if low == "cluster" else 35)
    assert high_flags["multiplet"] >= 1
    for kind in ("glia", "neuron", "valley"):  # populations and the valley are never flagged
        assert low_flags[kind] == 0 and high_flags[kind] == 0
    assert not adata.obs["qc_review_mixture_high"].to_numpy()[adata.obs["qc_fail"]].any()
    assert adata.obs["qc_fail"].sum() == adata.obs["qc_outlier_mixture"].sum()
    populations = result.components.filter(result.components["population"])
    assert populations.height == 2  # glia and neurons; a light outlier component is not one
    assert populations["mean_log1p_n_genes"].is_sorted()


def test_light_component_on_low_quality_cells_is_not_a_population():
    adata = _adata(_brain_capture(seed=2))  # a tight component on the 60 low-quality cells
    without = mixture_outlier_flags(adata.copy(), "capture", min_weight=0.0)
    assert without.selection.filter(without.selection["selected"])["n_components"][0] == 3
    assert without.components["n_flagged_low"].sum() == 0  # the failure the minimum weight fixes
    result = mixture_outlier_flags(adata, "capture")
    light = result.components.filter(~result.components["population"])
    assert light.height == 1 and light["weight"][0] < 0.05 and light["spread_ratio"][0] < 1
    assert result.components["n_flagged_low"].sum() == adata.obs["qc_outlier_mixture"].sum() > 0


def test_broad_background_component_is_not_a_population():
    adata = _adata(_brain_capture(n_valley=40))
    without = mixture_outlier_flags(adata.copy(), "capture", max_spread=1e9)
    assert without.components["n_flagged_low"].sum() == 0  # the broad component covers them
    result = mixture_outlier_flags(adata, "capture")
    broad = result.components.filter(~result.components["population"])
    assert broad.height == 1
    assert broad["weight"][0] >= 0.05 and broad["spread_ratio"][0] > 2
    assert _by_kind(adata, "qc_outlier_mixture")["low"] >= 55


def test_mad_rule_misses_the_low_quality_cells_of_a_bimodal_capture():
    adata = _adata(_brain_capture())
    mad_outlier_flags(adata, "capture", n_mads_nuclear=None, n_mads_top20=None)
    assert _by_kind(adata, "qc_outlier")["low"] == 0  # the MAD limit sits below every cell
    mixture_outlier_flags(adata, "capture")
    assert _by_kind(adata, "qc_fail")["low"] >= 55


def test_unimodal_skewed_capture_selects_one_component_by_icl_not_bic():
    rng = np.random.default_rng(0)
    total = np.log1p(rng.gamma(4, 500, 5000))
    obs = pd.DataFrame(
        {
            "capture": "u",
            "log1p_total_counts": total,
            "log1p_n_genes": 0.9 * total - 0.3 + rng.normal(0, 0.05, total.size),
        },
        index=[f"u{i}" for i in range(total.size)],
    )
    result = mixture_outlier_flags(_adata(obs), "capture")
    table = result.selection.sort("n_components")
    assert table.filter(table["selected"])["n_components"][0] == 1
    assert table["bic"].arg_min() > 0  # BIC alone would split the skewed mode
    assert np.allclose(table["icl"], table["bic"] + 2 * table["entropy"])


def test_replaces_mad_count_flags_only_in_evaluated_captures_and_keeps_other_metrics():
    bimodal = _brain_capture(name="b")
    small = _brain_capture(name="s").iloc[:80]
    adata = _adata(bimodal, small)
    adata.obs["mito_fraction"] = 0.01
    adata.obs.loc["b_0", "mito_fraction"] = 0.6
    mad_outlier_flags(adata, "capture", n_mads_nuclear=None, n_mads_top20=None, mito_floor=0.1)
    before = adata.obs[["qc_outlier_log1p_n_genes", "qc_outlier_log1p_total_counts"]].copy()
    result = mixture_outlier_flags(adata, "capture")
    in_b = adata.obs["capture"] == "b"
    assert not adata.obs.loc[in_b, "qc_outlier_log1p_n_genes"].any()
    assert (adata.obs.loc[~in_b, before.columns] == before.loc[~in_b]).all().all()
    assert adata.obs.loc["b_0", "qc_fail"]  # the mitochondrial flag survives
    status = dict(result.selection.select("capture", "status").unique().iter_rows())
    assert status == {"b": "evaluated", "s": "not_evaluated_too_few_cells"}
    assert (adata.obs.loc[~in_b, "qc_mixture_component"] == -1).all()


def test_selected_captures_only_and_unknown_capture_refused():
    adata = _adata(_brain_capture(name="a"), _brain_capture(seed=2, name="b"))
    mixture_outlier_flags(adata, "capture", captures=["a"])
    assert (adata.obs.loc[adata.obs["capture"] == "b", "qc_mixture_component"] == -1).all()
    with pytest.raises(ValueError, match="captures not in obs"):
        mixture_outlier_flags(adata, "capture", captures=["z"])


def test_non_finite_cells_are_invalid_and_excluded_from_the_fit():
    adata = _adata(_brain_capture())
    adata.obs.loc["c1_0", "log1p_n_genes"] = np.nan
    mixture_outlier_flags(adata, "capture")
    assert adata.obs.loc["c1_0", "qc_invalid_mixture"] and adata.obs.loc["c1_0", "qc_fail"]
    assert adata.obs["qc_invalid_mixture"].sum() == 1
    assert adata.obs.loc["c1_0", "qc_mixture_component"] == -1


def test_reproducible_with_seed_and_report_fields():
    first, second = _adata(_brain_capture()), _adata(_brain_capture())
    a = mixture_outlier_flags(first, "capture", n_sd=4)
    b = mixture_outlier_flags(second, "capture", n_sd=4)
    assert a.components.equals(b.components)
    assert (first.obs["qc_outlier_mixture"] == second.obs["qc_outlier_mixture"]).all()
    assert a.components["weight"].sum() == pytest.approx(1)
    assert a.components["chi2_quantile"][0] == pytest.approx(1 - np.exp(-16 / 2))
    assert set(a.components["n_sd"]) == {4.0} and set(a.selection["seed"]) == {0}


def test_invalid_arguments():
    adata = _adata(_brain_capture())
    with pytest.raises(ValueError, match="min_weight"):
        mixture_outlier_flags(adata, "capture", min_weight=0.5)
    with pytest.raises(ValueError, match="max_spread"):
        mixture_outlier_flags(adata, "capture", max_spread=0.5)
    with pytest.raises(ValueError, match="n_components"):
        mixture_outlier_flags(adata, "capture", n_components=())
    del adata.obs["log1p_n_genes"]
    with pytest.raises(ValueError, match="qc_metrics"):
        mixture_outlier_flags(adata, "capture")


def test_plot_draws_components_and_flagged_cells():
    adata = _adata(_brain_capture())
    mixture_outlier_flags(adata, "capture")
    ax = plot_mixture_qc(adata, "capture", "c1")
    labels = [text.get_text() for text in ax.get_legend().get_texts()]
    assert any(label.startswith("lower tail (remove)") for label in labels)
    assert sum(label.startswith("component") for label in labels) == 3
    with pytest.raises(ValueError, match="not evaluated"):
        adata.obs["qc_mixture_component"] = -1
        plot_mixture_qc(adata, "capture", "c1")
