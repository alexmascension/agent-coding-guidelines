"""Tests for recipes/deconvolution/stability.py."""

import numpy as np
import pytest

from recipes.deconvolution.stability import (
    DEFAULT_NOISE_TAU,
    STRESS_NOISE_TAU,
    evaluate_stability_grid,
    leave_one_donor_out_splits,
    nnls_deconvolve,
    perturb_bulk_counts_fixed_libsize,
    perturb_bulk_tpm_fixed_sum,
    plot_dual_interval_scatter,
    semi_supervised_nmf_baseline,
)


def _make_synthetic_problem(seed: int = 123, n_genes: int = 200, n_samples: int = 15):
    rng = np.random.default_rng(seed)
    n_types = 4
    w_true = rng.uniform(0.1, 2.0, size=(n_genes, n_types))
    block = n_genes // n_types
    for k in range(n_types):
        w_true[k * block : (k + 1) * block, k] += rng.uniform(20.0, 60.0, size=block)
    w_true = w_true / w_true.sum(axis=0, keepdims=True) * 1e6

    h_true = rng.dirichlet(np.array([2.0, 2.0, 2.0, 2.0]), size=n_samples)
    bulk = w_true @ h_true.T
    return w_true, h_true, bulk


def test_nnls_recovers_exact_complete_mixture():
    w_true, h_true, bulk = _make_synthetic_problem()
    res = nnls_deconvolve(w_true, bulk)
    assert np.allclose(res.fractions, h_true, atol=1e-6)
    assert np.allclose(res.fractions.sum(axis=1), 1.0)
    assert np.all(res.relative_residual < 1e-10)


def test_semi_nmf_complete_reference_has_zero_unknown():
    w_true, h_true, bulk = _make_synthetic_problem()
    res = semi_supervised_nmf_baseline(w_true, bulk, n_unknown=1, seed=7)
    assert res.converged
    assert np.allclose(res.all_fractions.sum(axis=1), 1.0)
    assert np.max(res.unknown_fractions) < 1e-3
    assert np.allclose(res.known_fractions, h_true, atol=1e-3)


def test_semi_nmf_locto_recovers_missing_cell_type_and_profile():
    w_true, h_true, bulk = _make_synthetic_problem(seed=42, n_genes=240, n_samples=25)
    w_known = w_true[:, :3]
    res = semi_supervised_nmf_baseline(w_known, bulk, n_unknown=1, max_iter=400, tol=1e-7, seed=0)
    assert np.allclose(res.all_fractions.sum(axis=1), 1.0)
    corr_frac = np.corrcoef(res.unknown_fractions[:, 0], h_true[:, 3])[0, 1]
    mae_frac = float(np.mean(np.abs(res.unknown_fractions[:, 0] - h_true[:, 3])))
    corr_prof = np.corrcoef(res.unknown_profile[:, 0], w_true[:, 3])[0, 1]
    assert corr_frac > 0.995
    assert mae_frac < 0.02
    assert corr_prof > 0.99
    nnls_incomp = nnls_deconvolve(w_known, bulk)
    err_semi = float(np.mean(np.abs(res.known_fractions - h_true[:, :3])))
    err_nnls = float(np.mean(np.abs(nnls_incomp.fractions - h_true[:, :3])))
    assert err_semi < err_nnls / 3.0


def test_perturb_counts_exact_library_size_unbiased_and_overdispersed():
    rng = np.random.default_rng(99)
    n_genes = 2000
    probs = rng.dirichlet(np.ones(n_genes) * 0.5)
    probs[:200] = 0.0
    probs /= probs.sum()
    lib_sizes = np.array([10_000_000, 25_000_000, 0], dtype=np.int64)
    counts = np.column_stack(
        [
            rng.multinomial(n, probs) if n > 0 else np.zeros(n_genes, dtype=np.int64)
            for n in lib_sizes
        ]
    )

    reps = perturb_bulk_counts_fixed_libsize(counts, tau=DEFAULT_NOISE_TAU, n_reps=120, seed=42)
    assert reps.shape == (120, n_genes, 3)
    assert reps.dtype == np.int64
    assert np.array_equal(reps.sum(axis=1), np.broadcast_to(lib_sizes, (120, 3)))
    assert np.all(reps[:, counts[:, 0] == 0, 0] == 0)
    assert np.all(reps[:, :, 2] == 0)
    reps_again = perturb_bulk_counts_fixed_libsize(
        counts, tau=DEFAULT_NOISE_TAU, n_reps=120, seed=42
    )
    assert np.array_equal(reps, reps_again)

    hi = counts[:, 0] > 2000
    emp_mean = reps[:, hi, 0].mean(axis=0)
    emp_sd = reps[:, hi, 0].std(axis=0, ddof=1)
    rel_bias = np.abs(emp_mean - counts[hi, 0]) / counts[hi, 0]
    emp_cv = emp_sd / counts[hi, 0]
    assert float(np.median(rel_bias)) < 0.015
    assert 0.08 < float(np.median(emp_cv)) < 0.12

    tv_010 = 0.5 * np.abs(reps[:, :, 0] - counts[:, 0]).sum(axis=1) / lib_sizes[0]
    assert 0.032 < float(tv_010.mean()) < 0.048

    reps_stress = perturb_bulk_counts_fixed_libsize(
        counts[:, 0], tau=STRESS_NOISE_TAU, n_reps=40, seed=7
    )
    assert reps_stress.shape == (40, n_genes)
    assert np.all(reps_stress.sum(axis=1) == lib_sizes[0])
    tv_025 = 0.5 * np.abs(reps_stress - counts[:, 0]).sum(axis=1) / lib_sizes[0]
    assert 0.085 < float(tv_025.mean()) < 0.115


def test_perturb_tpm_preserves_exact_sum_and_zeros():
    tpm = np.array([[0.0, 250_000.0, 750_000.0], [500_000.0, 0.0, 500_000.0]]).T
    reps = perturb_bulk_tpm_fixed_sum(tpm, tau=0.10, n_reps=30, seed=1)
    assert np.allclose(reps.sum(axis=1), 1e6, rtol=1e-12)
    assert np.all(reps[:, 0, 0] == 0.0)
    assert np.all(reps[:, 1, 1] == 0.0)


def test_lodo_splits_order_and_validation():
    splits = leave_one_donor_out_splits(["D3", "D1", "D2", "D1"])
    assert [held for held, _ in splits] == ["D1", "D2", "D3"]
    assert splits[0][1] == ("D2", "D3")
    with pytest.raises(ValueError, match="at least 2"):
        leave_one_donor_out_splits(["D1", "D1"])


def test_stability_grid_enforces_unperturbed_final_estimate():
    w_true, _, bulk_tpm = _make_synthetic_problem(seed=10, n_genes=120, n_samples=8)
    rng = np.random.default_rng(11)
    bulk_counts = np.column_stack(
        [rng.multinomial(2_000_000, bulk_tpm[:, j] / bulk_tpm[:, j].sum()) for j in range(8)]
    )

    donors = ["D1", "D2", "D3", "D4"]
    donor_sigs = {
        d: w_true * rng.gamma(shape=100.0, scale=0.01, size=w_true.shape) for d in donors
    }

    def run_det(retained, b_counts, run_seed):
        sig = np.mean([donor_sigs[d] for d in retained], axis=0)
        b_cpm = b_counts / b_counts.sum(axis=0, keepdims=True) * 1e6
        return nnls_deconvolve(sig, b_cpm).fractions

    res_det = evaluate_stability_grid(
        run_det,
        donors,
        bulk_counts,
        deterministic=True,
        tau=0.10,
        n_noise_reps=8,
        mode="factorial",
        seed=5,
    )
    expected_final = run_det(tuple(donors), bulk_counts, 0)
    assert np.allclose(res_det.final_estimate, expected_final, atol=1e-12)
    assert res_det.seed_estimates is None
    assert res_det.factorial_estimates.shape == (4, 8, 8, 4)
    assert res_det.lodo_interval.shape == (2, 8, 4)
    assert res_det.noise_interval.shape == (2, 8, 4)
    shares = res_det.variance_shares
    assert shares is not None
    assert np.allclose(
        shares["donor_lodo"] + shares["bulk_noise_seed"] + shares["interaction"], 1.0
    )

    seen_bulks_for_seed_runs = []

    def run_stoch(retained, b_counts, run_seed):
        if len(retained) == len(donors) and np.array_equal(b_counts, bulk_counts):
            seen_bulks_for_seed_runs.append(run_seed)
        sig = np.mean([donor_sigs[d] for d in retained], axis=0)
        b_cpm = b_counts / b_counts.sum(axis=0, keepdims=True) * 1e6
        return semi_supervised_nmf_baseline(
            sig[:, :3], b_cpm, n_unknown=1, max_iter=50, seed=run_seed
        ).all_fractions

    res_stoch = evaluate_stability_grid(
        run_stoch,
        donors,
        bulk_counts,
        deterministic=False,
        tau=0.10,
        n_noise_reps=6,
        n_seeds=5,
        mode="cross",
        seed=9,
    )
    assert len(seen_bulks_for_seed_runs) == 5
    assert res_stoch.seed_estimates.shape == (5, 8, 4)
    assert np.allclose(res_stoch.final_estimate, res_stoch.seed_estimates.mean(axis=0))
    assert np.allclose(res_stoch.final_median_simplex.sum(axis=1), 1.0)
    assert res_stoch.factorial_estimates is None


def test_plot_dual_interval_scatter():
    matplotlib = pytest.importorskip("matplotlib")
    matplotlib.use("Agg")
    rng = np.random.default_rng(3)
    xc = rng.uniform(0.1, 0.8, size=(6, 3))
    yc = xc + rng.normal(0.0, 0.02, size=(6, 3))
    xi = np.stack([xc - 0.03, xc + 0.03], axis=0)
    yi = np.stack([yc - 0.04, yc + 0.04], axis=0)
    ax = plot_dual_interval_scatter(
        xc,
        xi,
        yc,
        yi,
        component_names=["TypeA", "TypeB", "Unknown"],
        title="LODO vs Bulk Noise",
    )
    assert ax.get_xlabel() != ""
