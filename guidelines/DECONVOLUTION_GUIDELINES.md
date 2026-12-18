# Cell-type deconvolution guidelines

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 4.0.0 (2026-12-18)
>
> Key words **MUST**, **SHOULD**, **MAY** follow RFC 2119. Bracketed keys point to `OMICS_REFERENCES.md`; keys with a
> dagger point to `STATISTICS_REFERENCES.md`. Each rule is followed by ***Why***, ***Trade-off*** and
> ***Deviate when*** where they apply.
> A rule without a key word is a default with the force of SHOULD. Rules carry stable identifiers (e.g.
> `DECON-EST-001`); overrides refer to them (`CODING_GUIDELINES.md` §0, rule identifiers).

## 0. Scope

*Read when:* you start a project that estimates the cell-type composition of bulk RNA-seq samples from a single-cell
reference, decide whether this guide or the spatial guide applies, or choose which companion guides to copy.

* Estimating cell-type composition of bulk RNA-seq samples from a single-cell or single-nucleus reference—including
  explicit quantification of unrepresented / unexplained ("unknown") cellular content—and using the estimates
  downstream. Spot deconvolution of spatial data is covered in `SPATIAL_GUIDELINES.md` §7; §8 below lists what
  transfers.
* Copy with `RNASEQ_BULK_GUIDELINES.md`, `SCRNASEQ_GUIDELINES.md`, `STATISTICS_GUIDELINES.md` and
  `OMICS_REFERENCES.md`.
* Main use case in mind: postmortem human brain and spinal cord bulk RNA-seq with snRNA-seq references; the rules are
  general.

## 1. What deconvolution estimates

*Read when:* you interpret, label or compare deconvolution estimates (proportions, RNA fractions, abundance scores,
unknown / unexplained fractions); document a method's input scale, genes, estimand, simplex constraints, determinism
and validation; or judge how reliably a cell type or subtype can be estimated.

* `DECON-EST-001` **The estimand depends on the method; record it.** Without a correction for RNA content per cell type, an
  estimate is closer to the fraction of RNA contributed by each cell type than to the fraction of cells. Some
  methods include a correction (Rectangle corrects cell-type-specific mRNA content bias by default [Eder 2026]; MuSiC
  uses cell-size factors estimated from the reference [Wang 2019]; BLEND estimates RNA fractions and accepts an
  optional cell-size vector [Huang 2025]); others estimate fractions of reads or report cell proportions relative to
  the reference cells. RNA fractions, cell proportions and abundance scores are not synonyms.
  * *Why:* a neuron contributes far more RNA than a microglial cell. In human brain, common methods gave concordant but
    biased neuronal fractions, and even a matched snRNA-seq reference did not remove the bias [Sosina 2021]. Absolute
    cell fractions require mRNA-content renormalization [Racle 2017; Monaco 2019].
  * *Consequence:* name the estimand in results ("estimated RNA fraction", "estimated cell proportion"), treat
    absolute values as uncertain unless validated against cell counts (§5), and prefer comparisons between groups.
    A comparison between groups cancels only a bias common to the groups; a bias that differs between groups (e.g.
    RNA content per cell that changes with the condition) does not cancel.
  * *Note:* Accuracy depends on how distinct the cell types are: methods work for cell types with specific
    signatures and fail for "fuzzy" ones [Sturm 2019]. Closely related subtypes are estimated less reliably than major
    classes.
* `DECON-EST-002` **Method contract table**: for each method used, the project records the input scale of bulk and reference (as
  documented by the method), the genes used, whether cell size or RNA content is modelled, the estimand, the simplex
  constraint (`open` with an unknown/unexplained component versus `closed` summing to 1 over known types), algorithmic
  determinism, and the validation result. Examples, to be checked against the documentation of the installed version:

  | Method | Input scale (documented) | RNA content / cell size | Simplex / unknown component | Determinism | Reported quantity |
  |---|---|---|---|---|---|
  | Rectangle | bulk TPM (internally scaled to $10^6$); single-cell raw counts (`AnnData`) | mRNA bias factors (`correct_mrna_bias=True`) | **open**: $\sum \text{known} \le 1$, explicit `Unknown` + per-gene residuals | deterministic by default (internal seeds fixed in code) | cell-type proportions + `Unknown` fraction |
  | Deconomix (ADTD) | linear bulk and single-cell expression | gene-weighted linear model | **open**: estimates hidden background fraction and consensus profile | deterministic (optimization; hyperparameter search may vary) | cell-type fractions + hidden background + cell-type regulation |
  | DICEPro | linear bulk and reference signature matrix (backend-dependent) | backend-dependent | **open**: semi-supervised backend + unsupervised NMF unknown component(s) | **stochastic** (random hyperparameter search + NMF) | known + discovered unknown proportions (`$H`) and profiles (`$W`) |
  | DeconX | preprocessed bulk and scRNA-seq counts | not modelled explicitly | **open**: iterative autoencoder residual distillation of $r$ missing types | **stochastic** (neural network training) | known + discovered missing cell-type proportions and pseudo-cells |
  | Semi-supervised NMF baseline (§4) | linear, same normalization as reference profiles | optional column scaling | **open**: fixed $W_{\text{known}}$ + 1 free non-negative column $w_{\text{unk}}$ | **stochastic** (initialization of $w_{\text{unk}}$) | RNA fractions + 1 unexplained component |
  | BLEND | bulk raw counts; list of linear multi-study references | optional `cell_size` vector | **closed** ($\sum \text{known} = 1$) | deterministic (`mixSQP`, `EMMAP`) or **stochastic** (`GIBBS`) | RNA fractions (or cell proportions with `cell_size`) |
  | Bisque | bulk read counts; single-cell counts | not modelled explicitly | **closed** ($\sum \text{known} = 1$) | deterministic | cell-type proportions relative to the reference |
  | hspe | log-scale expression | not modelled | **closed** ($\sum \text{known} = 1$) | deterministic | mixing proportions |
  | MuSiC / MuSiC2 | linear scale | cell-size factors from the reference | **closed** ($\sum \text{known} = 1$) | deterministic | cell-type proportions |
  | BayesPrism / InstaPrism | raw counts (bulk and reference) | not modelled | **closed** ($\sum \text{known} = 1$) | **stochastic** (`BayesPrism`, Gibbs) / deterministic (`InstaPrism`) | fraction of reads per cell type; cell-type expression |
  | NNLS baseline (§4) | linear, same normalization as the reference profiles | not modelled | **closed** (when normalized to 1); record raw residual norm | deterministic | RNA fractions |

* `DECON-EST-004` **Treat the `Unknown` / unexplained fraction as unattributed bulk signal, not directly as "% missing cells".**
  Open-simplex and residual-based methods quantify the fraction of bulk expression not accounted for by the reference
  model [Eder 2026; Mensching-Buhr 2026; Ba 2026; Fan 2026]. That quantity conflates four distinct sources:
  1. genuine cell types absent from the reference (`DECON-REFR-002`) [Avila Cobos 2020; Ivich 2025];
  2. **material / platform mismatch (`DECON-REFR-005`)**—especially cytoplasmic, mitochondrial and neuritic transcripts
     abundant in whole-tissue bulk RNA-seq but depleted in snRNA-seq references;
  3. disease- or condition-induced cell-state shifts not represented in a healthy reference;
  4. gene-length, capture, or scaling discrepancies between bulk and reference.
  * *Consequence:* **MUST NOT** interpret raw `Unknown` values as the true proportion of missing cells without first
    calibrating the complete-reference baseline floor (`DECON-VAL-001`) and inspecting the genes driving the residual
    (`DECON-VAL-003`).

## 2. Reference

*Read when:* you choose, build or quality-check a single-cell or single-nucleus reference for deconvolution; decide its
tissue, region, donors, cell types, granularity or material (nuclei versus whole cells); or select marker genes from it.

* `DECON-REFR-001` **Same tissue and, ideally, same region** as the bulk samples. Brain signatures are region-specific, and signatures
  from cultured cells perform worse [Sutton 2022].
* `DECON-REFR-002` **Contains all cell types expected in the tissue**; missing types degrade every estimate in closed-simplex
  models [Avila Cobos 2020] and leave detectable footprints in deconvolution residuals [Ivich 2025]. When completeness
  cannot be guaranteed—the typical case in diseased tissue or dissociation-biased atlases—use an open-simplex method
  (`DECON-METH-001`) and diagnose residuals (`DECON-VAL-003`).
* `DECON-REFR-003` **Several donors**: methods such as MuSiC weight genes by their consistency across subjects [Wang 2019],
  multi-reference ensembles (SCDC, BLEND) reduce study-specific bias [Dong 2020; Huang 2025], and multiple donors are
  required for leave-one-donor-out stability assessment (`DECON-VAL-005`).
* `DECON-REFR-004` **Granularity matches the question**: start with major classes (neurons by broad class, astrocytes,
  oligodendrocytes, OPCs, microglia, endothelial cells); go finer only if validation (§5) supports it.
* `DECON-REFR-005` **Nuclei versus whole-tissue bulk**: snRNA-seq lacks cytoplasmic RNA, while tissue bulk contains it.
  This mismatch inflates residual-based `Unknown` estimates (`DECON-EST-004`). Pair open-simplex methods with a
  closed-simplex contrast that models bulk-versus-reference technical differences (Bisque [Jew 2020] or multi-reference
  BLEND [Huang 2025]), calibrate the snRNA-seq baseline `Unknown` floor (`DECON-VAL-001`), or use a reference profiled
  on the same material where available [Avila Cobos 2023].
* `DECON-REFR-006` **Marker selection**: select genes specific to each cell type in the reference (e.g. ratio of expression in the
  target type to the next highest type, the "Mean Ratio" approach [Huuki-Myers 2025], or Rectangle's condition-number
  optimized hierarchical selection [Eder 2026]); methods that operate on the full transcriptome (BLEND, BayesPrism) or
  reconstruct all reference genes for residual estimation (Rectangle's `Unknown` step) document both the marker subset
  and the full reconstruction gene set.
* `DECON-REFR-007` **Reference QC (quality control)**: ambient-corrected counts, doublets removed, annotation verified
  (`SCRNASEQ_GUIDELINES.md` §4 and §9).

## 3. Data preparation

*Read when:* you prepare bulk and reference matrices for deconvolution: match gene identifiers and annotation releases,
choose raw counts, CPM, TPM or a log scale, or normalize the input of a method.

* `DECON-PREP-001` **Use the input scale that each method documents.** Linear mixing models (Rectangle, Deconomix, DICEPro,
  NNLS, semi-supervised NMF, MuSiC, Bisque, BayesPrism, BLEND) express a bulk profile as a weighted sum of cell-type
  profiles, which is additive only on the linear scale [Avila Cobos 2020]; some methods (hspe) are designed for
  log-scale input.
* `DECON-PREP-002` **Use the same gene identifiers and annotation release in reference and bulk; keep genes measured in
  both.**
* `DECON-PREP-003` **Normalize only as the method requires**: some take raw counts and normalize internally (Bisque,
  BayesPrism, BLEND); Rectangle takes bulk TPM (and scales rows to $10^6$ internally) with raw single-cell counts; for
  methods without their own normalization (NNLS, semi-supervised NMF), use counts per million (CPM) or transcripts per
  million (TPM) consistently in bulk and reference. Never use VST (variance-stabilizing transformation) values, and
  never log-transformed values for a method that expects linear input.
* `DECON-PREP-004` **Retain unnormalized bulk raw counts alongside normalized matrices** so that library-size-preserving count
  perturbations (`DECON-VAL-005`) can be generated at the count level before any method-specific normalization (TPM/CPM).

## 4. Methods

*Read when:* you choose, run or add a deconvolution method or baseline; decide between open-simplex (unknown-aware) and
closed-simplex methods; handle cross-platform differences; or reconcile method disagreement.

* `DECON-METH-001` **Prefer open-simplex (unknown-aware) methods as the primary estimator; deprioritize closed-simplex
  methods as standalone estimators.** Default primary method: **Rectangle** (Python, `rectanglepy`, `scverse`)
  [Eder 2026].
  * *Why:* real bulk tissues—especially diseased cohorts and dissociation-sensitive organs—rarely satisfy the
    complete-reference assumption; forcing $\sum \text{known} = 1$ pushes unrepresented signal into known cell types
    [Avila Cobos 2020; Ivich 2025]. Rectangle combines multiscale coarse-to-fine deconvolution, mRNA-content bias
    correction, scalability to large atlases, explicit `Unknown` estimation, and gene-level residual diagnostics
    [Eder 2026].
  * *Trade-off:* Rectangle is a recent method and—unlike Bisque/hspe [Huuki-Myers 2025]—lacks orthogonal
    RNAScope/histology benchmarks in postmortem human brain with snRNA-seq references, where nuclear-versus-cytoplasmic
    differences (`DECON-REFR-005`) can inflate `Unknown`.
  * *Deviate when:* local validation (§5) or orthogonal ground truth shows that snRNA-seq/bulk mismatch dominates
    unknown-content estimation, in which case elevate the validated closed-simplex method (`Bisque`, `hspe`, or `BLEND`)
    while still reporting the open-simplex `Unknown` and residual diagnostics.
* `DECON-METH-002` **Run a tiered sensitivity suite** combining:
  1. **A second, methodologically distinct open-simplex method** to contrast assumptions about unrepresented signal:
     * **Deconomix** (Python, ADTD): optimizes gene weights and estimates a single hidden background fraction and
       consensus profile plus cell-type-specific expression changes [Mensching-Buhr 2026];
     * **DICEPro** (R, semi-supervised): wraps a supervised backend with unsupervised NMF and automated Pareto-frontier
       hyperparameter tuning to recover missing components [Ba 2026];
     * **DeconX** (Python/PyTorch): iteratively distills deconvolution residuals with an autoencoder to infer the
       number, proportions, and pseudo-cell profiles of multiple reference-missing cell types [Fan 2026].
  2. **One closed-simplex contrast** (deprioritized as a standalone estimator, retained for sensitivity and
     `DECON-REFR-005` diagnosis):
     * **BLEND** (R, hierarchical Bayesian multi-reference integration; benchmarked in human cortex) [Huang 2025] when
       multiple references or heterogeneous studies are available; or
     * **Bisque** [Jew 2020] / **hspe** [Huuki-Myers 2025] for single-reference snRNA-seq brain cohorts; or
     * **MuSiC2** [Fan 2022] / **InstaPrism** [Hu 2024] when multi-condition bias or cell-type expression is the focus.
  3. **Two simple linear baselines** (Recipe: `recipes/deconvolution/stability.py`):
     * **NNLS** on marker genes (closed-simplex linear baseline; record its relative reconstruction residual);
     * **1-component semi-supervised NMF** (open-simplex baseline: fixed $W_{\text{known}}$ plus one free non-negative
       column $w_{\text{unk}}$ shared across bulk samples, scaled to the median $L_1$ norm of $W_{\text{known}}$). Do
       not use fully unsupervised NMF as a baseline because it is ill-posed and lacks direct correspondence to
       reference labels.
  * *Why:* comparing open-simplex methods with different unknown models, one closed-simplex contrast, and minimal linear
    baselines reveals whether estimates depend on the simplex assumption or model complexity. If an open-simplex method
    does not beat the 1-component semi-supervised NMF baseline on LOCTO validation (`DECON-VAL-001`), or a closed-simplex
    method does not beat NNLS [Sang-aram 2024], keep it only for what else it provides (uncertainty, cell-type
    expression, residual attribution).
* `DECON-METH-003` **Use other methods when a benchmark on comparable data supports them.** Other methods: CIBERSORTx
  [Newman 2019] (successor of CIBERSORT [Newman 2015]), DWLS [Tsoucas 2019], SCDC [Dong 2020], SQUID [Avila Cobos 2023],
  BayesPrism [Chu 2022], deep learning (Scaden, TAPE) [Menden 2020; Chen 2022], or unified benchmarking via `omnideconv`
  [Dietrich 2026].
* `DECON-METH-005` **Justify the method choice by benchmarks on similar tissue or by local validation.** There is no
  single best method across tissues and conditions [Jin 2021; Sturm 2019; Dietrich 2026]; the choice is justified by
  benchmarks on similar tissue or by local validation.
  * *Note:* Cross-platform settings (reference and bulk from different technologies) change rankings: SpatialDecon and
    cell2location were the most consistent across platforms in one benchmark [Singh 2026].

## 5. Validation, stability and identifiability

*Read when:* you validate deconvolution estimates, calibrate the `Unknown` fraction, test sensitivity to reference
donors, random seeds and bulk noise, compare with histology/immunostaining, or judge whether an estimate is
identifiable and reportable.

* `DECON-VAL-001` **Pseudobulk validation (complete reference and LOCTO)**: build pseudobulk samples from reference
  donors **not used** to build the signature, with known composition, and compare estimates with the truth
  (correlation, absolute error and mean signed bias per cell type over the expected abundance range, including rare
  types) in two explicit regimes:
  1. **Complete reference (negative control for `Unknown`):** measure the baseline `Unknown` floor (median and IQR). In
     matched-modality pseudobulk it SHOULD be near zero; where paired snRNA-seq and bulk exist, measure the real
     cross-modality baseline `Unknown` floor caused by `DECON-REFR-005`.
  2. **Leave-one-cell-type-out (LOCTO; positive control for `Unknown`):** remove one cell type at a time from the
     reference and quantify (a) correlation, MAE and bias between estimated `Unknown` (or discovered missing fraction)
     and the true omitted fraction, and (b) spillover error induced in the remaining known cell types.
  * *Why:* using the same cells for signature and test overestimates accuracy (circularity,
    `STATISTICS_GUIDELINES.md` §6), and LOCTO directly tests whether an open-simplex method captures missing types
    better than the 1-component semi-supervised NMF baseline.
* `DECON-VAL-002` **Orthogonal measurements** where available: histology, immunostaining, RNAScope, flow cytometry, or
  snRNA-seq proportions of the same samples.
* `DECON-VAL-003` **Sanity checks and residual diagnostics**:
  * Proportions are non-negative and satisfy $\sum \text{known} + \text{Unknown} = 1$ (open simplex) or
    $\sum \text{known} = 1$ (closed simplex).
  * Known biology is recovered (e.g. higher oligodendrocyte fraction in white-matter-rich samples; neuronal loss in
    neurodegeneration where expected).
  * **Check `Unknown` against technical QC and inspect residual genes**: test whether `Unknown` correlates with RIN,
    PMI, library size, mitochondrial percentage, or intronic/exonic ratio, and inspect top genes correlated with
    `Unknown` / positive residuals (e.g. Rectangle's `unkn_gene_corr` or residual NMF [Ivich 2025; Fan 2026]). Enrichment
    for mitochondrial, ribosomal, or cytoplasmic transcripts indicates a `DECON-REFR-005` artifact; enrichment for
    specific lineage markers (e.g. vascular, mural, infiltrating immune) indicates a genuinely missing cell type.
* `DECON-VAL-004` **Report uncertainty, QC-flag anomalous `Unknown`, and exclude failed types**: report method agreement,
  validation error per cell type, stability intervals (`DECON-VAL-005`), and any samples whose `Unknown` exceeds the
  calibrated baseline floor by a pre-specified QC threshold (`STATISTICS_GUIDELINES.md` §1). Cell types that fail
  validation—or whose perturbation interval spans a large share of their biological range across samples—**MUST NOT** be
  interpreted.
* `DECON-VAL-005` **Stability and perturbation analysis (LODO × bulk-noise / seeds)** (Recipe:
  `recipes/deconvolution/stability.py`): separate three sources of estimator variability—do **not** conflate donor
  resampling (LODO) with cell-type omission (LOCTO, `DECON-VAL-001`):
  1. **Reference donor stability (LODO):** rebuild the signature leaving out each reference donor in turn (when
     $D \ge 5$ donors; when fewer donors exist, supplement with two-stage donor-then-cell bootstrap per
     `STATISTICS_GUIDELINES.md` `STAT-RES-005`).
  2. **Algorithmic stochasticity (seeds):** for non-deterministic methods (`DICEPro`, `DeconX`, `CIBERSORTx`,
     `BayesPrism`, `BLEND-GIBBS`, `Scaden`, `semi-NMF`), run $S \ge 10$ independent seeds (`STAT-RES-007`) on the
     **unperturbed** bulk and full reference, and report seed SD and empirical 95% range.
  3. **Bulk-expression perturbation (library-size-preserving noise):** perturb raw bulk counts while holding total
     library size $N = \sum_g y_g$ **identically constant** across replicates via **Gamma–Multinomial resampling**
     (negative-binomial-like overdispersion at fixed $N$):
     * For each expressed gene ($y_g > 0$), draw $u_g \sim \text{Gamma}(\text{shape} = 1/\tau^2,\, \text{scale} = \tau^2)$
       (mean 1, $\text{CV} = \tau$); keep $y_g = 0$ at 0.
     * Set $\tilde{\pi}_g = y_g u_g / \sum_h y_h u_h$ and draw integer counts $y' \sim \text{Multinomial}(N,\, \tilde{\pi})$,
       then apply the method's documented normalization (TPM/CPM) to each perturbed count matrix.
     * Default overdispersion $\tau = 0.10$ ($\approx 10\%$ per-gene CV, reassigning $\approx 4\%$ of total read mass
       with $\sum_g y'_g = N$ exact); **MAY** add a stronger stress test at $\tau = 0.25$ ($\approx 10\%$ of total read
       mass reassigned). When only normalized TPM/CPM is available, set $y'_g = 10^6\,\tilde{\pi}_g$.
     * *Why not naive 10% proportional retain-and-reassign or uniform reassignment?* Proportional retain-and-reassign
       gives sub-Poisson variance ($\text{Var}(y'_g) \approx 0.19\,y_g$, $< 1\%$ CV on abundant markers), creating false
       reassurance; uniform reassignment injects artificial ambient-RNA bias into unexpressed markers.
  4. **Factorial grid and dual-interval visualization:** evaluate the factorial grid
     $\text{LODO} \times (\text{bulk-noise / seeds})$ (for computationally heavy methods, **MAY** use a cross design:
     all LODO runs on original bulk + $B \ge 20$ bulk-noise/seed runs on the full reference + a factorial check on a
     subset). Plot **dual 95% empirical perturbation-interval scatter plots** (2.5th–97.5th percentiles—label them
     *95% perturbation intervals*, not frequentist CIs, because width depends on $\tau$):
     * *Intra-method:* LODO mean (horizontal 95% LODO bar) versus bulk-noise/seed mean (vertical 95% noise/seed bar) to
       decompose whether instability comes from reference donors or bulk/solver sensitivity.
     * *Inter-method:* primary method versus contrast method with each method's total 95% perturbation bar on its axis.
  5. **Rule for final point predictions:**
     * **Noise-perturbed bulk replicates MUST NOT be averaged to produce final point estimates** (neither for
       deterministic nor for non-deterministic methods). Under non-negativity ($p_k \ge 0$) and simplex constraints,
       averaging noise-injected runs introduces upward boundary bias (Jensen's inequality) for rare/near-zero cell types
       and attenuates group differences. Bulk-noise replicates are strictly diagnostic.
     * **Deterministic methods:** the final prediction **MUST** be the estimate on the **unperturbed original bulk with
       the full reference**.
     * **Non-deterministic methods:** the final prediction **SHOULD** be the mean (or simplex-renormalized median) across
       $S \ge 10$ independent seeds on the **unperturbed original bulk with the full reference**, reported together with
       the across-seed SD.
* `DECON-VAL-006` **Distinguish estimator stability from target identifiability under incomplete references.** Narrow
  LODO, seed, or bulk-noise perturbation intervals measure *precision* of a fixed estimator, not *identifiability* of
  the biological estimand: under an incomplete reference, observationally equivalent completions can still produce
  opposite-sign group associations ("false certainty") [Jiang 2026]. When a key biological conclusion depends on
  assumptions about omitted cell types, analysts **MAY** use `fitdrop` [Jiang 2026] to compute equivalence bounds and
  precision frontiers and to plan decisive orthogonal validation (`DECON-VAL-002`).

## 6. Using the estimates downstream

*Read when:* you use estimated proportions downstream: as covariates in differential expression, in comparisons of
composition between groups, or when you interpret cell-type-specific expression inferred from bulk.

* `DECON-DOWN-001` **As covariates in DE (differential expression)**, estimated proportions reduce false associations caused by
  composition differences [Patrick 2020].
  * *Trade-off:* when composition change is the disease effect (e.g. neuronal loss in ALS), adjusting for it changes
    the question from "what differs in the tissue" to "what differs given the composition". Report both analyses and
    state which question each answers.
  * *Collinearity and `Unknown`:* proportions sum to 1 (including `Unknown` in open-simplex models); include all but one
    component, or transform (e.g. isometric log-ratio, ILR) over the full simplex including `Unknown`, and avoid
    including many highly correlated types. First test whether `Unknown` differs between conditions: if `Unknown` shifts
    with disease, **MUST NOT** silently re-normalize known proportions to sum to 1 before downstream modelling, as this
    hides the unattributed shift and induces compositional bias; instead model the full simplex (with `Unknown`) and
    investigate what drives `Unknown` (`DECON-VAL-003`).
  * *Note:* estimated proportions carry estimation error (§5) that is not propagated when they enter a model as fixed
    covariates.
* `DECON-DOWN-002` **Comparing proportions between groups**: treat them as compositional data (an increase in one type lowers the
  others, including `Unknown` in open-simplex models) and use the donor as the unit (`STATISTICS_GUIDELINES.md` §3.2,
  data type to model). Report group differences in `Unknown` alongside known cell types.
* `DECON-DOWN-003` **Cell-type-specific expression** inferred from bulk (BayesPrism, Deconomix, CIBERSORTx) is a model
  estimate with large uncertainty for minor cell types; validate with single-cell data before interpreting.

## 7. What to report

*Read when:* you write the methods, results or report of a deconvolution analysis, or review one for completeness.

1. `DECON-REP-001` **Reference:** source, tissue and region, number of donors and cells, cell-type annotation and
   granularity, processing.
2. `DECON-REP-002` **Marker selection method and number of genes per cell type** (plus total reconstruction gene set for
   residual-based `Unknown` estimation).
3. `DECON-REP-003` **Bulk input scale and normalization** (and whether raw counts were retained for `DECON-VAL-005`).
4. `DECON-REP-004` **Methods, versions, contract table (`DECON-EST-002`) and parameters; open-simplex, closed-simplex
   contrast, and baseline results (`NNLS` and `semi-NMF`).**
5. `DECON-REP-005` **Validation design and error per cell type**: complete-reference baseline `Unknown` floor, LOCTO
   recovery of `Unknown` and spillover error, orthogonal validation if available, and cell types or samples excluded
   from interpretation.
6. `DECON-REP-006` **Downstream use:** whether DE was run with and without proportions, how `Unknown` was handled (and
   whether it differed between groups), and the compositional transformation used.
7. `DECON-REP-007` **Stability, residuals and identifiability:** perturbation model parameters ($\tau$, $B$, $S$,
   deterministic vs. multi-seed aggregation rule), LODO and bulk-noise/seed 95% empirical perturbation intervals
   (dual-interval scatter plots), top genes correlated with `Unknown` / positive residuals, and any identifiability bounds
   (`fitdrop`, if run).

## 8. Relation to spatial spot deconvolution

*Read when:* you deconvolve spatial spots, or carry rules of this guide over to spatial data or spatial methods
(cell2location, RCTD).

* `DECON-SPAT-001` **Carry these rules over to spatial spot deconvolution.** Transfers directly: complete, matched
  reference (or explicit residual/unattributed modeling); documented input scale; validation with held-out data; the
  estimand depends on the method (§1); stability checks (`DECON-VAL-005`).
* `DECON-SPAT-002` **For what differs in spots, follow `SPATIAL_GUIDELINES.md` §7.** Differs: spots contain few cells,
  so sparsity and spatial smoothing matter; spatial methods (cell2location, RCTD) model platform effects and per-spot
  detection [Kleshchevnikov 2022; Cable 2021]; see `SPATIAL_GUIDELINES.md` §7.

## 9. Implementation

*Read when:* you choose the package or language for a deconvolution method, or implement baselines, perturbation grids
or marker selection in code.

| Method / component | Language / package | Simplex | Notes |
|---|---|---|---|
| Rectangle | Python (`rectanglepy`, `scverse`) | Open (`Unknown`) | Default primary; multiscale, mRNA-bias corrected, per-gene residuals [Eder 2026] |
| Deconomix | Python (`deconomix`) | Open (hidden bg) | ADTD gene weighting, hidden background + cell-type expression [Mensching-Buhr 2026] |
| DICEPro | R (`dicepro`, CRAN / GitHub) | Open (NMF) | Semi-supervised backend + NMF with Pareto tuning [Ba 2026] |
| DeconX | Python (`torch`, `DeconX`) | Open ($r$ missing) | Iterative autoencoder residual distillation of missing types [Fan 2026] |
| Semi-supervised NMF baseline | Python (`recipes/deconvolution/stability.py`) | Open (1 free) | Fixed $W_{\text{known}}$ + 1 free $w_{\text{unk}}$ via alternating `nnls` |
| BLEND | R (`BLEND`, GitHub) | Closed | Multi-reference individualized deconvolution; cortex benchmarked [Huang 2025] |
| Bisque | R (`BisqueRNA`) | Closed | Closed-simplex contrast for single-reference brain snRNA-seq [Jew 2020] |
| hspe | R (`hspe`) | Closed | Top closed-simplex performer with Bisque in cortex [Huuki-Myers 2025] |
| MuSiC / MuSiC2 | R (`MuSiC`) | Closed | Multi-subject reference; MuSiC2 for mismatched conditions [Wang 2019; Fan 2022] |
| BayesPrism / InstaPrism | R (`BayesPrism`, `InstaPrism`) | Closed | Cell-type-specific expression; `pybayesprism` is early (0.1) [Chu 2022; Hu 2024] |
| NNLS baseline | Python (`recipes/deconvolution/stability.py`) | Closed | Linear scale on marker genes + relative residual norm |
| Stability grid & perturbation | Python (`recipes/deconvolution/stability.py`) | — | Gamma–Multinomial fixed-$N$ perturbation, LODO × noise/seed grid, dual-interval scatter |
| Identifiability audit (optional) | `fitdrop` | — | Equivalence bounds and `precision_frontier()` under incomplete references [Jiang 2026] |
| Multi-method benchmarking | R (`omnideconv`) | Mixed | Unified wrapper/benchmark ecosystem for second-generation tools [Dietrich 2026] |
| Marker selection (Mean Ratio) | R (`DeconvoBuddies`) | — | Or reimplement the ratio in Python with a test against the R output [Huuki-Myers 2025] |
