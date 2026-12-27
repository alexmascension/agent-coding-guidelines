# Bulk RNA-seq guidelines

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 4.2.1 (2026-12-27)
>
> Key words **MUST**, **SHOULD**, **MAY** follow RFC 2119. Bracketed keys such as `[Conesa 2016]` point to
> `OMICS_REFERENCES.md`; keys with a dagger, e.g. `[Schurch 2016†]`, point to `STATISTICS_REFERENCES.md`. Each rule is
> followed by ***Why*** (mechanism), ***Trade-off*** (cost) and ***Deviate when*** (situations the rule does not cover;
> after a MUST rule they are outside its scope, not exceptions to it), where they apply.
> A rule without a key word is a default with the force of SHOULD. Rules carry stable identifiers (e.g.
> `BULK-DES-001`); overrides refer to them (`CODING_GUIDELINES.md` §0, rule identifiers).

## 0. How to use this document

*Read when:* you start a bulk RNA-seq project, decide which guides and reference files to copy with this one, check
whether a task (sex checks, sample identity, deconvolution, microbial reads) belongs to another guide, or choose between
Python and R tools.

* Audience: coding agents and people with introductory statistics.
* Copy with `OMICS_REFERENCES.md`, `STATISTICS_GUIDELINES.md` and `STATISTICS_REFERENCES.md`; also copy
  `SCRNASEQ_GUIDELINES.md` when modeling repeated samples per donor (`BULK-DES-001` references `SC-DES-005`), and any
  related guides that apply: `SEX_INFERENCE_GUIDELINES.md` (sex checks and sex-matched references),
  `SAMPLE_IDENTITY_GUIDELINES.md` (duplicates, swaps), `DECONVOLUTION_GUIDELINES.md` (cell composition),
  `MICROBIAL_PROFILING_GUIDELINES.md` (microbial reads among the unmapped reads), `RNASEQ_LONGREAD_GUIDELINES.md` (any
  sample sequenced with ONT or PacBio RNA reads, alone or in a hybrid design).
* Scope: short-read bulk RNA-seq of human and mouse, from FASTQ to gene- and transcript-level differential analysis and
  enrichment. Long reads follow `RNASEQ_LONGREAD_GUIDELINES.md`, which reuses §7 to §9 here for differential analysis. Workflow references: [Conesa 2016; Love 2016a; Chen 2016; Law 2014†].
* Language: Python first (`pydeseq2`, `gseapy`, `decoupler`); R packages through scripts (`CODING_GUIDELINES.md` §3).

## 1. Design

*Read when:* you plan a bulk RNA-seq study: the number of replicates or sequencing depth, samples that share a donor
(tissues, time points, aliquots, pools), technical factors to balance and record (batches, RIN, kit), or biological
covariates such as sex and age.

* `BULK-DES-001` **The experimental unit is the biological sample**; technical replicates (re-sequencing of a library) are summed.
  * **Samples that share a donor are dependent**: several tissues, time points or aliquots of one donor, or pools that
    contain the same donor. Model the donor (`STATISTICS_GUIDELINES.md` `STAT-DES-002`) with the designs of
    `SCRNASEQ_GUIDELINES.md` `SC-DES-005`: `~ donor + condition` when the condition varies within donors; a mixed
    model or `limma::duplicateCorrelation` when it varies between donors; aggregation to the donor only under the
    condition stated there.
  * *Why:* a test that treats such samples as independent counts one donor several times and is overconfident about
    the population of donors (`STATISTICS_GUIDELINES.md` §4, hierarchical data).
* `BULK-DES-002` **Plan at least 6 biological replicates per group** for a general DE (differential expression) study
  [Schurch 2016†]. This is a planning default from a benchmark, not a power calculation; the sample size of a study
  is justified as in `STATISTICS_GUIDELINES.md` §1 (design).
  * *Why:* with fewer, only large changes are detected, and estimates of dispersion are unstable.
* `BULK-DES-003` **More replicates rather than more depth** beyond about 20 million reads per sample [Ching 2014].
* `BULK-DES-004` **Balance technical factors across conditions** (extraction, library and sequencing batches) and record them with
  RIN (RNA integrity number) or DV200 (percentage of RNA fragments longer than 200 nucleotides), library kit, strandedness, read length, and, for postmortem tissue, postmortem interval.
  * *Why:* a technical factor confounded with the condition cannot be removed afterwards [Leek 2010†]; RNA quality is
    the main technical factor in postmortem tissue (§7).
* `BULK-DES-005` **Record sex, age and other biological covariates** and plan them in the model.

## 2. Reference genome and annotation

*Read when:* you choose or build the genome build, annotation release or quantification index, decide whether to use
sex-matched references, filter the transcript annotation, or map gene IDs to symbols.

* `BULK-REF-001` **One genome build and one annotation release for all samples**, recorded in `PROJECT_CONTEXT.md` §6.
  * *Why:* the gene model changes counts substantially: comparing RefSeq and Ensembl annotations, only 16% of genes had
    identical counts and 9% differed by 50% or more [Zhao 2015]. Changing the annotation mid-project requires
    re-quantifying everything.
* `BULK-REF-002` **Sex-matched references** (Y masked for XX; Y PAR: pseudoautosomal region, masked for XY) SHOULD be used when
  sex-chromosome or PAR genes are analysed or sex is a study variable; the routing rule, including uncertain calls,
  is the one of `SEX_INFERENCE_GUIDELINES.md` §4 (reference genome) [Olney 2020].
* `BULK-REF-003` **Full annotation, filtered at analysis time**: quantify against the complete transcript annotation and apply
  filters (e.g. primary or MANE transcripts, expression) afterwards.
  * *Why:* removing transcripts from the index forces their reads onto similar isoforms, biasing those isoforms.
  * *Trade-off:* more ambiguity between isoforms, larger outputs; inferential replicates (§4) quantify that ambiguity.
  * *Deviate when:* for transcript-usage analyses, prefiltering lowly used isoforms improves FDR (false discovery rate) control [Soneson 2016b];
    it is done on the expression estimates, after quantification.
* `BULK-REF-004` **Identify genes by stable Ensembl IDs**; map to symbols only for display, through the same release.

## 3. Read-level quality control

*Read when:* you run or review FastQC, MultiQC or per-sample alignment metrics, infer or check library strandedness, run
sex or identity checks before combining samples, or keep or profile reads that did not align to the host.

* `BULK-RQC-001` **FastQC per FASTQ, aggregated with MultiQC** [Ewels 2016]; keep the report with the run outputs.
* `BULK-RQC-002` **Per sample: total reads, mapping rate, rRNA fraction, duplication, gene-body coverage (3' bias
  indicates RNA degradation) and inferred strandedness, which MUST match the library kit.**
* `BULK-RQC-004` **Strandedness MAY be inferred per sample before the main run**, from a screening alignment (e.g. the one of
  `SEX_INFERENCE_GUIDELINES.md` §3): with STAR `--quantMode GeneCounts`, column 3 of `ReadsPerGene.out.tab` counts
  reads whose first mate is on the gene's strand and column 4 those whose second mate is; the reverse fraction is
  column 4 / (column 3 + column 4). Pass the result per sample to the pipeline (e.g. the `strandedness` column of the
  nf-core samplesheet), with `auto` where it is undetermined, and check it against the kit where the kit is known.
  * *Why:* the kit is often missing from public metadata; a per-sample value avoids one wrong setting for a whole
    cohort.
  * *Trade-off:* this fraction is lower than the library-type fraction of Salmon, because reads of a gene that
    overlaps another gene on the opposite strand count against the expected strand, and it varies by tissue (in one
    postmortem CNS cohort, unpublished: median about 0.84 in cerebellum and 0.87–0.89 in other regions, against
    0.93 from Salmon on a test sample). Cut-offs designed for Salmon (e.g. 0.8 in nf-core/rnaseq) are not
    transferable; set them from the cohort's distribution.
* `BULK-RQC-003` **Sex and identity checks follow `SEX_INFERENCE_GUIDELINES.md` and `SAMPLE_IDENTITY_GUIDELINES.md`; run
  them before any analysis that combines samples.**
* `BULK-RQC-005` **Reads that do not align to the host MAY be profiled for microbial content; if they are, the profiling follows
  `MICROBIAL_PROFILING_GUIDELINES.md`.** Keep the unaligned reads of the host alignment (e.g. `--save_unaligned` in
  nf-core/rnaseq) when such a profiling is planned, and record the library protocol (`MICROBIAL_PROFILING_GUIDELINES.md`
  §2).
  * *Why:* the microbial fraction of host RNA-seq is a low-biomass sample dominated by contaminants; analysing it
    with the habits of host expression analysis produces false findings [Salter 2014; Gihawi 2023].

## 4. Quantification

*Read when:* you run nf-core/rnaseq, STAR, Salmon or kallisto, set Salmon bias options or inferential replicates,
aggregate transcripts to genes with tximport, choose which values a DE tool receives (counts, TPM, FPKM), or archive
alignment BAM or CRAM files.

* `BULK-QUANT-001` **Default: `nf-core/rnaseq` with `--aligner star_salmon`** [Ewels 2020], pinned to a release.
  * *What it does:* STAR aligns to the genome [Dobin 2012] and writes a second BAM projected onto the transcriptome;
    Salmon in alignment mode distributes each fragment among compatible transcripts with an EM (expectation-maximization) algorithm [Patro 2017].
  * *Why:* genome BAMs are needed for QC (quality control), sex and identity fingerprints, splice junctions and regions of interest,
    and the transcript-level estimates come from the same alignments.
  * *Deviate when:* no BAMs are needed: Salmon in selective-alignment mode with the genome as decoys is faster and
    nearly as accurate [Srivastava 2020]; kallisto is similar [Bray 2016]. In benchmarks the differences between
    modern quantifiers are smaller than those caused by the annotation [Teng 2016; Zhang 2017; Zhao 2015].
  * Long reads (ONT, PacBio) do not go through `nf-core/rnaseq`: `RNASEQ_LONGREAD_GUIDELINES.md` §5 and §9.
* `BULK-QUANT-002` **Salmon options: `--seqBias --gcBias` always; `--numGibbsSamples 20` (or bootstraps) whenever transcript-level
  analysis is possible.** With nf-core: `--extra_salmon_quant_args '--seqBias --gcBias --numGibbsSamples 20'`.
  * *Why `--seqBias`:* random-hexamer priming over-represents some fragment starts; Salmon learns the pattern per
    sample and corrects effective transcript lengths.
  * *Why `--gcBias`:* PCR amplifies GC-extreme fragments less efficiently, and the bias differs between batches; if
    two isoforms differ in a GC-rich exon, uncorrected bias changes which isoform appears dominant and produces false
    isoform switches between batches [Love 2016b].
  * *Why inferential replicates:* when isoforms share most exons, the EM gives one point estimate whose uncertainty is
    technical. Gibbs samples quantify it, and methods that use them control the FDR for ambiguous transcripts: swish
    [Zhu 2019] and edgeR with divided counts for transcript expression [Baldoni 2023] and usage [Baldoni 2025].
  * *Trade-off:* minutes per sample and tens of MB of output per sample; far cheaper than re-quantifying a cohort.
  * *Deviate when:* only gene-level DE will ever be done; inferential replicates are then optional.
* `BULK-QUANT-003` **Transcript to gene**: aggregate with tximport [Soneson 2016a].
  * For DESeq2 or edgeR in R: counts with average-transcript-length offsets.
  * **For `pydeseq2`: `countsFromAbundance = "lengthScaledTPM"`**, because `pydeseq2` (0.5) accepts sample size
    factors but not gene-by-sample offsets.
  * *Why:* gene counts that ignore changes in isoform length between samples bias gene-level DE; both options correct
    for it [Soneson 2016a].
  * Recipe: `recipes/bulk/counts_io.py` (nf-core gene tables) and `recipes/bulk/tximport_lengthscaled.R` (Salmon
    runs outside nf-core).
* `BULK-QUANT-004` **DE tools take counts, never TPM (transcripts per million), FPKM (fragments per kilobase per million mapped fragments) or normalized values**; TPM and RPKM (reads per kilobase per million mapped reads) are within-sample measures and MUST NOT
  be used to compare samples or protocols [Zhao 2020].

* `BULK-QUANT-005` **Archived genome alignments (`HPC_GUIDELINES.md` §2, `HPC-FLOW-006`) SHOULD keep the tags that
  downstream steps read** and MAY drop raw read-level tags whose content stays retrievable from the FASTQs. Keep `NH`,
  `HI`, `AS`, `nM`, `XS` when written (strand of spliced reads in unstranded libraries) and the read group (`RG`, used
  by fingerprinting tools). With UMIs, keep the UMI used for deduplication (`RX`, and `MI` when molecules were grouped)
  and MAY drop the raw UMI and its qualities (`OX`, `QX`). The transcriptome-projected BAM is not archived once
  `quant.sf` is validated: only Salmon reads it, and it is reproducible from the FASTQs.
  * *Why:* same reasoning as `SCRNASEQ_GUIDELINES.md` §3 (`SC-QUANT-005`): junctions, variants, sex and identity
    checks and regions of interest need the genome alignment, and re-mapping costs a download and an alignment.
  * *Trade-off:* UMI correction or deduplication cannot be redone with another method from the CRAM; that needs the
    FASTQs.
  * *Deviate when:* the FASTQs will not remain available: keep the raw UMI tags.

## 5. Filtering and normalization

*Read when:* you filter low-count genes, choose or apply a between-sample normalization (median-of-ratios, TMM,
spike-ins, control genes), expect a global shift in expression, or suspect gene-length bias in fold changes or
enrichment.

* `BULK-NORM-001` **Filter low-count genes** with a design-based rule, e.g. a minimum count (around 10) in at least as many samples as
  the smallest group.
  * *Why:* low-count genes cannot reach significance and only increase the multiple-testing burden. The rule uses group
    size, not the condition of individual samples, so it does not bias the test.
  * Recipe: `recipes/bulk/deseq2.py` (`filter_genes`).
* `BULK-NORM-002` **Use the normalization of the DE method**: median-of-ratios (DESeq2, `pydeseq2`) [Anders 2010] or TMM (trimmed mean of M-values; edgeR)
  [Robinson 2010]. Both assume that most genes are not DE.
  * *Deviate when:* a global shift in expression is expected (transcriptional amplification, very different
    composition); use spike-ins or control genes (RUV, removal of unwanted variation) [Risso 2014; Evans 2017].
* `BULK-NORM-003` **Gene length bias can be sample-specific** and is not removed by TMM, median-of-ratios or RPKM; it creates false
  enrichment of short-gene (ribosomal) and long-gene (extracellular matrix) sets [Mandelboum 2019]. Check it by
  plotting log fold changes against gene length; if present, use conditional quantile normalization (cqn) or EDASeq
  with length as a sample-specific covariate.
  * Recipe: `recipes/bulk/length_bias.py` (per-sample length slopes, their association with the condition, and
    log fold change by length decile).

## 6. Exploration

*Read when:* you transform counts for PCA, heatmaps or clustering (VST, rlog, log-CPM), plot a sample PCA or correlation
heatmap, or see samples separate by a technical variable and consider excluding them.

* `BULK-EXPL-001` **Transformation for PCA (principal component analysis), heatmaps and clustering: VST (variance-stabilizing transformation)** (`pydeseq2`: `dds.vst(use_design=False)`).
  * *Why VST:* it stabilizes the variance across the expression range (raw or simply log-transformed counts are
    dominated by noise at low counts); for high counts it approaches $\log_2$ of normalized counts, so it remains
    interpretable; it is available in Python and scales to thousands of samples.
  * *Trade-off:* `use_design=False` (equivalent to `blind=TRUE` in DESeq2) is right for QC; for downstream use in
    designs with large expected differences, `use_design=True` avoids shrinking real differences.
  * *Deviate when:* rlog (R only, slow beyond a few dozen samples) for small studies; log-CPM with a prior count
    (edgeR/limma) when working in the limma framework.
* `BULK-EXPL-002` **PCA** on the top ~500 variable genes, coloured by condition and by **every** technical variable; sample correlation
  heatmap.
* `BULK-EXPL-003` **Samples that separate by a technical variable are a modelling problem (§7), not outliers to drop.**
  Exclude samples only by criteria fixed in advance (`STATISTICS_GUIDELINES.md` §2).

## 7. Known and hidden factors

*Read when:* you add batch, platform, sex, age, RIN or postmortem interval to the design, estimate hidden factors (qSVA,
RUV, SVA, PCA) or choose how many, or consider batch-corrected counts such as ComBat-seq for testing.

* `BULK-HF-001` **Known covariates first**: batch, platform, sex, age, and RNA quality (RIN), plus postmortem interval for postmortem
  tissue.
  * *Why:* including RIN as a covariate corrects most degradation-driven bias, provided RIN is not confounded with the
    condition [Gallego Romero 2014].
* `BULK-HF-002` **Hidden factors MAY be estimated and added as covariates**, with every biological variable of interest already in
  the model. Choice of method:

  | Method | Use when | Main risk |
  |---|---|---|
  | **qSVA** (quality surrogate variable analysis) [Jaffe 2017] | Postmortem brain, RNA quality correlated with diagnosis | Developed in cortex; transfer to other tissues (e.g. spinal cord) is untested. The factors can also follow cell composition; when the condition changes composition, they remove part of its effect (`BULK-HF-005`) |
  | **RUV** with control genes, replicate samples (RUVs), or RUV-III with pseudo-replicates (PRPS) for large multi-batch cohorts [Gagnon-Bartsch 2011; Risso 2014; Molania 2022] | Negative controls or replicate samples exist | Poor controls absorb biology |
  | **SVA** (surrogate variable analysis) / svaseq [Leek 2007; Leek 2014] | No controls, moderate sample size | Removes real biological signal not in the model (e.g. sex, copy number) [Jaffe 2015] |
  | **PCA of expression** | QTL (quantitative trait locus) mapping (no single condition of interest) | In DE, PCs can absorb the condition; SVA and RUV protect it |

  * *Why qSVA in postmortem brain:* when RNA quality correlates with diagnosis, quality metrics alone do not remove the
    confounding; qSVA, based on degradation-associated regions, more than tripled replication across independent
    studies [Jaffe 2017].
  * *Why PCA only for QTL:* for molecular QTL mapping PCA matched or outperformed SVA, PEER (probabilistic estimation of expression residuals) and HCP (hidden covariates with prior) and is much faster
    [Zhou 2022; Stegle 2012], but in DE the factors must be estimated with the condition protected.
  * *Note:* principal components of the residuals after regressing out the known design (`residual_pcs` in
    `recipes/bulk/hidden_factors.py`) are not PCA of expression: the design is protected, but they are an exploratory
    estimator for the sensitivity analysis of `BULK-HF-003`, not a substitute for qSVA, SVA or RUV, and they do not
    remove confounding between a hidden factor and the condition.
* `BULK-HF-003` **Number of factors**: use the method's estimate (`num.sv` in SVA; for RUV, choose $k$ with relative log expression
  plots and p-value histograms), and report how the DE list changes over a range of $k$.
  * *Why:* too many factors absorb real signal; too few leave confounding. Stability over $k$ shows whether
    conclusions depend on the choice.
  * Recipe: `recipes/bulk/hidden_factors.py` (DE across a grid of $k$ with overlap against the chosen $k$, for
    factors from any method; plus residual principal components with the known design protected, an exploratory
    estimator that is not qSVA, RUV or SVA and does not remove confounding between a hidden factor and the
    condition).
* `BULK-HF-004` **MUST NOT use batch-corrected matrices for testing**; model batch as a covariate on the original counts
  (`BULK-HF-001`).
  * *Why:* a corrected matrix is then tested as if it had been observed, so the uncertainty of the batch estimates is
    lost; when groups are unbalanced across batches, corrections that preserve group differences exaggerate
    significance [Nygaard 2015†]. A covariate keeps the uncertainty of the batch estimate in the model.
  * *Note:* ComBat-seq was proposed by its authors to produce adjusted integer counts for DE software. In their
    simulations, DE on its output had slightly higher power than batch as a covariate when batches differed in
    dispersion (true positive rate 0.89 against 0.87 in their realistic setting), and a false-positive rate of
    0.059–0.067, as for ComBat on logCPM, when batches did not differ in dispersion, a case the authors call
    unrealistic [Zhang 2020†]. The guide keeps the covariate for the reason above, not
    because the adjusted counts were shown to fail.
* `BULK-HF-005` **When hidden factors are associated with the condition, check what they capture before
  interpreting either model, and report the DE with and without them.** Pre-specify these checks with the analysis
  plan:
  1. **Direction of the nuisance process.** Correlate the per-gene DE statistic with the per-gene statistic of the
     nuisance process. For RNA degradation, use the degradation t-statistics of `qsvaR` (`degradation_tstats`,
     `DEqual`) [Jaffe 2017]. A clear correlation without the factors and none with them shows that the factors remove
     that process; no correlation does not show that nothing else is confounded.
  2. **Composition.** Regress each factor on cell-type proportions (`DECONVOLUTION_GUIDELINES.md`; marker scores only
     as a coarse substitute) and on the measured quality covariates (RIN, postmortem interval). Repeat the test of
     association between factors and condition with the proportions added: if the association drops, the factors
     carry composition.
  3. **Loadings.** Correlate the loadings of each factor with the nuisance statistic of (1). Factors whose loadings
     do not follow it are not, on this evidence, quality factors.
  4. **Calibration.** Run the global null (`BULK-DE-005`; `STATISTICS_GUIDELINES.md`, `STAT-MT-010`) with the factors
     in the model and with the DE engine that will be reported. Factors whose estimation uses the condition labels
     (for example axes fitted on the control samples only) MUST be re-estimated inside every permutation; fixed
     factors estimated with the real labels leak them into the null.
  * *Why:* hidden factors are estimated from expression, so they absorb any source of variation that moves the
    features they are built from, including biology of the condition. In postmortem spinal cord, ALS shifts glial and
    oligodendrocyte markers, and qSVA factors followed these shifts more than RIN did; adding them removed most of
    the differential expression, including part that may be disease biology. In the same cohort, a model with
    factors fitted on control axes was calibrated under one engine and not under another with the same permutations.
    The checks show which reading the data support; they do not decide it. Whether the DE should be adjusted for
    composition is a question of the estimand (change at equal composition, or total change in the tissue), stated
    in the plan.
  * *MUST NOT* drop individual factors after looking at their association with the condition or at the DE results.
    A rule that keeps or removes factors (for example, only factors whose loadings follow the degradation statistic)
    is fixed before the DE with that rule is fitted, applied to every stratum and reported as a sensitivity analysis
    (`STATISTICS_GUIDELINES.md`, `STAT-DES-010`).
  * *Deviate when:* the factors are not associated with the condition: they then cost precision but do not bias the
    contrast, and the checks are optional.

## 8. Differential expression

*Read when:* you run differential expression (pydeseq2, DESeq2, edgeR, limma-voom), choose its test, shrink, threshold
or compare log fold changes, run a permuted-label check on a large cohort, or write a DE results table.

* `BULK-DE-001` **Default in Python: `pydeseq2`** [Muzellec 2023]; R options: DESeq2 [Love 2014†; Love 2016a], edgeR quasi-likelihood
  [Chen 2016], limma-voom [Law 2014†]. When `pydeseq2` results are reported, verify on one contrast that they agree with
  DESeq2.
* `BULK-DE-002` **Wald test** for a two-level contrast; **likelihood-ratio test** for factors with several levels or time courses.
  `pydeseq2` 0.5 has no likelihood-ratio test; run it with DESeq2 in R through a script (`CODING_GUIDELINES.md` §3,
  languages and tooling).
* `BULK-DE-003` **Shrunken log fold changes** for ranking and plots [Zhu 2018†]; keep unshrunken estimates and standard errors in the
  results table.
  * When log fold changes from different DE tools are compared, shrink them with one common estimator (e.g. ashr, from
    each tool's estimate and standard error) so that differences reflect the tests, not the shrinkage
    [Crampton 2026†; Stephens 2016†].
* `BULK-DE-004` **Minimum effect**: test against a threshold (`lfcThreshold`, TREAT) rather than filtering by fold change afterwards
  [McCarthy 2009†; Ebrahimpoor 2021†].
* `BULK-DE-005` **Large human cohorts**: run a global-null diagnostic by repeating the whole analysis with permuted condition
  labels [Li 2022†]; with exaggerated false positives, permuted labels still produce many discoveries.
  * The permutation scheme MUST be justified: permuting within strata (batch, platform) does not preserve the
    association of the condition with age, sex, RNA quality or postmortem interval
    (`STATISTICS_GUIDELINES.md` §10, resampling). Report the scheme, the number of permutations and the Monte Carlo uncertainty of the fraction
    of permutations with discoveries.
  * Passing the diagnostic shows that the pipeline does not create discoveries from nothing; it does not establish
    FDR control when some genes are truly DE.
  * When the diagnostic fails, compare engines on the same design, genes and permutations before changing the model
    (for example limma-voom with `voomWithQualityWeights` and `eBayes(robust = TRUE)` [Law 2014†; Liu 2015†]): it
    separates the calibration of the engine from that of the model. Report the engine comparison next to the
    chosen model.
  * Recipe: `recipes/bulk/fdr_calibration.py`.
* `BULK-DE-006` **Write the DE results table with these columns.** Results table: `gene_id`, `gene_symbol`, `base_mean`,
  `log2_fold_change`, `lfc_se`, `log2_fold_change_shrunk`, `stat`, `p_value`, `p_adjusted`, contrast name. Record the
  multiple-testing procedure (Benjamini–Hochberg by default in DESeq2/pydeseq2) in table metadata and name the column
  after the procedure in reports or when comparing methods (`STATISTICS_GUIDELINES.md`, `STAT-MT-009`).
* `BULK-DE-007` **Recipe: `recipes/bulk/deseq2.py`** (pydeseq2 with this results table, minimum-effect test, shrinkage
  and VST).

## 9. Transcript-level analyses

*Read when:* you analyse transcripts or isoforms rather than genes: differential transcript expression or usage, isoform
switches, or tools such as swish, edgeR with divided counts, DRIMSeq or DEXSeq.

* `BULK-TX-001` **Distinguish DGE (differential gene expression), DTE (differential transcript expression) and DTU
  (differential transcript usage: a change in isoform proportions).**
* `BULK-TX-002` **DTE and DTU use inferential replicates** (§4): swish [Zhu 2019] or edgeR/limma with divided counts [Baldoni 2023;
  Baldoni 2025]. Without replicates, DRIMSeq or DEXSeq with stage-wise testing [Love 2018; Anders 2012] and isoform
  prefiltering [Soneson 2016b].
  * *Why:* methods that ignore quantification uncertainty inflate the FDR for transcripts with high ambiguity
    [Zhu 2019].

## 10. Enrichment and activity inference

*Read when:* you run gene-set enrichment on bulk results (GSEA, over-representation, camera, goseq), choose its ranking
statistic or background, infer pathway or transcription-factor activity with decoupler, PROGENy or CollecTRI, or use
mouse gene sets.

* `BULK-ENR-001` **Ranked tests (GSEA, gene set enrichment analysis)** on all tested genes ranked by a signed statistic [Subramanian 2005; Korotkevich 2016;
  Fang 2022].
  * *Note:* A practical protocol for the full workflow is given in [Reimand 2019].
* `BULK-ENR-002` **Over-representation analysis** with the tested genes as background (`STATISTICS_GUIDELINES.md` §9)
  [Wijesooriya 2022†].
* `BULK-ENR-003` **Length and detection bias**:
  * goseq adjusts over-representation analysis for the higher detection power of long genes [Young 2010]; it applies
    to full-length protocols, not to 3' tag data;
  * sample-specific length bias also affects ranked tests (§5) [Mandelboum 2019].
* `BULK-ENR-004` **Inter-gene correlation**: tests that permute genes assume genes are independent; correlated genes in a set inflate
  type I error. camera estimates the correlation and keeps the error controlled [Wu 2012]; under phenotype permutation,
  several methods showed large false-positive rates [Tarca 2013]. Methods differ in runtime and in which terms they
  prioritize [Geistlinger 2020].
* `BULK-ENR-005` **Pathway and transcription-factor activity ("footprints")** with `decoupler` [Badia-i-Mompel 2022]:
  * pathways with PROGENy, which infers activity from downstream perturbation-response genes rather than pathway
    members [Schubert 2018];
  * transcription factors with CollecTRI regulons, which outperformed other resources [Müller-Dott 2023]; curated
    interactions perform best [Garcia-Alonso 2019];
  * the univariate linear model (ULM) as default method; the gene-set resource matters more than the method
    [Holland 2020].
* `BULK-ENR-006` **Record the gene-set database and release; for mouse, use mouse collections or one-to-one orthologs.**

## 11. Human and mouse

*Read when:* your data come from mouse or from both human and mouse, you choose a species-specific annotation, or you
compare results across species through orthologs.

* `BULK-SPEC-001` **Species-specific annotation; human and mouse IDs MUST NOT be mixed.**
* `BULK-SPEC-002` **Cross-species comparisons use one-to-one orthologs from a stated release; genes without them are
  reported separately.**

## 12. What to report

*Read when:* you write the methods, results or supplementary tables of a bulk RNA-seq analysis, or check that its
quantification, QC, model, DE and enrichment steps can be reproduced from the report.

In addition to `STATISTICS_GUIDELINES.md` §12:

1. `BULK-REP-001` **Reference and pipeline:** Genome build, annotation release, pipeline and tool versions, Salmon
   options.
2. `BULK-REP-002` **QC:** Per-sample QC table, sex and identity check results.
3. `BULK-REP-003` **Counts and model:** tximport mode, filtering rule, normalization, design formula, contrasts, known
   and hidden factors with the method and number.
4. `BULK-REP-004` **Differential expression:** DE tool, test, threshold test, shrinkage.
5. `BULK-REP-005` **Enrichment:** Enrichment and activity methods, ranking statistic or background, resources and
   releases.

## 13. Implementation

*Read when:* you pick the Python package or R script for a bulk RNA-seq step: quantification, QC aggregation,
transcript-to-gene summarization, DE, hidden factors, length bias, transcript analyses, enrichment or activity
inference.

| Task | Python | R reference (via script) |
|---|---|---|
| FASTQ to counts | `nf-core/rnaseq` (Nextflow) | — |
| QC aggregation | MultiQC | — |
| Transcript-to-gene | — | `tximport` |
| Differential expression, VST | `pydeseq2` | DESeq2, edgeR, limma |
| Known/hidden factors | — | `sva`, `RUVSeq`, `ruv`, qSVA (`qsvaR`) |
| Length bias | — | `cqn`, `EDASeq` |
| Transcript expression and usage | — | `fishpond` (swish), edgeR (`catchSalmon`), DRIMSeq, DEXSeq, stageR |
| GSEA / ORA (over-representation analysis) | `gseapy` | `fgsea`, `goseq`, `limma::camera` |
| Pathway and transcription factor (TF) activity | `decoupler` (PROGENy, CollecTRI) | `decoupleR` |
