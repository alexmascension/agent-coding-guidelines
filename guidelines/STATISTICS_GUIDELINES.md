# Statistics guidelines

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 3.3.1 (2026-12-27)
>
> Key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT** and **MAY** follow RFC 2119, as in
> `CODING_GUIDELINES.md`. Bracketed keys such as `[Squair 2021]` point to entries in
> `STATISTICS_REFERENCES.md`.
> A rule without a key word is a default with the force of SHOULD. Rules carry stable identifiers (e.g.
> `STAT-DES-001`); overrides refer to them (`CODING_GUIDELINES.md` §0, rule identifiers).

## 0. How to use this document

*Read when:* you start a project that involves statistical analysis, copy the guidelines into it, decide whether a task
belongs to this guide or to an omics or figure guide, or resolve a conflict between rules.

* `STAT-USE-002` **When the project involves statistical analysis, copy this file and its reference files verbatim**
  where `CODING_GUIDELINES.md` `CODE-USE-001` puts them: this file into `guidelines/`, `STATISTICS_REFERENCES.md` and
  `STATISTICS_REFERENCES.bib` into `guidelines/references/`. Project-specific deviations go in the *Overrides* section
  of `PROJECT_CONTEXT.md`, as described in `CODING_GUIDELINES.md` §0 (how to use the guidelines).
  * *Note:* Audience: coding agents and people with introductory statistics (one or two university courses). Each rule
    is followed by its rationale so the reasoning can be checked, not only followed: *Why* (mechanism), *Trade-off*
    (cost) and *Deviate when* (situations the rule does not cover; after a MUST rule they are outside its scope, not
    exceptions to it).
* `STAT-USE-003` **Follow tool-specific guides for sequencing procedures and the figure guide for figure design.** This
  file covers principles that apply to any data type. Tool-specific procedures for sequencing data (normalization,
  differential expression (DE) packages, single-cell workflows) belong in `RNASEQ_BULK_GUIDELINES.md`,
  `SCRNASEQ_GUIDELINES.md` and `SPATIAL_GUIDELINES.md`; figure design belongs in `FIGURE_GUIDELINES.md` (planned; not
  yet available).
* `STAT-USE-004` **Priority when rules conflict: validity of the inference > transparency of what was done >
  statistical power > convenience**.

## 1. Design before analysis

*Read when:* you plan a study or experiment, state its question, count experimental units or replicates, justify a
sample size, plan controls or batches, write or depart from an analysis plan, use pilot data, choose analysis settings
after seeing outcomes, run an analysis under several alternative choices (multiverse, specification curve, many model
variants), or interpret significant results of small studies.

* `STAT-DES-001` **Write down the question as a comparison before touching the data**: what is compared with
  what, in which units, and which result would count as an effect. Record it in
  `PROJECT_SCOPE.md` or the decisions log.
  *Why:* an analysis chosen after seeing the data can always find something; this inflates
  false positives [Simmons 2011].
  * *Deviate when:* exploratory analyses are allowed, but are labelled as exploratory, and their findings are
    treated as hypotheses to confirm in independent data.
* `STAT-DES-002` **Identify the experimental unit**: the smallest entity that was independently assigned to a
  condition (a mouse, a patient, a culture flask). In observational studies, where no condition is assigned (donors
  with and without a disease), the unit is the unit of sampling and inference: the smallest entity sampled
  independently, e.g. a donor; repeated samples of one donor (tissues, time points, aliquots) are dependent and do
  not add units. The sample size $n$ is the number of experimental units, not the number of measurements
  [Lazic 2018].
  *Example:* 3 mice per group, 500 cells measured per mouse: $n = 3$ per group, not 1500.
  * *Trade-off:* the honest $n$ is often small, which lowers power; the remedy is more units, not counting
    measurements as units.
* `STAT-DES-003` **Distinguish biological from technical replicates.** Biological replicates (independent
  units) support conclusions about the population; technical replicates (repeated measurement of
  the same unit) only measure assay noise and are averaged or modelled, never counted as $n$
  [Blainey 2014].
* `STAT-DES-004` **Batch MUST NOT be confounded with the condition of interest.** Spread every condition across
  processing days, plates, lanes and operators, and record these variables in the sample
  metadata [Leek 2010].
  *Why:* if all controls were sequenced on Monday and all treated samples on Tuesday, the two
  effects cannot be separated by any statistical method.
  * *Trade-off:* balancing requires planning sample processing in advance. *Scope:* the rule applies where processing can be planned; when balancing is impossible
    (e.g. retrospective samples); then record the confounding and report it as a limitation, because no analysis
    can remove it.
* `STAT-DES-005` **Justify the sample size** and state how: available resources, an a-priori power
  calculation, a target precision for the estimate, or field conventions [Lakens 2022]. For bulk
  RNA-seq, fewer than 6 biological replicates per group leaves many true changes undetected
  [Schurch 2016].
  * *Why:* an unjustified sample size usually hides low power, and with low power the significant results that do
    appear overestimate the effect (last rule of this section).
* `STAT-DES-006` **MUST NOT report post-hoc ("observed") power.** It is a transformation of the p-value and adds
  no information [Hoenig 2001].
* `STAT-DES-007` **Plan positive and negative controls** (a gene or condition with a known effect, and one with
  none) to check that the pipeline detects what it should and nothing else.
* `STAT-DES-008` **Treat significant results of low-power studies as more likely false, with exaggerated or wrongly
  signed effects.** Low power has two consequences beyond missed effects: for a given significance level and proportion
  of true effects among the hypotheses tested, significant results are more likely to be false, and their effect sizes
  are exaggerated (type M error) or even have the wrong sign (type S error) [Button 2013; Gelman & Carlin 2014].
* `STAT-DES-009` **Fix the analysis plan before running the analyses that produce the outcome**, for every claim
  presented as confirmatory: the hypotheses with the predicted direction and rough size, the primary outcome, the
  model or test with its covariates, the inclusion, exclusion and QC rules, the multiple-testing family, and the
  decision rule (which result supports the hypothesis and which counts against it). Record the plan, dated, in
  `PROJECT_SCOPE.md` or the decisions log, and commit it before the analysis runs [Nosek 2018].
  * *Why:* hypotheses generated from the data and hypotheses tested on them look the same in a report, and
    hindsight makes it hard for the analyst to tell them apart afterwards; a dated plan is what separates a
    prediction from a postdiction [Nosek 2018].
  * *Trade-off:* writing the plan takes time and fixes choices that the data might have improved; improvements
    found later are kept, as departures (`STAT-DES-011`).
  * *Deviate when:* the analysis is exploratory; label it as such (`STAT-DES-001`). With existing or public data,
    common in omics, fix the plan before running the analyses that bear on the hypothesis, and state which parts of
    the data and which results had already been seen.
* `STAT-DES-010` **Audit the forking paths.** List the choices that could be tuned on the outcome (thresholds,
  filters, covariates, normalization, subsets of samples or cell types, clustering resolution, gene sets, the
  comparison reported) and, for each, whether it was fixed before the outcome was seen. A choice made afterwards is
  either justified independently of the outcome and reported as made afterwards, or analysed under each plausible
  alternative, with every result reported (`STAT-DES-013`).
  * *Why:* when the details of an analysis depend on the data, there are many potential comparisons even if only
    one test is run and no one searches through the data deliberately, and the reported p-values are invalid
    [Gelman & Loken 2014; Simmons 2011].
  * *Example:* the clustering resolution at which the condition separates best, or the fold-change cutoff that gives
    the cleanest enrichment, selected after seeing the result.
* `STAT-DES-013` **Across alternative specifications, include only those that validly estimate the same quantity, and
  read the spread of the estimates, not the share that is significant.**
  * Fix the set of alternatives with the plan (`STAT-DES-009`). An alternative that changes the estimand or is known
    to bias it is not an alternative: analyse it apart or drop it. Examples: a covariate affected by the condition, a
    collider, a filter that removes the effect [Del Giudice & Gangestad 2021].
  * Report every estimate with its interval against the smallest effect of interest. The claim rests on the analysis
    fixed as primary, or on a joint test over the whole set [Simonsohn 2020]. MUST NOT summarise the set as the
    proportion of significant specifications.
  * Agreement among specifications on the same data is not replication: they share the data and its biases.
    Independent support comes from other samples, cohorts or assays.
  * Record every variant run, including those run cheaply by an agent and not reported; each one is a forking path
    (`STAT-DES-010`).
  * *Why:* a set of specifications that mixes defensible alternatives with invalid ones or with other estimands can
    hide or fabricate an effect, and its spread then measures the mixture rather than the arbitrariness of the
    choices [Del Giudice & Gangestad 2021]. Running many variants does not repair a design, and the share of
    significant variants is not a test: the variants are correlated and their errors are not controlled as a family.
  * *Trade-off:* deciding which alternatives are equivalent takes judgement about the estimand and the causal
    structure, and that judgement is itself recorded before the outcome is seen.
  * *Deviate when:* the multiverse is a declared exploration of which choices matter [Steegen 2016]; report it whole,
    as exploratory, without a confirmatory claim.
  * *Examples:*
    * Correct (bulk RNA-seq). The plan fixes DESeq2 with `~ batch + condition` as primary, and a smallest effect of
      interest of |log2FC| = 0.5. It lists alternatives that estimate the same contrast: three low-count filters and
      two LFC shrinkage estimators. The report shows, for each candidate gene, the six estimates with their intervals
      against ±0.5, and the claim cites the primary result.
    * Correct (scRNA-seq, cell-type abundance). The set crosses the QC threshold (3 or 5 MADs) with the number of PCs
      ($p - 5$, $p$, $p + 5$) used before annotation. The proportion difference between conditions is reported for all
      six specifications. A joint test permutes condition labels among donors, never among cells, and recomputes the
      whole curve each time.
    * Incorrect. Estimates with and without adjusting for the cell-type composition deconvolved from bulk are put in
      one curve, although the condition changes that composition. The two estimates answer different questions: the
      total effect, and the effect within cell types. Report them apart; the adjusted one is not a robustness check
      of the other.
    * Incorrect. An agent runs 48 combinations of normalization, filter and DE tool (one of them a t-test on log
      counts) and reports gene X as "significant in 83% of specifications". The variants share the data, so their
      agreement is not a test. The t-test is not a valid alternative. The 30 runs the agent discarded are not in the
      log.
* `STAT-DES-011` **Departures from the plan are appended, never edited in.** Record each one, dated: what changed,
  why, and whether it was decided before or after the relevant results were seen; the original plan stays as
  written. Report the planned analysis next to the changed one when both can be run, and treat the results of a
  change decided after seeing results as exploratory. MUST NOT present a hypothesis formed after seeing the results
  as if it had been stated in advance [Kerr 1998].
  * *Why:* a plan edited to match what was done looks like a confirmatory test; the appended record is the only
    evidence of which analyses were predictions.
* `STAT-DES-012` **Pilot data decide feasibility, not the effect size of the power calculation.** Use a pilot to
  check that the procedure works, that measurements fall in the expected range and that the decisive experiment is
  affordable, with a rule for continuing or stopping written before the pilot runs. Base the sample size on the
  smallest effect of interest or on external estimates (`STAT-DES-005`, sample size), not on the pilot's estimate.
  * *Why:* effect sizes from small pilots are imprecise, and following up only the pilots whose estimate makes the
    main study look feasible selects overestimates, so main studies planned from pilot effect sizes are
    underpowered [Albers 2018].

## 2. Exploration and quality control

*Read when:* you first look at a dataset, plot distributions or a sample PCA, encode missing values or absent counts,
decide whether to remove outliers or samples, choose a data transformation, or check what a package function actually
computes.

* `STAT-EXPL-001` **Plot the raw data before modelling**: distributions per sample, scatter plots of key
  variables, PCA (principal component analysis) of samples coloured by condition and by every batch variable.
  *Why:* outlier samples, label swaps and batch structure are usually visible before any test.
* `STAT-EXPL-002` **Missing is not zero.** Decide for every variable what a missing value means (not measured,
  below detection, not applicable) and encode it as null, never silently as 0.
  * *Why:* when values are missing more often in one group (e.g. below detection in diseased samples), encoding
    them as 0 creates a difference that reflects missingness, not biology.
* `STAT-EXPL-003` **Zeros must be explicit.** When counting events per group (e.g. cells of a type per sample),
  combinations with no events MUST appear as rows with count 0; otherwise means and tests are
  computed on the wrong denominator.
* `STAT-EXPL-004` **Outliers are removed only by a rule fixed before looking at the results** (e.g. a quality control (QC) metric
  threshold), applied blindly to all groups, and reported with the number of units removed.
  MUST NOT remove points because they weaken an effect.
  * *Trade-off:* a fixed rule may keep a few bad points or remove a few good ones; that is preferable to a decision
    that depends on the result.
  * *Deviate when:* a measurement is demonstrably erroneous (documented technical failure); remove it and record the
    reason.
* `STAT-EXPL-005` **MUST NOT choose a transformation or delete data after looking at the results, to pass a
  normality test or to reach significance.** Choose a model that fits the data type instead (§3, model choice). A
  transformation chosen in advance for the estimand and the data type (e.g. log for multiplicative effects, as in the
  table of §3.2) is part of the model and is reported with it; data are removed only as `STAT-EXPL-004` allows.
  * *Why:* a transformation or an exclusion picked from the results is one more forking path (`STAT-DES-010`).
* `STAT-EXPL-006` **Check implementation details on a few cases by hand** (log fold change with its pseudocount,
  normalization direction, default filters). Package documentation and behaviour sometimes
  differ.

## 3. Choosing the model

*Read when:* you choose a test or model for a response (continuous, counts, binary, proportions, ordinal, survival,
compositions), check assumptions, residuals or Q–Q plots, compare groups with t-tests, rank tests or full-distribution
CDF tests (Anderson–Darling, Cramér–von Mises, Kolmogorov–Smirnov), split a continuous variable, add baseline,
interaction or categorical terms, or see Wald, likelihood-ratio and score tests differ.

### 3.1 Principle: tests are models

* `STAT-MOD-001` **Prefer fitting a model and testing on it over standalone tests.** Most classical tests are
  special cases of linear or generalized linear models: the Student (equal-variance) two-sample t-test is an
  ordinary least-squares regression on a binary group variable, while the Welch t-test corresponds to a model with a
  separate variance per group; one-way ANOVA (analysis of variance) is a regression on a categorical variable; the
  Mann-Whitney test is the score test of a proportional-odds model with one binary predictor (the test coincides; the
  estimands and default reports of the two are not interchangeable).
  *Why:* a model can include covariates (age, sex, batch), interactions and arbitrary contrasts,
  and makes the assumptions explicit (Practitioner sources, Olszewski).
  * *Trade-off:* models must be specified correctly and can fail to converge; check convergence and residuals.
    *Deviate when:* a simple two-group comparison without covariates; the Welch t-test is already the right model.
* `STAT-MOD-002` **The assumptions concern the residuals, not the raw data.** For a linear model: residuals
  independent, with roughly constant variance, and (for small $n$) roughly normal. Check them with
  residual plots (e.g. residual-vs-fitted and Q–Q plots; when adding confidence bands to a normal Q–Q plot, prefer
  tail-sensitive simultaneous bands [Aldor-Noiman 2013] over Kolmogorov–Smirnov bands, which are too wide in the
  tails), not with a normality test of the raw values.
* `STAT-MOD-003` **When an assumption fails, change the model, not the test family.** See the table in §3.2
  (data type to model).

### 3.2 Data type to model

| Response | Default model | Notes |
|---|---|---|
| Continuous, roughly symmetric | Linear model (OLS, ordinary least squares); Welch t-test for two groups | Use heteroscedasticity-robust errors (`HC3`) if variances differ. |
| Continuous, positive and right-skewed | Gamma GLM (generalized linear model; log link) or linear model on log scale | State which; they estimate different quantities (mean vs geometric mean). |
| Counts | Negative binomial GLM; Poisson only if no overdispersion | Sequencing counts: use dedicated tools (`RNASEQ_BULK_GUIDELINES.md`). |
| Binary (yes/no) | Logistic regression | Reports odds ratios; a classifier is a separate thresholding step. |
| Proportion out of $k$ trials | Binomial GLM with $k$ as trials | Do not analyse percentages as continuous values when $k$ is known. |
| Proportion without known $k$, strictly between 0 and 1 | Beta regression | Its support is (0, 1): exact 0s or 1s need a zero/one-inflated beta model or a documented transformation. With known $k$ and extra variation, use a beta-binomial or quasi-binomial model. |
| Ordered categories (scores, grades) | Proportional-odds (ordinal logistic) model | |
| Time to event | Cox proportional hazards or parametric survival model | Censored observations MUST NOT be dropped. |
| Compositions (relative abundances summing to 1) | Log-ratio methods (CLR: centred log-ratio, ALR: additive log-ratio) | Correlations between raw proportions are spurious [Gloor 2017]. Microbial counts from host sequencing: `MICROBIAL_PROFILING_GUIDELINES.md` §12. |
| Repeated or nested measurements | Mixed model, GEE: generalized estimating equations, or aggregation to the experimental unit | §4 (hierarchical data). |

### 3.3 Specific rules

* `STAT-MOD-004` **Two-group comparison of means: Welch's t-test by default**, not Student's.
  *Why:* Welch does not assume equal variances and loses almost nothing when they are equal
  [Delacre 2017].
  * *Trade-off:* a negligible loss of power when variances are truly equal. *Deviate when:* the data are paired
    (use a paired test or a model with a pairing term).
* `STAT-MOD-005` **MUST NOT choose the test by first testing normality** (e.g. Shapiro-Wilk, then t-test or
  Mann-Whitney depending on the result). Choose the method a priori from the data type and the
  question.
  *Why:* the two-step procedure distorts the error rates of the final test [Rochon 2012]; with
  large samples the t-test is valid for non-normal data anyway [Fagerland 2012; Lumley 2002].
* `STAT-MOD-006` **Rank tests answer a different question; keep the statistic, the hypothesis and the assumptions
  apart.** The Mann-Whitney $U$ estimates $\theta = P(X > Y) + \tfrac{1}{2}P(X = Y)$, the probability that a value
  from one group exceeds a value from the other (ties counted half). Its standard null distribution assumes that the
  two groups have identical distributions, so it is a valid test of $\theta = 1/2$ only when the groups have the same
  distribution under the null (e.g. a shift model). When spread or shape may differ between the groups and the
  question is $\theta$, use the Brunner-Munzel test (`scipy.stats.brunnermunzel`) [Fay 2010; Brunner 2000].
  Kruskal-Wallis tests the null that several independent groups have identical distributions, and Friedman the same
  null within blocks (blocked or repeated-measures designs). State the hypothesis in those terms, with the dependence
  structure. They MUST NOT be reported as comparisons of medians unless the distributions differ only by a shift
  [Divine 2018].
  * *Why:* $\theta = 1/2$ does not imply identical distributions (two normal distributions with equal means and
    different variances have $\theta = 1/2$); under such a null the Mann-Whitney test is not valid, while the
    Brunner-Munzel test is asymptotically valid [Fay 2010].
  * *Note:* the Brunner-Munzel p-value is an approximation: its authors proposed it for groups of at least 10
    [Brunner 2000], and [Divine 2018] suggest that it works with at least 30 per group and a not too extreme
    difference in variances. Below about 10 per group, the SciPy documentation of `brunnermunzel` recommends the
    permuted Brunner-Munzel test: a permutation test of the Brunner-Munzel statistic (`scipy.stats.permutation_test`,
    `STAT-RES-003`).
  * *Deviate when:* the outcome is ordinal or has extreme outliers and the question is about which group tends to
    have larger values; report the result in those terms (and, under a shift model, a Hodges-Lehmann shift
    estimate).
* `STAT-MOD-007` **MUST NOT dichotomize continuous variables** (e.g. "high vs low expression" at the median)
  for testing. Model the variable as continuous, with splines if the relation is non-linear.
  *Why:* dichotomizing discards information, loses power and can create spurious effects
  [Altman 2006].
  * *Scope:* the rule does not cover questions where a clinically defined cut-off is itself the question (e.g. a diagnostic threshold); state the
    cut-off and its source.
* `STAT-MOD-008` **Randomized two-group before/after designs: adjust for the baseline (ANCOVA, analysis of covariance)**, i.e.
  model the follow-up value with the baseline as covariate, rather than analysing change scores or comparing
  within-group p-values [Vickers 2001].
  * *Scope:* the argument relies on randomization (groups equal at baseline in expectation). In non-randomized
    comparisons, single-group designs or repeated measures over time, the choice of model (mixed model, change
    scores, ANCOVA) depends on the estimand and on how groups were formed; state it.
* `STAT-MOD-009` **Test interactions directly.** "The effect is significant in males and not in females" is not
  evidence that the effect differs by sex; fit the interaction term `treatment:sex` and test it
  [Gelman & Stern 2006; Nieuwenhuis 2011].
  * *Trade-off:* interaction effects are estimated with less precision than main effects, so a study powered for
    main effects is often underpowered for interactions; report the interaction estimate and its interval, not only
    its p-value.
* `STAT-MOD-010` **Wald, likelihood-ratio (LRT) and score tests** usually agree. When they disagree markedly
  (small samples, estimates near a boundary, separation in logistic regression), the large-sample
  approximation is unreliable for all of them, the LRT included. Diagnose the cause and use a method designed for
  it: penalized likelihood (Firth) for separation, parametric bootstrap or boundary-corrected reference
  distributions for variance components, exact methods for small counts; report the disagreement.
* `STAT-MOD-011` **Encode categorical predictors explicitly** and state the reference level; coefficients are
  differences with respect to it.
  * *Why:* software picks the reference level alphabetically by default; a change in level names silently changes
    the meaning of every coefficient.
* `STAT-MOD-012` **Comparing full empirical distributions: prefer Anderson–Darling by default over Kolmogorov–Smirnov.** When the
  hypothesis is whether two or more independent samples share the same distribution—or whether one sample matches a
  reference distribution—rather than a location or stochastic-dominance question (`STAT-MOD-006`), use the
  Anderson–Darling test by default [Scholz 1987; Engmann 2011] (or Cramér–von Mises when tail weighting is not
  wanted) instead of Kolmogorov–Smirnov.
  * In Python (`scipy.stats.anderson_ksamp`), pass `method=scipy.stats.PermutationMethod(...)` (`STAT-RES-003`)
    because its asymptotic p-values are clipped to $[0.001, 0.25]$; when permutations are impractical,
    `scipy.stats.cramervonmises_2samp` computes unclipped p-values directly.
  * For one-sample goodness-of-fit where parameters are estimated from the data (composite null), MUST NOT use the
    standard Kolmogorov–Smirnov p-value: use Anderson–Darling with parameter-estimated critical values
    (`scipy.stats.anderson`), Lilliefors, or a parametric bootstrap.
  * MUST NOT use EDF/CDF tests as a preliminary normality test to choose a model (`STAT-MOD-005`) or on dependent
    observations pooled across experimental units (`STAT-HIER-001`; for single-cell distribution shape across donors,
    see `SCRNASEQ_GUIDELINES.md` §10, `SC-DE-013`).
  * *Why:* Kolmogorov–Smirnov checks only the single maximum vertical distance between CDFs and has low power in the
    tails; Cramér–von Mises integrates squared differences across the whole CDF, and Anderson–Darling weights the
    tails, yielding higher power across location, scale, shape and tail departures [Engmann 2011; Scholz 1987].
  * *Deviate when:* the hypothesis is specifically the maximum vertical CDF distance ($L_\infty$), or comparability
    with a prior benchmark requires Kolmogorov–Smirnov; state why.

## 4. Hierarchical data and pseudoreplication

*Read when:* your data have several measurements per experimental unit (cells per donor or mouse, repeated time points,
technical replicates), or you choose between aggregation, a mixed model and GEE, or set the random effects of a mixed
model.

* `STAT-HIER-001` **Pseudoreplication** is treating measurements that are not independent as if they were (cells
  from the same mouse, repeated time points of one patient, technical replicates). It MUST be
  avoided [Lazic 2010].
  *Why:* the test believes it has far more information than it has; standard errors shrink and
  false positives multiply. Single-cell DE methods that treat cells as replicates report hundreds
  of false DE genes [Squair 2021].
* `STAT-HIER-002` **Analyse measurements nested in units by aggregation, a mixed model or GEE.** Use one of three valid
  approaches, in order of simplicity:
  1. **Aggregate to the experimental unit** (mean per animal, pseudobulk counts per sample and
     cell type) and analyse the aggregates.
  2. **Mixed model** with a random effect for the unit (`(1 | mouse)`) [Aarts 2014; Zimmerman
     2021a].
  3. **GEE** with the unit as cluster, when population-averaged effects are the target.
* `STAT-HIER-003` **For confirmatory tests with mixed models, include the random effects implied by the design**
  (random slopes when the condition varies within units); too simple a structure inflates type I
  error [Barr 2013].

## 5. Batch effects and technical covariates

*Read when:* your samples were processed in batches (days, plates, lanes, runs, operators), you add batch to a model,
use or produce a batch-corrected matrix, or must decide from the metadata whether a variable is a batch.

* `STAT-BATCH-001` **Batch goes into the model as a covariate** (`~ batch + condition`), not into a pre-corrected
  data matrix that is then tested.
  *Why:* a pre-corrected matrix looks like it has more degrees of freedom than it has, and with
  unbalanced designs correction that "preserves group differences" exaggerates them
  [Nygaard 2015].
  * *Trade-off:* each batch level uses a degree of freedom, which matters with few samples per batch.
* `STAT-BATCH-002` **Batch-corrected matrices are for visualization** (PCA, heatmaps, clustering) or for methods
  that cannot model covariates; state this wherever they are used.
* `STAT-BATCH-003` **Verify from metadata what a "batch" is.** A replicate number is a batch only if it reflects a
  shared technical event (same day, plate, run) across conditions; independent biological
  replicates labelled 1, 2, 3 are not a batch (Practitioner sources, Tang).
* `STAT-BATCH-004` **If batch and condition are completely confounded (§1, design), no correction is possible:
  report it as a limitation instead of correcting.**

## 6. Circular analysis and data leakage

*Read when:* you test features that were selected, clustered or defined on the same data (e.g. cluster markers), train
or evaluate a machine-learning model with cross-validation or a test set, or read distances or cluster sizes from a
t-SNE or UMAP plot.

* `STAT-CIRC-001` **MUST NOT use the same data to select and to test** without a method that accounts for the
  selection [Kriegeskorte 2009]. Common forms:
  * Clustering cells and then testing for markers between those clusters: the p-values are too
    small because the clusters were built to differ [Gao 2022]. Treat them as ranking scores, or
    use count splitting [Neufeld 2022] or a synthetic null [Lee 2025].
  * Selecting the genes most correlated with an outcome and then reporting their correlation.
  * Defining a region of interest from the effect and then testing the effect inside it.
* `STAT-CIRC-002` **Machine learning: every data-dependent step goes inside the cross-validation loop**, fitted
  on training folds only: feature selection, scaling, imputation, batch correction, hyperparameter
  tuning (nested cross-validation) [Ambroise 2002; Varma 2006; Kapoor 2023].
  * *Trade-off:* nested cross-validation multiplies computation; it is the cost of an unbiased error estimate.
* `STAT-CIRC-003` **The test set is used once**, after all choices are fixed.
  * *Why:* every look at the test set followed by a change in the model is a fit to the test set, and the final
    error estimate becomes optimistic.
* `STAT-CIRC-004` **MUST NOT draw quantitative conclusions from 2-D embeddings** (t-SNE: t-distributed stochastic neighbour embedding, UMAP: uniform manifold approximation and projection): distances and
  cluster sizes in the plot are not interpretable [Chari 2023]. Use them for display only.

## 7. Multiple testing

*Read when:* you run more than one test (genes, contrasts, regions, gene sets), choose or name a p-value adjustment (BH,
BY, Holm, Bonferroni, Tukey, Dunnett, q-values), filter or weight hypotheses, combine FDR and fold-change cut-offs, or
inspect a p-value histogram.

* `STAT-MT-001` **Define the family of tests** before correcting: all genes in one contrast, all contrasts of
  one model, all regions… State the family size $m$ with the results.
* `STAT-MT-002` **Default: Benjamini-Hochberg (BH) adjusted p-values**, controlling the false discovery rate
  (FDR): among the results called significant, the expected fraction of false positives is at
  most the chosen level (e.g. 5%) [Benjamini 1995]. The FDR is an expectation over repetitions of the study; the
  fraction of false positives in one particular list can be higher.
  * *Trade-off:* FDR control accepts that some reported results are false (on average at most the chosen level,
    e.g. 5%; one list can contain more); it is suited to discovery lists, not to claims about single results.
* `STAT-MT-003` **Use family-wise control (Holm; Bonferroni) when any single false positive is costly** (few
  confirmatory hypotheses, a claim about one specific gene).
* `STAT-MT-004` **Use Benjamini-Yekutieli** when tests may be negatively or arbitrarily dependent
  [Benjamini 2001].
* `STAT-MT-005` **Independent filtering and weighting MUST use a covariate that is independent of
  the p-value under the null** (e.g. mean expression across all samples, not the fold change)
  [Ignatiadis 2016; Korthauer 2019].
* `STAT-MT-006` **Inspect the histogram of raw p-values** for every family. Expected shape: flat (true nulls) plus a
  peak near 0 (true effects). A hump in the middle or a U shape suggests a violated assumption or a wrong model. A
  peak near 1 also arises from valid but conservative tests: discrete tests, genes with very low counts, small
  samples. Before concluding that the model is miscalibrated, stratify the histogram by abundance (or another
  covariate) and, if needed, simulate under the fitted null model.
  * *Why:* when the model is correct and the test continuous, p-values of true nulls are uniform; deviations point
    to problems before any threshold is applied.
* `STAT-MT-007` **MUST NOT combine an FDR cut-off with an effect-size cut-off** (the "volcano plot" selection:
  adjusted $p < 0.05$ and $|\log_2 FC| > 1$) and claim FDR control for the result; the double
  filter inflates the FDR of the selected set [Ebrahimpoor 2021]. To require a minimum effect,
  test against the threshold (e.g. TREAT, $H_0: |\log_2 FC| \le \tau$) [McCarthy 2009].
* `STAT-MT-008` **Contrasts within one model** (pairwise comparisons, comparisons with a control) use
  procedures designed for them: Tukey for all pairwise, Dunnett for comparisons with a control,
  or a multivariate-t adjustment for arbitrary contrasts. These are less conservative than
  Bonferroni because they use the correlation between contrasts.
  * *Why:* Bonferroni is valid under any dependence (it uses the union bound) but does not exploit the known
    correlation between contrasts, so it is more conservative than necessary.
* `STAT-MT-009` **Name the column of adjusted values after the procedure that produced it** ("BH-adjusted p",
  "BY-adjusted p", "Storey q-value") and state the method. A Storey q-value uses an estimate of the proportion of
  true nulls ($\pi_0$) and in general differs from the BH-adjusted p of the same p-values [Storey 2003]; they are
  different numbers, not two names for one.
  * *Deviate when:* a machine-readable recipe schema defines a fixed column name such as `p_adjusted`
    (`RNASEQ_BULK_GUIDELINES.md`, `BULK-DE-006`); record the procedure in the table metadata and label the column by
    procedure in reports or whenever a table holds more than one adjustment method.
* `STAT-MT-010` **Genomic inflation λ MAY be reported as a descriptive diagnostic; it MUST NOT rescale the statistics
  by default.** Report it next to the p-value histogram of the family (`STAT-MT-006`). For tests with one degree of
  freedom, $\lambda = \operatorname{median}(z^2) / 0.4549$, where 0.4549 is the median of a $\chi^2_1$
  distribution (not its mean, 1) [Devlin 1999]. Report λ with the share of tests without effect that the analysis
  implies (for example $\pi_0$) and, when the design allows, the global null with permuted condition labels.
  * *Why:* the median of $z^2$ is robust to a minority of true effects, so λ ≈ 1 means that the typical test behaves
    as under the null. λ > 1 has several causes that λ cannot separate: many true effects (broad biology, polygenic
    signal), confounding by an unmodelled variable associated with the condition, or miscalibrated standard errors
    [Yang 2011; van Iterson 2017]. A permutation of the condition labels separates miscalibration (discoveries with
    permuted labels) from the other two; it does not separate broad biology from confounding, because permuting the
    labels also breaks their association with the confounder.
  * *Misreadings to avoid:* dividing by 1 instead of 0.4549; reading λ = 1.2 as "every statistic is 20 % too large"
    (λ compares one median with the null median; the scale of $z$ is about $\sqrt{\lambda}$, and single statistics
    vary around it); dividing every $z^2$ by λ ("genomic control") because λ was computed. Rescaling changes every
    p-value and needs a stated reason; when it is wanted, estimate the empirical null (for example with `bacon`
    [van Iterson 2017]) and report both results.
  * *Deviate when:* the tests do not have one degree of freedom (use the median of the matching $\chi^2$
    distribution), or most tests are expected to carry a true effect (λ then says little about calibration).

## 8. Effect sizes and uncertainty

*Read when:* you report or interpret an estimate, confidence interval or p-value, conclude that there is or is not an
effect, analyse very large samples, shrink noisy estimates such as log fold changes, or draw error bars.

* `STAT-EFF-001` **Every result reports an estimate with its uncertainty**: the effect size (difference in
  means, log fold change, odds ratio, correlation) and a confidence interval, plus the exact
  p-value when a test was done [Nakagawa 2007; Ho 2019].
  * *Why:* a p-value mixes the size of the effect with the sample size; the same p-value can correspond to a large
    effect in a small study or a trivial effect in a large one.
* `STAT-EFF-002` **p-values are graded evidence, not a verdict.** A p-value measures how incompatible the data
  are with the null model; it is not the probability that the null is true, and it does not
  measure the size or importance of an effect [Wasserstein 2016; Greenland 2016]. Thresholds
  (e.g. FDR < 0.05 to build a gene list) MAY be used when a decision is needed, but the
  underlying estimates are reported too.
* `STAT-EFF-003` **MUST NOT conclude "no effect" from $p > 0.05$.** Report the confidence interval; if it
  includes effects that would matter, the result is inconclusive. To claim the absence of a
  relevant effect, use an equivalence test against a pre-specified margin [Altman 1995;
  Lakens 2017].
* `STAT-EFF-004` **With large $n$, tiny p-values are expected for trivial effects** (thousands of cells, large
  cohorts). Judge results by effect size and its relevance, not by the p-value
  (Practitioner sources, Tang).
* `STAT-EFF-005` **Interpret the whole interval.** Values near its ends are less compatible with the data than
  values near the point estimate, which need not be the midpoint (intervals can be asymmetric, e.g. after
  back-transformation from the log scale), but all are reasonably compatible [Amrhein 2019; Rafi 2020].
* `STAT-EFF-006` **Shrink noisy effect estimates for ranking and display** (e.g. log fold changes of low-count
  genes) with an established method, and say so [Zhu 2018; Stephens 2016].
  * *Trade-off:* shrunken estimates are biased towards zero; they are for ranking and display, while tests use the
    model's own estimates and standard errors.
* `STAT-EFF-007` **State which error bar is shown**: SD (standard deviation) describes the spread of the data; SEM (standard error of the mean) and confidence
  intervals describe the precision of the mean. Always give $n$ next to it [Cumming 2007].
  * *Why:* the SEM shrinks with $n$ while the SD does not, so the same data look more or less variable depending on
    the bar; an unlabelled bar cannot be interpreted.

## 9. Gene-set and functional enrichment

*Read when:* you run or report a gene-set, pathway or GO enrichment (over-representation or competitive and
self-contained tests), choose its background universe, correct across gene sets, or take an enrichment result as support
for a gene list.

* `STAT-ENR-001` **The background (universe) MUST be the set of features that could have been selected**
  (e.g. genes expressed and tested in the experiment), not the whole genome [Wijesooriya 2022].
  *Why:* genes never measured can never be "significant"; including them makes any measured set
  look enriched.
* `STAT-ENR-002` **Correct for multiple testing across gene sets** (§7, multiple testing) and report the number
  of sets tested.
* `STAT-ENR-003` **Be aware of detection biases**: long or highly expressed genes are more often detected as
  DE; methods that correct for them exist and SHOULD be used when the bias is plausible
  [Timmons 2015].
* `STAT-ENR-004` **State the null hypothesis of the test** [Goeman 2007]:
  * *Competitive*: the genes in the set are more associated with the condition than other genes.
  * *Self-contained*: at least one gene in the set is associated with the condition.
* `STAT-ENR-005` **Report the tool, its version, the gene-set database and its release, and the background list.**
* `STAT-ENR-006` **A coherent enrichment result does not validate the gene list it was computed from.** In comparisons
  without any biological difference, DE lists from methods that ignored variation between replicates were enriched
  for hundreds of GO terms [Squair 2021]. Establish the validity of the list first (§4, hierarchical data; global-null
  diagnostic, `RNASEQ_BULK_GUIDELINES.md` `BULK-DE-005`).

## 10. Resampling and simulation

*Read when:* you write or run a permutation test, bootstrap, simulation study, or subsampling-based power or replication
estimate, compute a permutation p-value or choose the number of permutations, or set random seeds.

* `STAT-RES-001` **Permutation tests MUST permute what is exchangeable under the null**: the condition labels
  of experimental units, within strata (batch, pair) when the design has them. Permuting cells
  instead of samples reproduces pseudoreplication (§4, hierarchical data).
  * *Why:* permuting units that are not exchangeable under the null destroys structure that the null still
    contains, producing a null distribution that is too narrow and p-values that are too small.
* `STAT-RES-002` **Exchangeability is a property of the design, not of the procedure.** Permuting within strata keeps the strata;
  it does not keep the association of the labels with other covariates (age, sex, RNA quality). When such
  covariates are associated with the labels, adding them to the model does not make plain label permutation valid;
  use restricted permutations (e.g. within matched sets), a method designed for nuisance covariates in that model
  class, or simulation from the fitted null model, and state the null that was constructed.
* `STAT-RES-003` **Permutation p-values from $m$ random permutations are $p = (b + 1)/(m + 1)$**, where $b$ is the
  number of random permutations with a statistic at least as extreme as the observed one; they are never 0
  [Phipson 2010]. With complete enumeration of all $M$ distinct arrangements, the exact p-value is $b/M$, with the
  observed arrangement counted among the $M$ (and therefore in $b$). "As extreme" needs a definition for two-sided
  tests. Both usual conventions, twice the smaller one-sided p-value (capped at 1) and comparing $|T|$, give valid
  tests under exchangeability; comparing $|T|$ defines "extreme" as distance from 0, which matches a two-sided
  alternative only when the null distribution of $T$ is centred at 0 and roughly symmetric, so the recipe doubles the
  smaller one-sided p-value, as `scipy.stats.permutation_test` does. State the convention used.
  * Recipe: `recipes/stats/permutation.py` (permutation within strata and this p-value).
* `STAT-RES-004` **The number of permutations limits the smallest attainable p-value**: $1/(m+1)$ one-sided and
  $2/(m+1)$ for the doubled two-sided p-value with $m$ random permutations ($1/M$ and $2/M$ with complete
  enumeration). Choose $m$ so that this minimum is well below the threshold after multiple-testing correction. When
  the permutation result is a frequency (e.g. how often a pipeline makes any discovery), report its Monte Carlo
  uncertainty: with 0 events in 20 permutations the one-sided 95% upper bound is about 14%.
* `STAT-RES-005` **Bootstrap MUST resample experimental units.** A two-stage bootstrap MAY additionally resample
  measurements within each resampled unit; resampling only the measurements, with the units held fixed, is what is
  prohibited. Prefer BCa (bias-corrected and accelerated) or percentile intervals from an established implementation.
  * *Why:* resampling only the measurements within units ignores the variation between units, so the intervals are
    too narrow.
  * *Trade-off:* the variation between unit means already contains the variation within units, so resampling
    measurements again within each resampled unit adds it a second time: a two-stage bootstrap with replacement at both
    levels tends to give wider, conservative intervals. Resampling units alone is the default.
* `STAT-RES-006` **Simulation studies state their data-generating model** and include the null scenario, to
  check that false-positive rates match the nominal level.
  * *Why:* a method that reports effects where none exist is invalid whatever its power; the null scenario is the
    first check.
* `STAT-RES-008` **Empirical power or replication estimated by subsampling a large dataset MUST define the reference
  result on units disjoint from those subsampled**, with the split stratified by the variable of interest and repeated
  over several random splits. Report the split ratio, the number of repetitions, and that recall and precision
  against the held-out reference measure agreement with an imperfect reference, not true power or precision: recall
  tends to be optimistic (the reference is enriched for large, well-detected effects) and precision pessimistic (true
  changes missing from the reference count as false), but neither is a guaranteed bound.
  * *Why:* subsampling the units that define the truth measures agreement with oneself: a reference built from 40
    donors concludes that 40 donors find every effect. Even two disjoint halves of about 600 donors never agreed fully
    [Crampton 2026].
  * *Trade-off:* units held out for the reference are not available for the design grid; the split ratio trades the
    completeness of the reference against the range of designs tested, and should be reported [Crampton 2026].
  * Recipe: `recipes/stats/heldout.py` (disjoint, stratified, reproducible splits); its use for single-cell DE is
    `recipes/scrnaseq/empirical_power.py`.
* `STAT-RES-007` **Seeds and determinism follow `CODING_GUIDELINES.md` §15 (reproducibility).**

## 11. Bayesian analysis (optional)

*Read when:* you consider or fit a Bayesian model (priors, hierarchical shrinkage, MCMC), check its convergence or
posterior predictive fit, or report credible intervals or posterior probabilities next to frequentist results.

* `STAT-BAYES-001` **Bayesian models MAY be used when they fit the problem better** (hierarchical shrinkage, prior
  information, small samples with strong structure).
* `STAT-BAYES-002` **When used, state the priors and their justification, check convergence (R-hat, effective sample
  size), run posterior predictive checks, and report posterior intervals** with their probability
  level [van de Schoot 2021].
* `STAT-BAYES-003` **MUST NOT mix frequentist and Bayesian vocabulary**: a credible interval is not a confidence
  interval, and a posterior probability is not a p-value.

## 12. What to report

*Read when:* you write up, tabulate or plot a statistical result for a notebook, report, figure or methods section, or
check that a reported result can be reproduced from what was written.

Every statistical result reported in a notebook, table, figure or text MUST make the following
recoverable, in the result itself or in a linked methods note [Lang 2015; Percie du Sert 2020]:

1. `STAT-REP-001` **Question and unit:** The question as a comparison and the experimental unit.
2. `STAT-REP-002` **Sample size:** $n$ per group (experimental units), and units excluded with the reason.
3. `STAT-REP-003` **Model:** The model or test, with its formula (`~ batch + condition`), the software and its version.
4. `STAT-REP-004` **Sidedness and multiple testing:** One- or two-sided, and the multiple-testing method with the family
   size $m$.
5. `STAT-REP-005` **Estimate:** The estimate, its confidence interval and the exact p-value (or adjusted p); not only
   stars or "p < 0.05".
6. `STAT-REP-006` **Universe:** The universe of the result, as required by `CODING_GUIDELINES.md` §11 (numerical code):
   input set, filters and parameters.
7. `STAT-REP-007` **For figures:** what each point, bar and error bar represents (`FIGURE_GUIDELINES.md`, planned).
8. `STAT-REP-008` **Confirmatory or exploratory:** Whether the analysis was planned (confirmatory) or exploratory, the
   date of the plan, and every departure from it (`STAT-DES-009`, `STAT-DES-011`).

## 13. Implementation in Python

*Read when:* you implement a statistical test, model, correction, resampling or power calculation in code, choose a
Python package or function for it, need an R-only method, or set analysis parameters such as thresholds, alpha,
permutation counts or seeds.

* `STAT-IMPL-001` **Use established implementations; MUST NOT reimplement tests, models or corrections by hand
  except for teaching or validation.**

| Task | Python | Notes |
|---|---|---|
| Linear / generalized linear models | `statsmodels.formula.api` (`ols`, `glm`) | Robust errors: `.fit(cov_type="HC3")`. |
| Negative binomial with estimated dispersion | `statsmodels.formula.api.negativebinomial` | `glm` with `NegativeBinomial()` family uses a fixed dispersion. |
| Mixed models (linear) | `statsmodels.formula.api.mixedlm` | For GLMMs, use R (`lme4`, `glmmTMB`) through a file interface. |
| GEE | `statsmodels.formula.api.gee` | State the working correlation structure. |
| Ordinal outcomes | `statsmodels.miscmodels.ordinal_model.OrderedModel` | |
| Welch t-test | `scipy.stats.ttest_ind(a, b, equal_var=False)` | |
| Rank tests | `scipy.stats.mannwhitneyu`, `scipy.stats.brunnermunzel`, `scipy.stats.kruskal` | Interpret as in §3.3 (rank tests, `STAT-MOD-006`); the `kruskal` docstring states a null of equal medians, a reading that holds only under a shift model. When the groups do not overlap, `brunnermunzel` returns `nan` (`0.0` with `distribution="normal"`; SciPy 1.17.1); do not report either as a p-value. |
| Full-distribution (EDF/CDF) tests | `scipy.stats.anderson_ksamp`, `scipy.stats.cramervonmises_2samp`, `scipy.stats.anderson` | Prefer Anderson–Darling by default (`STAT-MOD-012`); pass `method=scipy.stats.PermutationMethod(...)` to `anderson_ksamp` so p-values are not clipped to `[0.001, 0.25]` (R: `kSamples::ad.test`, `twosamples::ad_test`; tail-sensitive Q–Q bands: `qqplotr` / `qqconf`). |
| Tukey, Dunnett | `scipy.stats.tukey_hsd`, `scipy.stats.dunnett` | |
| Equivalence (TOST, two one-sided tests) | `statsmodels.stats.weightstats.ttost_ind` | |
| Multiple testing (BH, BY: Benjamini-Yekutieli, Holm) | `statsmodels.stats.multitest.multipletests` | `method="fdr_bh"`, `"fdr_by"`, `"holm"`. |
| Permutation tests, bootstrap | `scipy.stats.permutation_test`, `scipy.stats.bootstrap` | Randomized permutations already use the formula of §10 (resampling); custom loops MUST apply it. With `n_resamples` at least the number of distinct permutations, `permutation_test` enumerates them and returns the exact p-value. |
| Power and sample size | `statsmodels.stats.power` | |
| Bulk RNA-seq DE | `pydeseq2` | See `RNASEQ_BULK_GUIDELINES.md`; validate against DESeq2 (`CODING_GUIDELINES.md` §3, languages). |

* `STAT-IMPL-002` **Call the R reference implementation through a standalone script when no adequate Python
  implementation exists.** When no adequate Python implementation exists (IHW: independent hypothesis weighting;
  `qvalue`; `limma`; `emmeans`; GLMMs: generalized linear mixed models), call the R reference implementation through a
  standalone script, as `CODING_GUIDELINES.md` §3 (languages) prescribes.
* `STAT-IMPL-003` **Analysis parameters (thresholds, $\alpha$, number of permutations, seeds) are named constants in
  the configuration module** (`CODING_GUIDELINES.md` §11, numerical code).

## 14. Glossary

*Read when:* you meet a statistical term in these guidelines whose exact meaning you are unsure of, or need a precise
definition of it for a report or a methods section.

* **Experimental unit**: the entity independently assigned to a condition or, in observational studies, sampled
  independently (e.g. a donor); defines $n$.
* **Null hypothesis ($H_0$)**: the model of "no effect" against which the data are compared.
* **p-value**: probability, if $H_0$ and all model assumptions were true, of a result at least as
  extreme as the one observed.
* **Confidence interval (95%)**: range produced by a procedure that contains the true value in
  95% of repeated experiments; the values reasonably compatible with the data under the model.
* **Type I error / false positive**: declaring an effect that does not exist. **Type II error /
  false negative**: missing a real effect. **Power**: $1 -$ probability of a type II error.
* **FWER (family-wise error rate)**: probability of at least one false positive in the family. **FDR**: expected
  proportion of false positives among the results declared significant.
* **Effect size**: the magnitude of the difference or association, in interpretable units.
* **Overdispersion**: variance larger than the Poisson model predicts; typical of biological
  counts.
* **Pseudoreplication**: analysing non-independent measurements as independent.
* **Double dipping (circular analysis)**: using the same data to select and to test.
* **Data leakage**: information from the evaluation data reaching model training.
