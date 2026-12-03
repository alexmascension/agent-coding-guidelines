# Meta-analysis guidelines

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 2.4.0 (2026-12-03)
>
> Key words **MUST**, **SHOULD**, **MAY** follow RFC 2119. Bracketed keys such as `[Borenstein 2023]` point to
> `OMICS_REFERENCES.md`; keys marked with a dagger point to `STATISTICS_REFERENCES.md`.
> A rule without a key word is a default with the force of SHOULD. Rules carry stable identifiers (e.g.
> `META-PROT-001`); overrides refer to them (`CODING_GUIDELINES.md` §0, rule identifiers).

## 0. How to use this document

*Read when:* you adopt or update this guide, decide which companion guides and references a meta-analysis copies, or
decide whether the general (Part A) or transcriptomic (Part B) sections apply.

* Audience: coding agents and people with introductory statistics. Each rule is followed by its rationale (*Why*, *Trade-off*, *Deviate when*) where it applies.
* Copy this file with `OMICS_REFERENCES.md`, `STATISTICS_GUIDELINES.md` and `STATISTICS_REFERENCES.md`; for omics
  meta-analyses also copy the guideline of the data type (`RNASEQ_BULK_GUIDELINES.md`, `SCRNASEQ_GUIDELINES.md`).
* Part A (§1–8) covers the general methodology of combining results across studies. Part B (§9–13) applies it to
  transcriptomic data, including single-cell data.
* Background texts: the *Cochrane Handbook* and *Introduction to Meta-Analysis* (Borenstein et al.), listed in
  `OMICS_REFERENCES.md` (Books and online resources).

## Part A. General methodology

## 1. Protocol before data

*Read when:* you plan a meta-analysis or systematic review, write or amend its protocol, search and screen studies,
check screening or extraction with a second pass, or report how studies were selected (PRISMA flow diagram).

* `META-PROT-001` **Write the protocol before collecting studies**: question, population or tissue, exposure or condition,
  comparison, outcome, inclusion and exclusion criteria, sources searched, effect measure and planned analyses
  (including subgroups and sensitivity analyses). Record it in `PROJECT_SCOPE.md` or the decisions log, with its date.
  *Why:* choosing studies or analyses after seeing results biases the combined estimate
  (`STATISTICS_GUIDELINES.md` §1, design).
  * *Trade-off:* the protocol may need amendments once studies are seen; amendments are allowed if dated and
    justified, and analyses added later are labelled as post hoc.
* `META-PROT-002` **Report the selection process with a PRISMA (Preferred Reporting Items for Systematic reviews and Meta-Analyses) 2020 flow diagram**: records found, screened, excluded with reasons,
  and included [Page 2021].
* `META-PROT-003` **Screening and data extraction SHOULD be checked by a second person or a second independent pass, and
  disagreements recorded.**

## 2. Data extraction and study quality

*Read when:* you extract effect estimates, standard errors, sample sizes and covariates from studies, align their
direction and scale, check studies for shared donors, cohorts or datasets, or assess their risk of bias.

* `META-EXTR-001` **Extract, for every study: the effect estimate, its standard error (or the data to compute it),
  sample size per group, and study-level covariates** (design, platform, tissue, population, sex, age).
* `META-EXTR-002` **Harmonize the direction and scale of effects** before combining (same reference group, same units, log scale for
  ratios).
  * *Why:* combining a study that reports treated versus control with one that reports control versus treated
    cancels real effects; mixing natural and log scales distorts weights.
* `META-EXTR-003` **Check independence between studies before combining**: shared donors or cohorts, reused control groups,
  re-deposited datasets and partially overlapping sample sets make studies dependent, so their combination counts
  the same evidence twice. Identify overlaps (sample identifiers, donor metadata, genotype or expression identity
  checks, `SAMPLE_IDENTITY_GUIDELINES.md`) and remove duplicates or model the dependence.
* `META-EXTR-004` **Assess risk of bias per study with a structured tool appropriate to the design** (RoB 2, the
  Cochrane risk-of-bias tool, for randomized trials [Sterne 2019]); for omics studies, record at least replication,
  confounding of batch with condition, and sample quality.

## 3. Effect measures

*Read when:* you choose the effect measure to combine (mean difference, Hedges' $g$, odds or risk ratio, $\log_2$ fold
change), consider shrunken fold changes, or studies differ in contrast, covariate adjustment, population or scale.

* `META-EFF-001` **Use an effect measure that is comparable across studies:**
  * continuous outcomes in different units: standardized mean difference (Hedges' $g$);
  * same units: mean difference;
  * binary outcomes: log odds ratio or log risk ratio;
  * expression: $\log_2$ fold change with its standard error, **unshrunken** (the maximum-likelihood estimate and its
    SE). Shrunken log fold changes are for ranking and display within a study; their prior differs between studies
    and they have no compatible standard error for inverse-variance weighting.
* `META-EFF-002` **Harmonize the estimand, not only scale and direction:** the same contrast, comparable covariate
  adjustment (e.g. both adjusted for sex and age) and comparable populations; record differences as study covariates.
* `META-EFF-003` **Ratios are combined on the log scale and back-transformed only for display.**

## 4. Statistical model

*Read when:* you fit the meta-analytic model: random or fixed (common) effect, the $\tau^2$ estimator (REML,
Paule-Mandel, DerSimonian-Laird), the confidence interval of the mean, or a meta-analysis of fewer than about 5 studies.

* `META-MOD-001` **Default: random-effects model.** Studies differ in population, protocol and platform, so their true effects are
  expected to differ. The random-effects mean is the average of a distribution of true effects
  [DerSimonian 1986; Riley 2011].
  * *Trade-off:* random-effects weights are more equal across studies than fixed-effect weights, so small studies
    gain influence; small-study effects (§6) then matter more.
* `META-MOD-002` **A fixed-effect (common-effect) model is justified only when the studies estimate the same true effect
  (same population and protocol); state the justification.**
* `META-MOD-003` **Estimate the between-study variance $\tau^2$ with REML (restricted maximum likelihood) or Paule-Mandel, not DerSimonian-Laird**
  [Veroniki 2015; Langan 2018].
  * *Why:* DerSimonian-Laird can underestimate $\tau^2$ when heterogeneity is substantial or studies are few, which
    makes confidence intervals too narrow [Veroniki 2015; Langan 2018].
* `META-MOD-004` **Compute the confidence interval of the mean with the Hartung-Knapp-Sidik-Jonkman (HKSJ) method**
  [IntHout 2014; Langan 2018]. With very few studies, HKSJ can be anticonservative or erratic; use the modified
  version [Röver 2015] or report both.
  * *Why:* the standard (Wald) interval ignores the uncertainty in $\tau^2$ and is too narrow with few or unequally
    sized studies; HKSJ uses a $t$ distribution with an adjusted variance [IntHout 2014].
* `META-MOD-005` **With fewer than about 5 studies, $\tau^2$ is poorly estimated.** Report this limitation; a Bayesian
  random-effects model with an informative prior on $\tau$ MAY be used.

## 5. Heterogeneity

*Read when:* you quantify or report between-study heterogeneity ($\tau^2$, $I^2$, Cochran's $Q$, prediction interval) or
try to explain it with subgroup analyses or meta-regression.

* `META-HET-001` **Report together: $\tau^2$ (or $\tau$), $I^2$, Cochran's $Q$ with its p-value, and the prediction
  interval** [Higgins 2002; Higgins 2003; Borenstein 2023].
  *Why:* $I^2$ is the proportion of observed variance due to true differences, not the size of those differences; the
  prediction interval gives the range in which the true effect of a new study is expected [Riley 2011].
* `META-HET-002` **Use this prediction interval only for $k \ge 3$; with few studies, report $\hat\tau^2$ with its
  confidence interval rather than a definitive interval.** An approximate 95% prediction interval of a random-effects
  meta-analysis with $k \ge 3$ studies is
  $$\hat\mu \pm t_{k-2,\,0.975}\sqrt{\hat\tau^2 + \widehat{SE}(\hat\mu)^2}$$
  It is not defined for $k = 2$ and is imprecise with few studies, because $\hat\tau^2$ is itself poorly
  estimated. With few studies, report $\hat\tau^2$ with its confidence interval and state that the between-study
  variation cannot be estimated reliably, rather than presenting a single interval as definitive.
* `META-HET-003` **Explore heterogeneity with subgroup analysis or meta-regression only for covariates planned in the
  protocol (§1, protocol), and only with enough studies** (rule of thumb: about 10 per covariate).

## 6. Small-study effects and publication bias

*Read when:* you draw or test a funnel plot (Egger), assess publication bias or small-study effects, or several effect
sizes come from the same study.

* `META-PUB-001` **Run funnel-plot asymmetry tests (Egger) only with at least 10 studies** [Sterne 2011; Egger 1997].
  With fewer, a funnel plot MAY be shown as a description; it is not interpreted as evidence for or against bias.
  * *Why:* with fewer studies the tests have too little power to distinguish asymmetry from chance [Sterne 2011].
* `META-PUB-002` **Asymmetry is not proof of publication bias**: heterogeneity, chance and small-study effects also produce it. Report
  "risk of publication bias" rather than its presence [Afonso 2023].
* `META-PUB-003` **Prefer sensitivity analyses that quantify how strong selective publication would have to be to change
  the conclusion [Mathur 2020], or model-averaged adjustment (robust Bayesian meta-analysis)** [Bartoš 2022].
* `META-PUB-004` **When several effect sizes come from the same study, bias tests and models MUST account for this
  dependence (multilevel models)** [Nakagawa 2021].

## 7. Sensitivity analyses

*Read when:* you check how robust a combined estimate is: leaving studies out, influence diagnostics, excluding studies
at high risk of bias, or alternative estimators and interval methods.

* `META-SENS-001` **Leave-one-out analysis and influence diagnostics.**
* `META-SENS-002` **Exclusion of studies at high risk of bias.**
* `META-SENS-003` **Alternative $\tau^2$ estimators and confidence-interval methods** (§4, statistical model).

## 8. Reporting

*Read when:* you write the results, figures, study table or methods of a meta-analysis, or name its software.

* `META-REP-001` **Forest plot** with study estimates, confidence intervals, weights, the combined estimate, its
  confidence interval and the prediction interval.
* `META-REP-002` **A table of all included studies** with extracted data and covariates, and the PRISMA checklist
  [Page 2021].
* `META-REP-003` **Software and version**; the R package metafor is the reference implementation
  [Viechtbauer 2010; Balduzzi 2019].

## Part B. Transcriptomic meta-analysis

## 9. Choosing the strategy

*Read when:* you decide how to combine transcriptomic studies: pooled re-analysis, effect-size combination, p-value
combination (Fisher, Stouffer, harmonic mean) or rank-based methods; or you select genes by effect size.

Decide, in the protocol, which of these strategies is used and why [Ramasamy 2008; Tseng 2012; Toro-Domínguez 2020]:

| Strategy | When | Main risk |
|---|---|---|
| **Pooled re-analysis**: uniformly reprocess raw data and fit one model with `study` as covariate | Raw data available, same technology | Study effects confounded with condition when a study contains only one group |
| **Effect-size combination**: per-study differential expression (DE), then random-effects meta-analysis of $\log_2$FC and SE per gene | Default for heterogeneous studies | Needs comparable effect measures and standard errors |
| **p-value combination** (Fisher, Stouffer) | Effect sizes not comparable across platforms | Loses direction and magnitude unless done per direction |
| **Rank-based** (RankProd, SumRank) | Mixed platforms, outlier-prone studies | Less interpretable effect sizes |

* `META-STRAT-001` **Effect-size combination is the default.** Reproducibility improves more with more datasets than with more samples
  per dataset, and stringent effect-size thresholds with relaxed significance cut-offs gave more reproducible genes
  [Sweeney 2016].
  * *Why:* combining effect sizes keeps direction and magnitude and allows heterogeneity to be estimated per gene;
    p-value combination only says that some study shows an effect.
  * *Note:* an effect-size threshold used to select genes is prioritization; the FDR of the selected set is then not
    controlled. FDR control above a threshold needs a test against it (`STATISTICS_GUIDELINES.md` `STAT-MT-007`).
* `META-STRAT-002` **p-value combination MUST be done separately for each direction (one-sided p-values),** so that up-
  and down-regulation in different studies do not combine into a significant result [Rau 2014]. The two one-sided
  analyses form one family: correct across both directions (e.g. per gene, twice the smaller of the two combined
  p-values, capped at 1, then adjusted across genes). A combined p-value in one direction shows an effect in that
  direction in at least one study, not replication across studies. For dependent tests, the harmonic mean p-value
  MAY be used [Wilson 2019], with conditions: the raw harmonic mean is anti-conservative and MUST NOT be compared
  directly with $\alpha$; use the asymptotically exact procedure of its author's R package (`harmonicmeanp::p.hmp`,
  as amended in the published correction), and state that its family-wise error control is approximate and relies
  on the assumptions of that procedure.
* `META-STRAT-003` **Rank products are an option for microarray and mixed-platform data** [Hong 2006].

## 10. Data sources and harmonization

*Read when:* you obtain or harmonize public omics data for a meta-analysis: reprocessing raw data, choosing a pipeline
or uniformly processed resource, mapping gene identifiers, curating study metadata, re-demultiplexing pooled single-cell
data, or using published gene lists.

* `META-DATA-001` **Reprocess raw data with one pipeline, genome build and annotation release** when possible
  (`RNASEQ_BULK_GUIDELINES.md` §2–4, reference and quantification), **and propose the pipeline to the user before
  reprocessing** (`CODING_GUIDELINES.md`, `CODE-AGENT-005`). Check at that moment, not from this guide: the latest
  release of the pipeline named by the data-type guide and its changes since the release named there; other pipelines
  for the data type in the nf-core catalogue; uniformly processed resources that make reprocessing unnecessary:
  recount3 [Wilks 2021], ARCHS4 [Lachmann 2018] for human and mouse RNA-seq, CZ CELLxGENE Discover and Census for
  single-cell data [CZI 2024]. The proposal lists the options found with release and date, and recommends one. Every
  study then uses the same release and the same deviations (`CODE-PIPE-004`).
  * *Why:* differences in reference, annotation and quantifier produce study-specific gene-level differences
    (`RNASEQ_BULK_GUIDELINES.md` §2) that a meta-analysis would interpret as heterogeneity; the pipeline catalogue and
    its releases change faster than this guide. *Trade-off:* reprocessing costs compute; when raw data are
    unavailable, record each study's pipeline as a study covariate.
* `META-DATA-002` **Map genes to a common identifier set and report genes missing from each study; a gene absent from a
  study is missing, not zero.**
* `META-DATA-003` **Curate study-level metadata into one table with controlled vocabulary** (`CODING_GUIDELINES.md` §6).
* `META-DATA-005` **When reprocessing pooled single-cell data from another study, re-run genotype demultiplexing and compare it with the
  authors' assignment when available** (`SAMPLE_IDENTITY_GUIDELINES.md` §6). Look for author labels in deposited
  processed objects (h5ad, loom, RDS, browser exports such as SCope or cellxgene), not only in the raw-data archive.
  If the authors labelled clusters with data that are not deposited (e.g. bulk RNA-seq of the donors), record that the
  donor labels depend on those data and request them together with raw-data access.
* `META-DATA-004` **Prefer full per-gene summary statistics over published lists of significant genes:** lists are
  already filtered by significance and bias the combination.

## 11. Single-cell meta-analysis

*Read when:* the meta-analysis combines single-cell studies: differential expression across studies, harmonizing
cell-type labels, checking cell-type replicability, or using batch-corrected values.

* `META-SC-001` **Per study, run pseudobulk DE per cell type** (`SCRNASEQ_GUIDELINES.md` §10, condition DE), then combine across
  studies. MUST NOT merge cells from several studies and run tests that treat cells as replicates
  (`SCRNASEQ_GUIDELINES.md` `SC-DE-001`).
  * *Why:* pooling cells from several studies and testing them treats cells as replicates and ignores study and
    donor (pseudoreplication at a larger scale); when conditions are unbalanced across studies, study is also
    confounded with condition. Per-study pseudobulk keeps the donor as the unit and lets heterogeneity between studies
    be measured.
  * *Deviate when:* a joint pseudobulk model with donors as units and study in the model MAY replace the per-study
    analysis when every study contains every compared condition; between-study heterogeneity then needs a
    study × condition term.
* `META-SC-002` **Harmonize cell-type labels** across studies with a common reference (label transfer or CellTypist), and check that
  each cell type is replicable across studies with MetaNeighbor [Crow 2018].
* `META-SC-003` **In neurodegenerative diseases, expect DE genes from single studies to reproduce poorly; consider a
  reproducibility-based method (SumRank).** DE genes from single studies of neurodegenerative diseases reproduce poorly
  across studies; a non-parametric reproducibility-based method (SumRank) identified DE genes with higher specificity
  and sensitivity than merging datasets or aggregating p-values [Nakatsuka 2025].
* `META-SC-004` **Batch-corrected values MUST NOT be used for DE across studies;** modelling study or batch as a
  covariate on uncorrected data performs better [Nguyen 2023].

## 12. Reporting (omics)

*Read when:* you report the datasets, per-gene results, multiple-testing correction or leave-one-out sensitivity of a
transcriptomic meta-analysis.

1. `META-OREP-001` **Table of datasets:** accession, technology, tissue, species, $n$ per group, processing, inclusion
   reason.
2. `META-OREP-002` **Per gene:** combined estimate, confidence interval, $\tau^2$, $I^2$, number of studies
   contributing, and direction consistency (number of studies with the same sign).
3. `META-OREP-003` **Multiple-testing correction across genes of the combined p-values** (`STATISTICS_GUIDELINES.md` §7,
   multiple testing).
4. `META-OREP-004` **Leave-one-out sensitivity:** Sensitivity of the main results to leaving each study out.

## 13. Python implementation

*Read when:* you are about to implement a meta-analysis step and need its Python function or R reference package.

| Task | Python | R reference (via script) |
|---|---|---|
| Random-effects meta-analysis (Paule-Mandel, DerSimonian-Laird) | `statsmodels.stats.meta_analysis.combine_effects` | `metafor::rma` |
| HKSJ confidence interval | `combine_effects(..., use_t=True)`; row `"random effect wls"` of `summary_frame()` | `metafor::rma(test = "knha")` |
| REML $\tau^2$, meta-regression | `pymare` | `metafor::rma(method = "REML")` |
| Prediction interval | compute with the formula of §5 (heterogeneity) | `metafor::predict` |
| p-value combination | `scipy.stats.combine_pvalues` (Fisher, Stouffer) | `metaRNASeq` |
| Publication-bias sensitivity | — | `PublicationBias`, `RoBMA` |
| Cell-type replicability | — | `MetaNeighbor` |
| Public data | — | `recount3`; ARCHS4 and CELLxGENE Census via their Python clients |
