r"""Recipe: deconvolution baselines (NNLS, 1-component semi-supervised NMF) and stability grids.

Guidelines: ``DECONVOLUTION_GUIDELINES.md`` §4 (``DECON-METH-002``) and §5 (``DECON-VAL-005``);
``STATISTICS_GUIDELINES.md`` §10 (``STAT-RES-005``, ``STAT-RES-007``) and §13 (``STAT-IMPL-003``).

This module implements:

1. ``nnls_deconvolve``: closed-simplex linear NNLS baseline with relative reconstruction residual.
2. ``semi_supervised_nmf_baseline``: open-simplex baseline fixing the known reference signature
   matrix $W_{\text{known}}$ and learning $r$ (default 1) free non-negative profile column(s)
   $W_{\text{unk}}$ shared across bulk samples via alternating NNLS, with $W_{\text{unk}}$ scaled
   to the median $L_1$ norm of $W_{\text{known}}$ so unknown fractions live on a comparable scale.
3. ``perturb_bulk_counts_fixed_libsize`` (and ``perturb_bulk_tpm_fixed_sum``): unbiased,
   overdispersed Gamma-Multinomial perturbation that preserves every sample's exact total library
   size $N = \sum_g y_g$ and exact zero counts. Setting ``tau = 0.10`` yields ~10% per-gene
   overdispersion CV (~4% of total read mass reassigned); ``tau = 0.25`` yields ~10% total read
   mass reassigned.
4. ``evaluate_stability_grid``: executes the leave-one-donor-out (LODO) x (bulk-noise / seed)
   stability design while enforcing ``DECON-VAL-005``: noise-perturbed bulk replicates are strictly
   diagnostic and are never averaged into the final point prediction. Final predictions use the
   unperturbed bulk and full reference (single run for deterministic methods; mean or
   simplex-renormalized median across $S$ seeds for non-deterministic methods).
5. ``plot_dual_interval_scatter``: dual 95% empirical perturbation-interval crosshair scatter plot
   for intra-method (LODO vs. bulk-noise/seed) or inter-method stability diagnostics.

All donor orderings and spawned RNG streams (``numpy.random.SeedSequence``) are deterministic and
independent of ``PYTHONHASHSEED`` (``CODING_GUIDELINES.md`` ``CODE-REPRO-002``).
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Literal

import numpy as np
from scipy.optimize import nnls

DEFAULT_NOISE_TAU = 0.10  # ~10% per-gene overdispersion CV (~4% total read mass reassigned)
STRESS_NOISE_TAU = 0.25  # stress test (~10% total read mass reassigned at exact library size)
DEFAULT_N_NOISE_REPS = 20  # bulk-perturbation replicates for 95% empirical intervals
DEFAULT_N_SEEDS = 10  # independent seeds on unperturbed bulk for non-deterministic methods
PERTURBATION_QUANTILES = (0.025, 0.975)
DEFAULT_NMF_MAX_ITER = 200
DEFAULT_NMF_TOL = 1e-6


@dataclass(frozen=True)
class NNLSResult:
    """Result of closed-simplex NNLS deconvolution."""

    fractions: np.ndarray  # (n_samples, n_cell_types)
    raw_weights: np.ndarray  # (n_samples, n_cell_types)
    relative_residual: np.ndarray  # (n_samples,)


@dataclass(frozen=True)
class SemiNMFResult:
    """Result of open-simplex semi-supervised NMF deconvolution."""

    known_fractions: np.ndarray  # (n_samples, n_known)
    unknown_fractions: np.ndarray  # (n_samples, n_unknown)
    unknown_profile: np.ndarray  # (n_genes, n_unknown), L1-scaled to median of W_known
    relative_residual: np.ndarray  # (n_samples,)
    n_iter: int
    converged: bool

    @property
    def all_fractions(self) -> np.ndarray:
        """Concatenate ``[known_fractions, unknown_fractions]`` summing to 1 per sample."""
        return np.concatenate([self.known_fractions, self.unknown_fractions], axis=1)


@dataclass(frozen=True)
class StabilityResult:
    """Output of ``evaluate_stability_grid`` separating final predictions from intervals."""

    final_estimate: np.ndarray  # (n_samples, n_components), strictly unperturbed bulk + full ref
    final_median_simplex: np.ndarray | None  # non-deterministic only, strictly unperturbed bulk
    seed_estimates: np.ndarray | None  # (n_seeds, n_samples, n_components) if non-deterministic
    seed_sd: np.ndarray | None  # (n_samples, n_components) if non-deterministic
    seed_interval: np.ndarray | None  # (2, n_samples, n_components) if non-deterministic
    lodo_donors: tuple[object, ...]  # held-out donor per LODO slice
    lodo_estimates: np.ndarray  # (n_donors, n_samples, n_components) on unperturbed bulk
    lodo_mean: np.ndarray  # (n_samples, n_components)
    lodo_interval: np.ndarray  # (2, n_samples, n_components)
    noise_estimates: np.ndarray  # (n_noise_reps, n_samples, n_components) on full reference
    noise_mean: np.ndarray  # (n_samples, n_components)
    noise_interval: np.ndarray  # (2, n_samples, n_components)
    factorial_estimates: np.ndarray | None  # (n_donors, n_noise_reps, n_samples, n_components)
    total_interval: np.ndarray  # (2, n_samples, n_components)
    variance_shares: dict[str, np.ndarray] | None  # ANOVA fractions per component (factorial only)


def _validate_nonneg_2d(arr: np.ndarray, name: str) -> np.ndarray:
    mat = np.asarray(arr, dtype=np.float64)
    if mat.ndim != 2 or mat.shape[0] == 0 or mat.shape[1] == 0:
        raise ValueError(f"{name} must be a non-empty 2D array, got shape {mat.shape}")
    if not np.all(np.isfinite(mat)) or np.any(mat < 0):
        raise ValueError(f"{name} must contain finite non-negative values")
    return mat


def _as_bulk_matrix(bulk: np.ndarray) -> tuple[np.ndarray, bool]:
    arr = np.asarray(bulk, dtype=np.float64)
    if arr.ndim == 1:
        if arr.size == 0:
            raise ValueError("bulk must be non-empty")
        if not np.all(np.isfinite(arr)) or np.any(arr < 0):
            raise ValueError("bulk must contain finite non-negative values")
        return arr[:, None], True
    return _validate_nonneg_2d(arr, "bulk"), False


def _simplex_normalize(weights: np.ndarray) -> np.ndarray:
    totals = weights.sum(axis=1, keepdims=True)
    out = np.full_like(weights, np.nan, dtype=np.float64)
    positive = totals[:, 0] > 0
    out[positive] = weights[positive] / totals[positive]
    return out


def nnls_deconvolve(
    signature: np.ndarray,
    bulk: np.ndarray,
    *,
    normalize: bool = True,
) -> NNLSResult:
    """Estimate cell-type fractions via closed-simplex non-negative least squares (NNLS).

    Parameters
    ----------
    signature : np.ndarray
        Reference signature matrix of shape ``(n_genes, n_cell_types)``, linear non-negative scale.
    bulk : np.ndarray
        Bulk expression matrix of shape ``(n_genes, n_samples)`` or 1D vector ``(n_genes,)``,
        on the same linear scale and gene order as ``signature``.
    normalize : bool
        If True (default), normalize per-sample weights to sum to 1 (NaN if all weights are zero).

    Returns
    -------
    NNLSResult
        Estimated fractions, raw NNLS weights, and relative L2 reconstruction residual per sample.
    """
    sig = _validate_nonneg_2d(signature, "signature")
    bulk_mat, _ = _as_bulk_matrix(bulk)
    if sig.shape[0] != bulk_mat.shape[0]:
        raise ValueError(
            f"gene dimension mismatch: signature has {sig.shape[0]}, bulk has {bulk_mat.shape[0]}"
        )
    n_samples = bulk_mat.shape[1]
    n_types = sig.shape[1]
    raw = np.empty((n_samples, n_types), dtype=np.float64)
    rel_res = np.empty(n_samples, dtype=np.float64)
    for j in range(n_samples):
        y = bulk_mat[:, j]
        w, rnorm = nnls(sig, y)
        raw[j] = w
        y_norm = float(np.linalg.norm(y))
        rel_res[j] = rnorm / y_norm if y_norm > 0 else 0.0
    fractions = _simplex_normalize(raw) if normalize else raw.copy()
    return NNLSResult(fractions=fractions, raw_weights=raw, relative_residual=rel_res)


def semi_supervised_nmf_baseline(
    signature: np.ndarray,
    bulk: np.ndarray,
    *,
    n_unknown: int = 1,
    max_iter: int = DEFAULT_NMF_MAX_ITER,
    tol: float = DEFAULT_NMF_TOL,
    seed: int = 0,
) -> SemiNMFResult:
    """Open-simplex baseline fixing ``signature`` and learning ``n_unknown`` free NMF column(s).

    Solves ``min_{W_unk >= 0, H >= 0} ||Y - [W_known, W_unk] H||_F^2`` via alternating NNLS,
    rescaling each column of ``W_unk`` at every iteration to the median L1 norm of ``W_known``
    so unknown fractions are comparable in scale to known reference cell types.

    Parameters
    ----------
    signature : np.ndarray
        Fixed known signature matrix ``(n_genes, n_known)`` on linear non-negative scale.
    bulk : np.ndarray
        Bulk expression matrix ``(n_genes, n_samples)`` or 1D vector ``(n_genes,)`` on the same
        linear scale as ``signature``.
    n_unknown : int
        Number of free unknown components (default 1).
    max_iter : int
        Maximum alternating NNLS iterations.
    tol : float
        Convergence tolerance on relative Frobenius objective change and max fraction change.
    seed : int
        Seed controlling random initialization of ``W_unk``.

    Returns
    -------
    SemiNMFResult
        Known fractions, unknown fractions, learned L1-scaled unknown profile(s), residuals, and
        convergence metadata.
    """
    sig = _validate_nonneg_2d(signature, "signature")
    bulk_mat, _ = _as_bulk_matrix(bulk)
    if sig.shape[0] != bulk_mat.shape[0]:
        raise ValueError(
            f"gene dimension mismatch: signature has {sig.shape[0]}, bulk has {bulk_mat.shape[0]}"
        )
    if int(n_unknown) < 1:
        raise ValueError(f"n_unknown must be >= 1, got {n_unknown}")
    if int(max_iter) < 1:
        raise ValueError(f"max_iter must be >= 1, got {max_iter}")
    if tol <= 0:
        raise ValueError(f"tol must be > 0, got {tol}")

    col_sums = sig.sum(axis=0)
    if np.any(col_sums <= 0):
        raise ValueError("every column of signature must have positive total expression")
    target_l1 = float(np.median(col_sums))

    n_genes, n_known = sig.shape
    n_samples = bulk_mat.shape[1]
    r = int(n_unknown)
    rng = np.random.default_rng(seed)

    # Initialize W_unk from positive NNLS residuals with small seeded jitter
    init_nnls = nnls_deconvolve(sig, bulk_mat, normalize=False)
    pos_res = np.maximum(bulk_mat - sig @ init_nnls.raw_weights.T, 0.0)
    w_unk = np.empty((n_genes, r), dtype=np.float64)
    if float(pos_res.sum()) > 0:
        for u in range(r):
            mix_weights = rng.uniform(0.5, 1.5, size=n_samples)
            col = pos_res @ mix_weights
            col *= rng.uniform(0.85, 1.15, size=n_genes)
            col_l1 = float(col.sum())
            w_unk[:, u] = (
                col * (target_l1 / col_l1)
                if col_l1 > 0
                else rng.uniform(0.1, 1.0, size=n_genes) * (target_l1 / n_genes)
            )
    else:
        for u in range(r):
            col = rng.uniform(0.1, 1.0, size=n_genes)
            w_unk[:, u] = col * (target_l1 / float(col.sum()))

    h_full = np.zeros((n_known + r, n_samples), dtype=np.float64)
    y_fro = float(np.linalg.norm(bulk_mat, ord="fro"))
    prev_obj = np.inf
    prev_frac = np.full((n_samples, n_known + r), np.nan, dtype=np.float64)
    converged = False
    n_iter = 0

    for it in range(1, int(max_iter) + 1):
        n_iter = it
        w_full = np.concatenate([sig, w_unk], axis=1)

        # H-step: exact NNLS per sample
        for j in range(n_samples):
            h_full[:, j], _ = nnls(w_full, bulk_mat[:, j])

        h_known = h_full[:n_known, :]
        h_unk = h_full[n_known:, :]

        # W_unk-step: exact NNLS for E = Y - W_known H_known
        residual = bulk_mat - sig @ h_known
        if r == 1:
            denom = float(np.dot(h_unk[0], h_unk[0]))
            if denom > 0:
                w_unk[:, 0] = np.maximum((residual @ h_unk[0]) / denom, 0.0)
            else:
                w_unk[:, 0] = 0.0
        else:
            if float(np.sum(h_unk)) > 0:
                h_unk_t = h_unk.T
                for g in range(n_genes):
                    w_unk[g, :], _ = nnls(h_unk_t, residual[g, :])
            else:
                w_unk[:, :] = 0.0

        # Scale W_unk columns to target_l1 and counter-scale H_unk so W_unk @ H_unk is invariant
        for u in range(r):
            l1 = float(w_unk[:, u].sum())
            if l1 > 0:
                scale = target_l1 / l1
                w_unk[:, u] *= scale
                h_unk[u, :] /= scale
            else:
                h_unk[u, :] = 0.0
        h_full[n_known:, :] = h_unk

        # Objective and convergence check
        recon = sig @ h_known + w_unk @ h_unk
        obj = float(np.linalg.norm(bulk_mat - recon, ord="fro"))
        frac = _simplex_normalize(h_full.T)
        rel_obj_change = (
            abs(prev_obj - obj) / max(prev_obj, y_fro * 1e-12, 1e-12)
            if np.isfinite(prev_obj)
            else np.inf
        )
        exact_fit = obj <= y_fro * 1e-12
        max_frac_change = (
            float(np.nanmax(np.abs(frac - prev_frac)))
            if np.all(np.isfinite(prev_frac)) and np.all(np.isfinite(frac))
            else np.inf
        )
        if (exact_fit or rel_obj_change < tol) and max_frac_change < tol:
            converged = True
            break
        prev_obj = obj
        prev_frac = frac

    # Final H-step consistent with converged W_unk
    w_full = np.concatenate([sig, w_unk], axis=1)
    for j in range(n_samples):
        h_full[:, j], _ = nnls(w_full, bulk_mat[:, j])

    final_recon = w_full @ h_full
    y_norms = np.linalg.norm(bulk_mat, axis=0)
    res_norms = np.linalg.norm(bulk_mat - final_recon, axis=0)
    rel_res = np.where(y_norms > 0, res_norms / np.where(y_norms > 0, y_norms, 1.0), 0.0)
    all_frac = _simplex_normalize(h_full.T)
    return SemiNMFResult(
        known_fractions=all_frac[:, :n_known],
        unknown_fractions=all_frac[:, n_known:],
        unknown_profile=w_unk,
        relative_residual=rel_res,
        n_iter=n_iter,
        converged=converged,
    )


def perturb_bulk_counts_fixed_libsize(
    counts: np.ndarray,
    *,
    tau: float = DEFAULT_NOISE_TAU,
    n_reps: int = DEFAULT_N_NOISE_REPS,
    seed: int = 0,
) -> np.ndarray:
    r"""Perturb raw bulk counts via Gamma-Multinomial resampling at exact library size.

    For each expressed gene ($y_g > 0$), draws a multiplicative overdispersion factor
    $u_g \sim \mathrm{Gamma}(\text{shape}=1/\tau^2,\; \text{scale}=\tau^2)$ (mean 1,
    CV = $\tau$), forms perturbed probabilities $\tilde{\pi}_g = y_g u_g / \sum_h y_h u_h$
    (keeping exact zeros at 0), and draws integer counts
    $y' \sim \mathrm{Multinomial}(N,\; \tilde{\pi})$ with exact total library size
    $N = \sum_g y_g$.

    Parameters
    ----------
    counts : np.ndarray
        Non-negative integer count vector ``(n_genes,)`` or matrix ``(n_genes, n_samples)``.
    tau : float
        Per-gene overdispersion CV (> 0). Default ``0.10`` (~4% total read mass reassigned);
        ``0.25`` reassigns ~10% of total read mass.
    n_reps : int
        Number of perturbed replicates to generate (>= 1).
    seed : int
        Seed from which each replicate's independent RNG is spawned via ``SeedSequence``.

    Returns
    -------
    np.ndarray
        Integer count array of shape ``(n_reps, n_genes)`` for 1D input or
        ``(n_reps, n_genes, n_samples)`` for 2D input, preserving exact per-sample sums.
    """
    arr = np.asarray(counts)
    if arr.ndim not in (1, 2) or arr.size == 0:
        raise ValueError(f"counts must be a non-empty 1D or 2D array, got shape {arr.shape}")
    if not np.all(np.isfinite(arr)) or np.any(arr < 0):
        raise ValueError("counts must contain finite non-negative values")
    if not np.issubdtype(arr.dtype, np.integer) and not np.all(np.equal(np.mod(arr, 1), 0)):
        raise ValueError(
            "counts must be integer-valued; use perturb_bulk_tpm_fixed_sum for TPM/CPM"
        )
    if tau <= 0 or not np.isfinite(tau):
        raise ValueError(f"tau must be finite and > 0, got {tau}")
    if int(n_reps) < 1:
        raise ValueError(f"n_reps must be >= 1, got {n_reps}")

    is_1d = arr.ndim == 1
    mat = arr.astype(np.int64, copy=False)[:, None] if is_1d else arr.astype(np.int64, copy=False)
    n_genes, n_samples = mat.shape
    shape_param = 1.0 / (tau * tau)
    scale_param = tau * tau

    out = np.zeros((int(n_reps), n_genes, n_samples), dtype=np.int64)
    totals = mat.sum(axis=0)
    nz_masks = [mat[:, j] > 0 for j in range(n_samples)]
    nz_counts = [mat[nz_masks[j], j].astype(np.float64) for j in range(n_samples)]

    for r_idx, child in enumerate(np.random.SeedSequence(seed).spawn(int(n_reps))):
        rng = np.random.default_rng(child)
        for j in range(n_samples):
            total_j = int(totals[j])
            if total_j == 0:
                continue
            mask = nz_masks[j]
            u = rng.gamma(shape=shape_param, scale=scale_param, size=nz_counts[j].size)
            weighted = nz_counts[j] * u
            weight_sum = float(weighted.sum())
            probs = weighted / weight_sum if weight_sum > 0 else nz_counts[j] / float(total_j)
            out[r_idx, mask, j] = rng.multinomial(total_j, probs)

    return out[:, :, 0] if is_1d else out


def perturb_bulk_tpm_fixed_sum(
    tpm: np.ndarray,
    *,
    tau: float = DEFAULT_NOISE_TAU,
    n_reps: int = DEFAULT_N_NOISE_REPS,
    seed: int = 0,
) -> np.ndarray:
    """Perturb linear TPM/CPM bulk expression via multiplicative Gamma noise at exact sum.

    Use when raw counts are unavailable; preserves every sample's exact total sum (e.g. $10^6$)
    and keeps exact zeros at 0.

    Parameters
    ----------
    tpm : np.ndarray
        Linear non-negative TPM/CPM vector ``(n_genes,)`` or matrix ``(n_genes, n_samples)``.
    tau : float
        Per-gene overdispersion CV (> 0).
    n_reps : int
        Number of perturbed replicates (>= 1).
    seed : int
        Master seed spawned via ``SeedSequence``.

    Returns
    -------
    np.ndarray
        Perturbed array of shape ``(n_reps, n_genes)`` or ``(n_reps, n_genes, n_samples)``.
    """
    mat, is_1d = _as_bulk_matrix(tpm)
    if tau <= 0 or not np.isfinite(tau):
        raise ValueError(f"tau must be finite and > 0, got {tau}")
    if int(n_reps) < 1:
        raise ValueError(f"n_reps must be >= 1, got {n_reps}")

    n_genes, n_samples = mat.shape
    shape_param = 1.0 / (tau * tau)
    scale_param = tau * tau
    totals = mat.sum(axis=0)
    nz_masks = [mat[:, j] > 0 for j in range(n_samples)]
    nz_vals = [mat[nz_masks[j], j] for j in range(n_samples)]

    out = np.zeros((int(n_reps), n_genes, n_samples), dtype=np.float64)
    for r_idx, child in enumerate(np.random.SeedSequence(seed).spawn(int(n_reps))):
        rng = np.random.default_rng(child)
        for j in range(n_samples):
            if totals[j] == 0:
                continue
            mask = nz_masks[j]
            u = rng.gamma(shape=shape_param, scale=scale_param, size=nz_vals[j].size)
            weighted = nz_vals[j] * u
            w_sum = float(weighted.sum())
            out[r_idx, mask, j] = weighted * (totals[j] / w_sum) if w_sum > 0 else nz_vals[j]
    return out[:, :, 0] if is_1d else out


def leave_one_donor_out_splits(
    donors: Sequence[object],
) -> list[tuple[object, tuple[object, ...]]]:
    """Return deterministic ``(held_out_donor, retained_donors)`` pairs for LODO stability.

    Donors are ordered by ``str(donor)`` (ties in order of first appearance), independent of
    ``PYTHONHASHSEED``.

    Parameters
    ----------
    donors : Sequence[object]
        Reference donor identifiers (at least 2 distinct donors, no missing values).

    Returns
    -------
    list[tuple[object, tuple[object, ...]]]
        Pairs of ``(held_out_donor, retained_donors)`` in deterministic order.
    """
    raw = list(donors)
    if any(d is None or (isinstance(d, float) and np.isnan(d)) for d in raw):
        raise ValueError("donors contain missing values")
    unique = sorted(dict.fromkeys(raw), key=str)
    if len(unique) < 2:
        raise ValueError(f"LODO requires at least 2 distinct donors, got {len(unique)}")
    return [(held_out, tuple(d for d in unique if d != held_out)) for held_out in unique]


def _empirical_interval(
    samples: np.ndarray,
    axis: int = 0,
    quantiles: tuple[float, float] = PERTURBATION_QUANTILES,
) -> np.ndarray:
    return np.nanquantile(samples, quantiles, axis=axis)


def _factorial_variance_shares(factorial: np.ndarray) -> dict[str, np.ndarray]:
    """Two-way balanced sum-of-squares decomposition across ``(donor, rep)`` per component."""
    grand = np.nanmean(factorial, axis=(0, 1), keepdims=True)
    donor_mean = np.nanmean(factorial, axis=1, keepdims=True)
    rep_mean = np.nanmean(factorial, axis=0, keepdims=True)

    ss_total = np.nansum((factorial - grand) ** 2, axis=(0, 1))
    ss_donor = np.nansum((donor_mean - grand) ** 2, axis=(0, 1)) * factorial.shape[1]
    ss_rep = np.nansum((rep_mean - grand) ** 2, axis=(0, 1)) * factorial.shape[0]
    ss_inter = np.maximum(ss_total - ss_donor - ss_rep, 0.0)

    tot = ss_total.sum(axis=0)
    safe_tot = np.where(tot > 0, tot, 1.0)
    zero_mask = tot <= 0
    return {
        "donor_lodo": np.where(zero_mask, np.nan, ss_donor.sum(axis=0) / safe_tot),
        "bulk_noise_seed": np.where(zero_mask, np.nan, ss_rep.sum(axis=0) / safe_tot),
        "interaction": np.where(zero_mask, np.nan, ss_inter.sum(axis=0) / safe_tot),
    }


def evaluate_stability_grid(
    deconvolve_fn: Callable[[tuple[object, ...], np.ndarray, int], np.ndarray],
    ref_donors: Sequence[object],
    bulk: np.ndarray,
    *,
    deterministic: bool = True,
    tau: float = DEFAULT_NOISE_TAU,
    n_noise_reps: int = DEFAULT_N_NOISE_REPS,
    n_seeds: int = DEFAULT_N_SEEDS,
    mode: Literal["factorial", "cross"] = "factorial",
    bulk_is_counts: bool = True,
    seed: int = 0,
) -> StabilityResult:
    """Evaluate LODO x (bulk-noise / seed) stability while protecting final predictions.

    Enforces ``DECON-VAL-005``:

    - ``final_estimate`` is computed **strictly on the unperturbed ``bulk`` and full
      ``ref_donors``** (a single run if ``deterministic=True``, or the mean across ``n_seeds``
      independent seeds if ``deterministic=False``). Noise-perturbed bulk replicates are never
      averaged into ``final_estimate``.
    - ``mode="factorial"`` evaluates the full ``n_donors x n_noise_reps`` LODO x bulk-noise/seed
      grid and returns a two-way variance decomposition; ``mode="cross"`` evaluates only the two
      margins (all LODO on original bulk + all bulk-noise/seed runs on full reference) for
      computationally expensive methods.

    Parameters
    ----------
    deconvolve_fn : Callable[[tuple[object, ...], np.ndarray, int], np.ndarray]
        Callable taking ``(retained_donors, bulk_matrix, run_seed)`` and returning estimated
        proportions of shape ``(n_samples, n_components)``.
    ref_donors : Sequence[object]
        Identifiers of the reference donors (at least 2 distinct donors).
    bulk : np.ndarray
        Original unperturbed bulk matrix ``(n_genes, n_samples)`` (raw counts if
        ``bulk_is_counts=True``, else linear TPM/CPM).
    deterministic : bool
        True if ``deconvolve_fn`` is deterministic for fixed inputs; False if stochastic across
        seeds.
    tau : float
        Gamma-Multinomial overdispersion CV for bulk perturbation (default ``0.10``).
    n_noise_reps : int
        Number of perturbed bulk replicates (default ``20``).
    n_seeds : int
        Number of independent seeds on unperturbed bulk when ``deterministic=False`` (default 10).
    mode : {"factorial", "cross"}
        ``"factorial"`` evaluates the full LODO x bulk-noise grid; ``"cross"`` evaluates margins.
    bulk_is_counts : bool
        If True, uses ``perturb_bulk_counts_fixed_libsize``; if False, uses
        ``perturb_bulk_tpm_fixed_sum``.
    seed : int
        Master seed controlling all spawned perturbation and algorithm seeds.

    Returns
    -------
    StabilityResult
        Final unperturbed prediction plus LODO, bulk-noise/seed, and total 95% empirical
        perturbation intervals.
    """
    if mode not in ("factorial", "cross"):
        raise ValueError(f"mode must be 'factorial' or 'cross', got {mode!r}")
    if not deterministic and int(n_seeds) < 2:
        raise ValueError(f"n_seeds must be >= 2 for non-deterministic methods, got {n_seeds}")

    lodo_splits = leave_one_donor_out_splits(ref_donors)
    full_donors = tuple(sorted(dict.fromkeys(ref_donors), key=str))
    bulk_mat = np.asarray(bulk)
    if bulk_mat.ndim != 2:
        raise ValueError(
            f"bulk must be a 2D array (n_genes, n_samples), got shape {bulk_mat.shape}"
        )

    root_ss = np.random.SeedSequence(seed)
    ss_final, ss_perturb, ss_runs = root_ss.spawn(3)

    # 1. Final prediction: STRICTLY unperturbed bulk + full reference (DECON-VAL-005)
    if deterministic:
        final_run_seed = int(ss_final.generate_state(1)[0])
        final_estimate = np.asarray(
            deconvolve_fn(full_donors, bulk_mat, final_run_seed), dtype=np.float64
        )
        seed_estimates = None
        seed_sd = None
        seed_interval = None
        final_median_simplex = None
    else:
        final_seeds = [int(c.generate_state(1)[0]) for c in ss_final.spawn(int(n_seeds))]
        seed_estimates = np.stack(
            [
                np.asarray(deconvolve_fn(full_donors, bulk_mat, s), dtype=np.float64)
                for s in final_seeds
            ],
            axis=0,
        )
        final_estimate = np.nanmean(seed_estimates, axis=0)
        final_median_simplex = _simplex_normalize(np.nanmedian(seed_estimates, axis=0))
        seed_sd = np.nanstd(seed_estimates, axis=0, ddof=1)
        seed_interval = _empirical_interval(seed_estimates, axis=0)

    # 2. Generate library-size-preserving bulk perturbations
    perturb_seed = int(ss_perturb.generate_state(1)[0])
    if bulk_is_counts:
        perturbed_bulks = perturb_bulk_counts_fixed_libsize(
            bulk_mat, tau=tau, n_reps=n_noise_reps, seed=perturb_seed
        )
    else:
        perturbed_bulks = perturb_bulk_tpm_fixed_sum(
            bulk_mat, tau=tau, n_reps=n_noise_reps, seed=perturb_seed
        )

    ss_lodo, ss_noise, ss_fact = ss_runs.spawn(3)
    lodo_run_seeds = [int(c.generate_state(1)[0]) for c in ss_lodo.spawn(len(lodo_splits))]
    noise_run_seeds = [int(c.generate_state(1)[0]) for c in ss_noise.spawn(int(n_noise_reps))]

    # 3. Marginal LODO runs on unperturbed bulk
    lodo_estimates = np.stack(
        [
            np.asarray(deconvolve_fn(retained, bulk_mat, run_seed), dtype=np.float64)
            for (_, retained), run_seed in zip(lodo_splits, lodo_run_seeds, strict=True)
        ],
        axis=0,
    )
    lodo_mean = np.nanmean(lodo_estimates, axis=0)
    lodo_interval = _empirical_interval(lodo_estimates, axis=0)

    # 4. Marginal bulk-noise (+ independent run seed) runs on full reference
    noise_estimates = np.stack(
        [
            np.asarray(deconvolve_fn(full_donors, perturbed_bulks[r], run_seed), dtype=np.float64)
            for r, run_seed in enumerate(noise_run_seeds)
        ],
        axis=0,
    )
    noise_mean = np.nanmean(noise_estimates, axis=0)
    noise_interval = _empirical_interval(noise_estimates, axis=0)

    # 5. Optional full factorial LODO x (bulk-noise / seed) square
    if mode == "factorial":
        n_d = len(lodo_splits)
        n_r = int(n_noise_reps)
        fact_seeds = [int(c.generate_state(1)[0]) for c in ss_fact.spawn(n_d * n_r)]
        fact_rows = []
        idx = 0
        for _, retained in lodo_splits:
            rep_rows = []
            for r in range(n_r):
                rep_rows.append(
                    np.asarray(
                        deconvolve_fn(retained, perturbed_bulks[r], fact_seeds[idx]),
                        dtype=np.float64,
                    )
                )
                idx += 1
            fact_rows.append(np.stack(rep_rows, axis=0))
        factorial_estimates = np.stack(fact_rows, axis=0)
        flat = factorial_estimates.reshape(-1, *final_estimate.shape)
        total_interval = _empirical_interval(flat, axis=0)
        variance_shares = _factorial_variance_shares(factorial_estimates)
    else:
        factorial_estimates = None
        combined = np.concatenate([lodo_estimates, noise_estimates], axis=0)
        total_interval = _empirical_interval(combined, axis=0)
        variance_shares = None

    return StabilityResult(
        final_estimate=final_estimate,
        final_median_simplex=final_median_simplex,
        seed_estimates=seed_estimates,
        seed_sd=seed_sd,
        seed_interval=seed_interval,
        lodo_donors=tuple(held_out for held_out, _ in lodo_splits),
        lodo_estimates=lodo_estimates,
        lodo_mean=lodo_mean,
        lodo_interval=lodo_interval,
        noise_estimates=noise_estimates,
        noise_mean=noise_mean,
        noise_interval=noise_interval,
        factorial_estimates=factorial_estimates,
        total_interval=total_interval,
        variance_shares=variance_shares,
    )


def plot_dual_interval_scatter(
    x_center: np.ndarray,
    x_interval: np.ndarray,
    y_center: np.ndarray,
    y_interval: np.ndarray,
    *,
    component_names: Sequence[str] | None = None,
    xlabel: str = "LODO mean (95% perturbation interval)",
    ylabel: str = "Bulk-noise / seed mean (95% perturbation interval)",
    title: str | None = None,
    ax=None,
):
    """Plot a scatter chart with dual 95% empirical perturbation intervals on X and Y axes.

    Supports either 1D arrays (one component across samples) or 2D arrays
    ``(n_samples, n_components)`` colored by component. Works for both intra-method stability
    (LODO vs. bulk-noise/seed) and inter-method comparison (Method A vs. Method B).

    Parameters
    ----------
    x_center : np.ndarray
        Point centres along the X axis, shape ``(n_samples,)`` or ``(n_samples, n_components)``.
    x_interval : np.ndarray
        Empirical 95% interval ``(2, *x_center.shape)`` with lower bound at index 0 and upper at 1.
    y_center : np.ndarray
        Point centres along the Y axis, matching ``x_center.shape``.
    y_interval : np.ndarray
        Empirical 95% interval ``(2, *y_center.shape)``.
    component_names : Sequence[str] | None
        Optional legend labels per component column.
    xlabel : str
        Label for the X axis.
    ylabel : str
        Label for the Y axis.
    title : str | None
        Optional plot title.
    ax : matplotlib.axes.Axes | None
        Existing axes to draw on; creates a new figure when None.

    Returns
    -------
    matplotlib.axes.Axes
        Axes containing the dual-interval scatter plot.
    """
    import matplotlib.pyplot as plt

    xc = np.asarray(x_center, dtype=np.float64)
    yc = np.asarray(y_center, dtype=np.float64)
    xi = np.asarray(x_interval, dtype=np.float64)
    yi = np.asarray(y_interval, dtype=np.float64)

    if xc.shape != yc.shape:
        raise ValueError(f"x_center and y_center shapes differ: {xc.shape} vs {yc.shape}")
    if xi.shape != (2, *xc.shape) or yi.shape != (2, *yc.shape):
        raise ValueError("x_interval and y_interval must have shape (2, *center.shape)")

    if xc.ndim == 1:
        xc = xc[:, None]
        yc = yc[:, None]
        xi = xi[:, :, None]
        yi = yi[:, :, None]
    elif xc.ndim != 2:
        raise ValueError(f"centers must be 1D or 2D, got {xc.ndim}D")

    n_comp = xc.shape[1]
    labels = (
        list(component_names)
        if component_names is not None
        else [f"Component {k}" for k in range(n_comp)]
    )
    if len(labels) != n_comp:
        raise ValueError(f"expected {n_comp} component_names, got {len(labels)}")

    if ax is None:
        _, ax = plt.subplots(figsize=(5.5, 5.5))

    for k, label in enumerate(labels):
        xerr = np.vstack(
            [
                np.maximum(xc[:, k] - xi[0, :, k], 0.0),
                np.maximum(xi[1, :, k] - xc[:, k], 0.0),
            ]
        )
        yerr = np.vstack(
            [
                np.maximum(yc[:, k] - yi[0, :, k], 0.0),
                np.maximum(yi[1, :, k] - yc[:, k], 0.0),
            ]
        )
        ax.errorbar(
            xc[:, k],
            yc[:, k],
            xerr=xerr,
            yerr=yerr,
            fmt="o",
            markersize=4.5,
            elinewidth=1.0,
            capsize=2.0,
            alpha=0.8,
            label=label,
        )

    all_vals = np.concatenate([xi.ravel(), yi.ravel(), xc.ravel(), yc.ravel()])
    finite = all_vals[np.isfinite(all_vals)]
    lo = min(0.0, float(finite.min())) if finite.size else 0.0
    hi = max(1.0, float(finite.max())) if finite.size else 1.0
    pad = 0.03 * (hi - lo)
    ax.plot([lo, hi], [lo, hi], linestyle="--", color="0.5", linewidth=1.0, zorder=0)
    ax.set_xlim(lo - pad, hi + pad)
    ax.set_ylim(lo - pad, hi + pad)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)
    if n_comp > 1 or component_names is not None:
        ax.legend(frameon=False, fontsize="small")
    return ax
