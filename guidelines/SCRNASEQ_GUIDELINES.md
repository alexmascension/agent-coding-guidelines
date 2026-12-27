# Single-cell and single-nucleus RNA-seq guidelines

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 6.2.1 (2026-12-27)
>
> Key words **MUST**, **SHOULD**, **MAY** follow RFC 2119. Bracketed keys such as `[Heumos 2023]` point to
> `OMICS_REFERENCES.md`; keys with a dagger, e.g. `[Squair 2021†]`, point to `STATISTICS_REFERENCES.md`. Each rule is
> followed by ***Why*** (mechanism), ***Trade-off*** (cost) and ***Deviate when*** (situations the rule does not cover;
> after a MUST rule they are outside its scope, not exceptions to it), where they apply.
> A rule without a key word is a default with the force of SHOULD. Rules carry stable identifiers (e.g.
> `SC-DATA-001`); overrides refer to them (`CODING_GUIDELINES.md` §0, rule identifiers).
>
> Each section opens with a *Read when* line that lists the situations that call for it, and each rule opens with a
> bold headline that states what it requires. Use them to decide which sections to read; the full text of a section,
> with its *Why*, *Trade-off* and *Deviate when*, governs.

## 0. How to use this document

*Read when:* you adopt or update this guide, or decide which companion guides and references a single-cell project copies.

* Audience: coding agents and people with introductory statistics.
* Copy with `OMICS_REFERENCES.md`, `STATISTICS_GUIDELINES.md`, `STATISTICS_REFERENCES.md` and
  `RNASEQ_BULK_GUIDELINES.md` (pseudobulk differential expression, DE, follows its §7–8). Sex checks follow `SEX_INFERENCE_GUIDELINES.md`;
  identity and pooled designs follow `SAMPLE_IDENTITY_GUIDELINES.md`.
* Scope: droplet-based scRNA-seq (cells) and snRNA-seq (nuclei), human and mouse, from FASTQ to annotation,
  differential expression, abundance, communication, trajectories, and pathway and transcription-factor activity.
  Multimodal assays (surface proteins, chromatin accessibility, immune repertoires) are out of scope. Long-read
  single-cell and single-nucleus RNA (ONT, PacBio Kinnex) adds `RNASEQ_LONGREAD_GUIDELINES.md` §16 to this guide.
* Ecosystem: scverse (`anndata`, `scanpy`, `scvi-tools`, `pertpy`, `decoupler`, `cellrank`, `liana`) [Virshup 2023;
  Wolf 2018; Gayoso 2022]. R tools are called through scripts (`CODING_GUIDELINES.md` §3, languages). Seurat
  [Hao 2023] is the main R alternative and is not used unless a project requires it. Workflow references:
  [Heumos 2023; Luecken 2019; Amezquita 2019].
* Upstream sources: some rules of version 4.1.0 adapt ideas, rewritten, from the single-cell best-practices book
  (<https://github.com/theislab/single-cell-best-practices>, Theis lab, Apache-2.0, commit `dd6eb86`), which
  accompanies [Heumos 2023], and from panpipes (<https://github.com/DendrouLab/panpipes>, Dendrou lab,
  BSD-3-Clause, commit `81721cf`) [Curion 2024a]. `references/SOURCE_REPOS.toml` records which files were followed.

## 1. Data conventions

*Read when:* you create, load, concatenate or save an AnnData object; choose the layer a step reads or what `.X` holds; add
cell or library metadata; map gene IDs to symbols; write or load a marker dictionary.

### 1.1 Layers, not `.raw`

* `SC-DATA-001` **Store each representation in a named layer**: `layers["counts"]` (raw), `layers["counts_ambient_corrected"]`,
  `layers["spliced"]`, `layers["unspliced"]`, `layers["ambiguous"]`, `layers["log1p_norm"]`. `.X` holds one of them,
  and `adata.uns["X_content"]` states which. `adata.uns["ambient_correction"]` records the method that produced
  `counts_ambient_corrected` (`cellbender`, `soupx`, `decontx`) and its version; doublet detection checks it
  (`SC-QC-012`).
* `SC-DATA-002` **Do not use `adata.raw`.**
  * *Why:* `.raw` is a frozen snapshot whose content differs between workflows (raw counts in some, log-normalized
    values in most), and several scanpy functions read it by default, so the same code can silently operate on
    different data. Named layers make the content explicit.
  * *Deviate when:* a tool requires `.raw`; fill it immediately before the call with a named layer and record which.
* `SC-DATA-003` **Raw counts MUST NOT be overwritten.**
* `SC-DATA-004` **Read the input of each step from the layer this table assigns to it** (project default; deviations go to `PROJECT_CONTEXT.md`):

  | Step | Input layer |
  |---|---|
  | Cell-level QC metrics (§4.2), doublet detection and co-expression review (§4.3) | `counts` |
  | Size factors and normalization (§5), HVG, PCA, clustering, annotation | `counts_ambient_corrected` if it exists, else `counts` |
  | Pseudobulk DE and abundance (§10–11), depth matching, empirical power | `counts_ambient_corrected` if it exists, else `counts`; check key genes on `counts` |
  | RNA velocity (§13) | `spliced`, `unspliced` |

  Recipes resolve the layer with one function; those of normalization and pseudobulk take `layer=None` by default,
  meaning the row of this table, and honour an explicit layer. Count-based DE tools need integer counts: a corrected
  layer with non-integer values (e.g. SoupX `adjustCounts`, whose `roundToInt` is `FALSE` by default) MUST NOT be
  rounded silently. Either round it explicitly and record it in `PROJECT_CONTEXT.md` (SoupX
  `adjustCounts(roundToInt = TRUE)` rounds at random, up with probability equal to the fractional part: set and record
  the seed), or pass `layer="counts"`.
  * *Why:* QC and doublet detectors are defined on observed counts, and SoupX or decontX correction before doublet
    detection leaves more doublets undetected [Meier 2026] (`SC-QC-012`), so with these methods the corrected layer is
    created after doublet removal and the first clustering reads `counts`; ambient correction removes contamination that
    otherwise appears as expression of abundant-type markers in every cell type, including in pseudobulk. Checking
    key genes on uncorrected counts shows whether a result depends on the correction. With the choice in one function,
    a recipe's default cannot drift from this table; rounding changes the data the DE model sees, so it is a recorded
    step.
  * Recipe: `recipes/scrnaseq/layers.py` (`input_layer(adata, step)`: steps `"qc"` and `"doublets"` read `counts`;
    `"normalization"` and `"pseudobulk"` read `counts_ambient_corrected` when it exists, else `counts`; an unknown step
    raises; the choice is logged). Count-based DE recipes reject a non-integer layer with an error that names the layer
    and the two remedies above.

### 1.2 Observation metadata

* `SC-DATA-005` **Record sample, donor, condition and technical variables for every cell.** `adata.obs` MUST contain for every cell: `sample_id` (one capture), `donor_id` (the experimental unit), `condition`,
  and each technical variable (`batch`, `chemistry`, `capture_date`). Names are declared once
  (`CODING_GUIDELINES.md` §6, controlled vocabulary).
* `SC-DATA-011` **Library-level metrics live in `adata.uns["library_qc"]`**: one row per `sample_id` with the metrics of
  `SC-QUANT-006`, their source file and the tool version. Per-cell metrics stay in `obs`; library values are not
  copied into every cell's row. The table is added after the captures are concatenated, because
  `anndata.concat` keeps no `uns` entry by default.
  * *Why:* a cell's QC is read against its library; with both in the same object, a capture that failed at the
    library level cannot pass unnoticed through per-capture cell filters.

### 1.3 Gene identifiers and symbols

* `SC-DATA-006` **Index genes by the stable Ensembl ID without version** (`ENSG00000141510`), and store the versioned ID
  (`ENSG00000141510.18`) in `var["gene_id_version"]` and the symbol in `var["gene_symbol"]`, both from the same
  annotation release.
  * *Why:* symbols change between releases and are not unique. The stable ID identifies the gene across releases,
    so tables from different projects can be joined; the version records which gene model produced the counts.
* `SC-DATA-007` **Write marker dictionaries in symbols** (what people read and publish), and **resolve them to IDs when loading**
  with one project function that maps through the annotation table and reports:
  * symbols with no ID in this release (aliases or retired names): listed, never dropped silently;
  * symbols with several IDs (e.g. copies in the pseudoautosomal region (PAR), annotation duplicates): resolved by a fixed rule, stated once in
    `PROJECT_CONTEXT.md` (keep all IDs, or keep the most expressed).
* `SC-DATA-008` **Display symbols in plots and tables** through the same mapping; keep the ID in result tables next to the symbol.
* `SC-DATA-009` **Cross-species marker lists use one-to-one orthologs from a stated Ensembl release**; human symbols are not "converted"
  to mouse by changing case.
* `SC-DATA-010` **Recipe: `recipes/common/gene_ids.py`** (annotation table from the GTF, stable IDs, marker dictionary resolution
  with a report of unmatched, case-mismatched and multi-ID symbols).

## 2. Design

*Read when:* you plan a single-cell study or judge what an existing one supports: donors per condition, captures and their
confounding with condition, single-donor data, cells or nuclei, power for differential expression.

* `SC-DES-001` **The experimental unit is the donor or animal, not the cell** [Squair 2021†; Zimmerman 2021a†].
  * *Why:* cells of one donor share genotype, environment and processing; treating them as independent replicates
    makes every donor-level difference look significant. Thousands of cells from three mice are $n = 3$.
* `SC-DES-002` **Plan at least 3, preferably 5 or more, donors per condition.** These are planning minimums for a pseudobulk
  analysis to be possible, not a justification of power or precision; the sample size of a study is justified as in
  `STATISTICS_GUIDELINES.md` §1 (design) and `SC-DES-007`. Cohorts of this size are powered only for large effects
  [Crampton 2026†].
* `SC-DES-003` **Do not confound capture with condition**: multiplex samples (genetic or hashtag demultiplexing,
  `SAMPLE_IDENTITY_GUIDELINES.md` §6) or spread conditions across capture days.
* `SC-DES-004` **From a single-donor study, draw only descriptive conclusions about that donor**:
  * comparisons between conditions within the donor (regions, treatments in vitro) use independent captures or
    dissociations as replicates; they measure technical and sampling variation, not biological variation;
  * pseudobulk per capture MAY be tested, and results are reported as valid for that donor only;
  * p-values from tests that treat cells as replicates are not evidence about donors or conditions in any design.
* `SC-DES-005` **Several samples per donor and several donors**: pseudobulk per sample with the donor in the model, i.e. paired
  design `~ donor + condition` when the condition varies within donors; mixed model or `limma::duplicateCorrelation`
  when it varies between donors; or aggregate to the donor, only when each donor contributes to a single level of
  every compared factor (aggregating samples of different conditions or time points of one donor would remove the
  comparison).
* `SC-DES-006` **Prefer nuclei for frozen and hard-to-dissociate tissue (brain, spinal cord)**: nuclei avoid dissociation
  artefacts; enzymatic dissociation of brain induces ex vivo activation signatures in microglia and other glia
  [Marsh 2022].
  * *Trade-off:* nuclei lose cytoplasmic transcripts and have more ambient RNA.
  * *Deviate when:* fresh tissue with a validated cold dissociation protocol with transcription and translation
    inhibitors [Marsh 2022].
* `SC-DES-007` **Justify the number of donors against the smallest effect of interest and the expression of the genes
  of interest**, as `STATISTICS_GUIDELINES.md` §1 requires (`STAT-DES-005`, `STAT-DES-012`):
  1. state the smallest log fold change of interest and the genes or gene classes the question is about;
  2. estimate power with a simulation tool whose parameters come from a large external dataset of the same tissue and
     cell type rather than from a small pilot (scPower [Schmid 2021†], hierarchicell [Zimmerman 2021b†], powsimR
     [Vieth 2017†]), or read it from empirical benchmarks [Crampton 2026†];
  3. when donors are limited, raise the cells per donor of the cell type of interest (sorting or enrichment of rare
     types) before raising the depth per cell, and plan the budget in UMIs per donor of that cell type.
  * *Why:* in an empirical benchmark on more than a thousand human brain donors, large effects were detected with small
    cohorts, but small effects, in the range most studies report, stayed under-detected even with hundreds of donors.
    Detection depended mainly on the effect size, the number of donors and the expression of the gene, and fewer cells
    per donor cost more detections than lower depth per cell [Crampton 2026†], as power models also predict
    [Schmid 2021†]. With cell-level tests, more cells add false discoveries; with pseudobulk, they improve each donor's
    estimate but do not add replicates [Squair 2021†].
  * *Trade-off:* the benchmark covers one contrast (sex), three cell types of one tissue and one cohort, and its
    authors consider it optimistic because its reference set is itself incomplete; use it for orders of magnitude, not
    thresholds, and read its recall and precision as `STATISTICS_GUIDELINES.md` `STAT-RES-008` describes (neither is a
    guaranteed bound).
  * *Note:* one preprint (2026).
  * Recipe: `recipes/scrnaseq/empirical_power.py` (recall and precision per effect-size bin over a grid of donors and
    cells per donor, against a held-out reference, for a project with a large dataset of its own); every design is a
    full DE run.

## 3. Quantification

*Read when:* you run or configure STARsolo, `nf-core/scrnaseq`, alevin-fry or kallisto; read library metrics (FastQC, MultiQC,
`Summary.csv`); archive droplet alignments; or a gene of interest shows no counts.

* `SC-QUANT-001` **Default: STARsolo** [Kaminow 2021] **through `nf-core/scrnaseq` (`--aligner star`)** [Ewels 2020],
  pinned to a release, gene-level counts with one gene feature plus `Velocyto` per run: `Gene` for cells;
  `GeneFull_Ex50pAS` for nuclei and for cells when intronic reads are counted (add `SJ` if splice junctions are needed;
  STAR ≥ 2.7.10a).
  * `Gene` (exonic reads) is the main matrix for cells; `GeneFull_Ex50pAS` (exons and introns, exonic overlap
    prioritized) is the main matrix for nuclei, where most reads are unspliced, and for cells when intronic reads are
    counted; `Velocyto` gives spliced, unspliced and ambiguous counts, stored as `layers["spliced"]`,
    `layers["unspliced"]`, `layers["ambiguous"]`.
  * In `nf-core/scrnaseq` 4.2.0 (levels of `CODING_GUIDELINES.md`, `CODE-PIPE-002`): for cells,
    `--star_feature 'Gene Velocyto'` (level 1). For nuclei, the pipeline schema does not accept `GeneFull_Ex50pAS` and
    the STARsolo module writes `--soloFeatures` itself, so the value cannot go in `ext.args`: add
    `GeneFull_Ex50pAS Velocyto` to the values of `star_feature` in a pinned fork (level 4), propose it upstream, and
    record it with the return condition of `CODE-PIPE-004`. Do not disable the pipeline's parameter validation instead.
  * *Why `GeneFull_Ex50pAS` rather than `GeneFull`:* `GeneFull` assigns a read to every gene whose locus (exons or
    introns) it overlaps, so a read from a gene nested inside an intron of another gene on the same strand is
    ambiguous and discarded. Genes nested in long introns then lose all or most of their counts; this is frequent in
    compact genomes (Drosophila) and in long neuronal genes of mammals. `GeneFull_Ex50pAS` assigns a read to the gene
    in which more than 50% of it is exonic, so the nested gene keeps its exonic and 3' UTR reads; reads in exons
    shared by both genes remain ambiguous, and reads entirely exonic in the antisense direction are not counted
    (STARsolo documentation). It is the option the STARsolo author recommends to approach Cell Ranger with introns,
    and the one used for single-nucleus data by the Broad/HCA Optimus pipeline.
  * *Why one gene feature per run:* the pipeline collects the matrices of `Solo.out/Gene*/raw` and `filtered`; two
    gene features in one run would send two matrices to a step that reads one.
  * *Trade-off:* counts differ from `GeneFull` for overlapping genes; matrices from the two options are not
    interchangeable within a project.
  * *Deviate when:* `GeneFull` MAY be computed in a separate run (`--star_feature GeneFull`) and added as a further
    layer (e.g. `layers["counts_genefull"]`) to compare with earlier analyses; it is not the input of downstream steps.
  * To match Cell Ranger 4 or later, add `--clipAdapterType CellRanger4 --outFilterScoreMin 30
    --soloCBmatchWLtype 1MM_multi_Nbase_pseudocounts --soloUMIfiltering MultiGeneUMI_CR --soloUMIdedup 1MM_CR`
    (STARsolo documentation) to the `ext.args` of the STARsolo process (level 2). A `withName` block replaces the
    pipeline's `ext.args`, it does not extend it: start from the pipeline's value (`CODE-PIPE-003`).
  * Keep the unique-gene matrix as the main one. Multi-gene reads (overlapping genes, paralog families) MAY be
    recovered with `--soloMultiMappers EM` as an additional matrix, for questions about those gene classes.
  * Cell calling: `--soloCellFilter EmptyDrops_CR` (EmptyDrops in the Cell Ranger flavour [Lun 2019]) in `ext.args`,
    with no `expected_cells` in the samplesheet (the module then adds its own `--soloCellFilter`), combined with
    CellBender as described in §4.1.
  * *Why STARsolo:* it reproduces Cell Ranger results, is faster, was more accurate than pseudoalignment tools on
    realistic simulations, and handles multi-gene reads [Kaminow 2021]; in an independent comparison STARsolo, Cell
    Ranger and alevin-fry gave similar, reliable gene sets [Brüning 2022]. It also produces genome BAMs, needed for
    genotype checks (`SAMPLE_IDENTITY_GUIDELINES.md` §4).
  * *Why gene level:* in 3' or 5' tag protocols, reads concentrate at one transcript end, so most isoforms cannot be
    distinguished, and isoform analysis at single-cell resolution remains an open question [Arzalluz-Luque 2018].
  * *Why spliced/unspliced layers:* they give the nuclear fraction per cell for quality control (QC; §4.1) and RNA velocity without
    re-quantification (§13).
  * *Trade-off:* spliced/unspliced estimates differ between tools and feature definitions, and the differences change
    velocity results [Soneson 2021]; the STARsolo documentation also notes that `Velocyto` quantification is under
    active development. Fix one STAR version per project.
  * *Deviate when:* alevin-fry/simpleaf [He 2022] or kallisto|bustools in `nac` mode [Melsted 2021; Sullivan 2024] are
    acceptable alternatives when no BAM is needed; both run inside the same pipeline (`--aligner simpleaf`,
    `--aligner kallisto`).
* `SC-QUANT-002` **Isoform-level questions** need full-length (e.g. Smart-seq) or long-read protocols [Lebrigand 2020], or analysis of
  transcript compatibility counts [Ntranos 2019]; long-read cells and nuclei follow `RNASEQ_LONGREAD_GUIDELINES.md` §16. For full-length per-cell isoform quantification, use Salmon rather
  than alevin. Full-length isoforms are not quantified from 3' tag data; poly(A)-site usage (alternative
  polyadenylation, APA) can be studied from it with dedicated methods, e.g. scAPAtrap [Wu 2020], ten of which were
  benchmarked in [Bi 2026].
* `SC-QUANT-003` **Record STAR version, all `--solo*` parameters, chemistry and whitelist, reference genome and annotation
  release.**
* `SC-QUANT-006` **Check every library before its cells enter QC.**
  1. FastQC on the barcode read and on the cDNA read, aggregated with MultiQC together with the STAR logs
     (`RNASEQ_BULK_GUIDELINES.md`, `BULK-RQC-001`).
  2. From STARsolo, `Solo.out/<feature>/Summary.csv` of the main feature and `Solo.out/Barcodes.stats`: number of
     reads, fraction with a valid barcode, Q30 of the barcode and UMI bases and of the cDNA read, sequencing
     saturation, fraction mapped to the genome and to the feature, estimated cells, fraction of unique reads in
     called cells, and median UMIs and genes per cell.
  3. Compare the libraries of the project with each other and with the number of cells loaded. Investigate a
     library that departs from the others before using it, for example: few valid barcodes (wrong chemistry or
     whitelist), a low fraction of reads in cells (much ambient RNA, or cell calling failed), low saturation
     (undersequenced), many more or fewer cells than loaded.
  4. Store the metrics in `adata.uns["library_qc"]` (§1.2) and keep the MultiQC report with the run outputs.
  * *Why:* cell-level thresholds are relative to each capture (`SC-QC-003`), so a failed library still yields
    cells that pass them; only the library metrics show the failure.
  * *Deviate when:* public data without FASTQs or STARsolo output: record which metrics are unavailable.
* `SC-QUANT-007` **Recipe: `recipes/scrnaseq/library_qc.py`** (reads `Summary.csv` and `Barcodes.stats` of each sample into one table,
  flags libraries that depart from the others, stores the table in `uns["library_qc"]`).
* `SC-QUANT-004` **Check the annotation of a gene of interest before concluding it is not expressed.** Default references
  can miss reads from genes with incomplete 3' annotation; optimized references recover them [Pool 2023].
* `SC-QUANT-005` **Archived droplet alignments (`HPC_GUIDELINES.md` §2, `HPC-FLOW-006`) SHOULD keep the corrected barcodes and MAY drop
  the raw ones.** Keep `CB`, `UB`, `GX`, `GN`, `NH`, `HI`, `nM`, `AS` and `sM`. The raw barcode-read sequence and
  qualities (`sS`, `sQ`) and the uncorrected cell barcode and UMI (`CR`, `UR`) MAY be removed (`samtools view -x`) when
  the FASTQs stay retrievable from a public or archived source.
  * *Why:* matrices, pool demultiplexing (cellsnp-lite and vireo, per-cluster fingerprints) and per-cell reads in
    regions use the corrected `CB`/`UB`; the four raw tags take about 45 % of the CRAM (snRNA-seq library of 135 M
    reads: 3.63 → 1.99 GB).
  * *Trade-off:* barcode and UMI correction cannot be redone from the CRAM (another whitelist or correction mode needs
    the FASTQs).
  * *Deviate when:* the FASTQs will not remain available: keep the raw tags.

## 4. Quality control

*Read when:* you go from a count matrix to filtered cells: `nf-core/scdownstream`, cell calling, CellBender or other ambient
correction, QC metrics and thresholds, mitochondrial, ribosomal or haemoglobin fractions, doublets, pooled captures.

All QC is done **per capture**, before merging or integration. Record, per capture, the number of barcodes removed at
each step.

Order of the steps (`SC-QC-012`). With CellBender (the default, `SC-QC-001`): CellBender on the raw matrix (cell
calling and correction); cell-level QC metrics (§4.2) and doublet detection (§4.3) on `counts`; the first clustering of
the doublet review and everything downstream on `counts_ambient_corrected` (`SC-DATA-004`). With SoupX or decontX: cell
calling (§4.1), §4.2 and the whole of §4.3, first clustering included, on `counts`; then the correction, applied to the
cells that remain, and its layer from normalization (§5) onwards.

* `SC-QC-016` **From matrix to clustered object, run `nf-core/scdownstream`** (<https://github.com/nf-core/scdownstream>), which
  builds on panpipes [Curion 2024a], scFlow, scRAFIKI and YASCP; until its first release, pinned to a commit of `dev`
  whose tests pass (`CODING_GUIDELINES.md`, `CODE-PIPE-001`). Baseline parameters and the known differences from this
  guide are in §16. Steps it does not implement, or implements differently from §4–8, run at level 3 of `CODE-PIPE-002`
  with the recipes of §16, in two passes:
  1. first pass in which no filter removes cells, through the first clustering: doublets kept
     (`doublet_removal: false`) and every cell filter at the value that disables it (§16, first pass); then check
     that each capture keeps every barcode that left cell calling, and record any barcode lost with the step that
     removed it;
  2. review with the recipes: what each filter removes per cluster (`SC-QC-015`), doublet clusters (`SC-QC-010`),
     nuclear fraction (`SC-QC-002`), mitochondrial fraction on the logit scale with a floor (`SC-QC-003`), Gaussian
     mixture QC for bimodal captures (`SC-QC-017`), Scrublet threshold per capture (`SC-QC-013`);
  3. second pass on the cells kept, with the filters disabled as in the first pass, through integration and
     clustering; then principal components and clustering stability (§6, §8) on its output.

  Convert the pipeline's object to the conventions of §1 at the boundary (`CODE-EXT-005`).
  * *Why:* the pipeline brings tested, containerized implementations of most of §4–8 (CellBender, scDblFinder and
    Scrublet, scran, Harmony and scVI, scib-metrics, Leiden) in one versioned run; the review steps of this guide are
    the ones it lacks, and running them between two passes keeps the rest inside the pipeline. A filter left active in
    the first pass removes cells before the review can see them (`SC-QC-015`).
  * *Trade-off:* two passes cost a second integration; the first is cheap if run without scVI.

### 4.1 Cell calling and ambient RNA

* `SC-QC-001` **CellBender is the default** for ambient RNA removal and cell calling on the raw (unfiltered) STARsolo matrix
  [Fleming 2023]. Keep barcodes with cell probability above 0.5, store the corrected counts in
  `layers["counts_ambient_corrected"]`, and compare the calls with STARsolo `EmptyDrops_CR`; record barcodes called by
  only one of the two.
  * *Why:* it models ambient RNA and cell-containing droplets jointly. Ambient transcripts make every cell appear to
    express markers of abundant types (e.g. neuronal transcripts in glia in nuclei data). Of the three ambient methods
    compared in [Meier 2026], it is the only one that models doublets, and the only one recommended before doublet
    detection (`SC-QC-012`). In a benchmark of seven decontamination tools, CellBender among them, no tool led on every
    criterion (accuracy of the contamination estimate, robustness to contamination level, cell number and depth,
    resolution of closely related subtypes), and the authors advise choosing by goal and data [Nie 2026]; this
    default rests on the joint cell calling and on the order of steps (`SC-QC-012`), not on a ranking of correction
    accuracy.
  * *Trade-off:* needs a GPU to be practical; between closely related subtypes it reduced contamination only modestly,
    as did the other tools [Nie 2026].
  * *Deviate when:* without a GPU, SoupX (R) [Young 2020]; without the raw (unfiltered) matrix, e.g. public data
    shared as filtered matrices, decontX (R) [Yang 2020], the only one of the three methods compared in
    [Meier 2026] that needs no empty droplets. Both run after doublet removal (`SC-QC-012`). For statistical cell
    calling alone, EmptyDrops (R) [Lun 2019] or dropkick (Python) [Heiser 2021].
* `SC-QC-002` **Nuclear fraction** per barcode is `unspliced / (spliced + unspliced)` from the STARsolo `Velocyto` layers.
  * *Why:* in scRNA-seq, barcodes with very low nuclear fraction are often cytoplasmic fragments without a nucleus,
    frequent even in reference atlases [Montserrat-Ayuso 2024]; damaged cells and empty droplets have characteristic
    nuclear fractions [Muskovic 2021]. In nuclei data, a low nuclear fraction indicates cytoplasmic contamination.

### 4.2 Cell-level filters

* `SC-QC-003` **Thresholds are adaptive and per capture**: remove cells more than 3–5 scaled median absolute deviations from the
  capture median in log total counts and log genes detected (both tails), and in the mitochondrial fraction as
  below, plus the nuclear-fraction filter above. The scaled MAD is
  $1.4826 \times \text{median}(|x - \text{median}(x)|)$, which estimates the SD for normal data; 5 scaled MADs equal
  7.41 unscaled MADs. State which convention is used.
  * **Mitochondrial fraction: upper tail only, on the logit scale, and above a floor.** Check that every fraction $f$
    is in $[0, 1]$ (a percentage, or any value outside that range, is an input error, not a value to clip); compute
    the MADs on $\text{logit}(\text{clip}(f, \epsilon, 1 - \epsilon))$ with a small $\epsilon$ (the recipe uses
    $10^{-4}$), because the logit is undefined at 0 and 1; and flag a cell only when it is beyond the MAD threshold
    *and* above a fixed floor that the project states for its tissue and assay. pipeComp's filters flag
    the mitochondrial fraction at more than 2.5 or 3 MADs *and* more than 8% [Germain 2020]; the logit scale is the
    single-cell best-practices book's choice. A low mitochondrial fraction does not mark a bad cell.
  * *Why the logit scale:* the fraction is bounded and skewed, so MADs on the raw scale put the upper threshold too
    close to the median when most cells have little mitochondrial RNA. *Why the floor:* in a capture of healthy
    cells with uniformly low fractions, a few MADs above the median is still a healthy cell.
  * **Fraction of counts in the 20 most expressed genes**, both tails: a dominant handful of transcripts marks
    degraded cells or over-amplification [Germain 2020]. It is recorded and flagged like the other metrics.
  * Values that cannot be evaluated (non-finite metrics) are flagged, not passed.
  * **Minimum MAD for fraction metrics** (mitochondrial, top-20 genes, nuclear fraction): when the scaled MAD is below
    1.5 percentage points (0.015 as a proportion), use that minimum and record that it was applied, per capture and
    metric. For the mitochondrial fraction, measured on the logit scale, the upper threshold is at least the median
    fraction plus `n` × 1.5 points; the floor of the AND rule still applies. A scaled MAD of 0 in log total counts or
    log genes is not evaluated: inspect the capture.
    * *Why:* with a MAD of 0 the threshold sits on the median, so every cell above it is flagged (in nuclei, any
      nucleus with one mitochondrial read); the minimum keeps the filter active and limited to cells clearly beyond
      the bulk.
    * *Trade-off:* a default not derived from the data; a project MAY change it under *Overrides*.
  * Targeted panels (imaging, `SPATIAL_GUIDELINES.md`) may contain no mitochondrial genes and no intronic signal; the
    mitochondrial and nuclear-fraction filters then do not apply.
  * *Why:* depth and quality differ between captures; one fixed threshold removes good cells in one capture and keeps
    bad cells in another.
  * *Trade-off:* MAD (median absolute deviation) filters assume most cells are good; inspect distributions when a capture is mostly poor.
    They also assume one population per capture: when log total counts or log genes detected is bimodal within a
    capture, use `SC-QC-017`.
* `SC-QC-017` **In a bimodal capture, thresholds MAY come from a per-capture Gaussian mixture.** When log total counts or
  log genes detected is bimodal within a capture, the count and gene thresholds of `SC-QC-003` MAY come from a
  per-capture Gaussian mixture instead of the median and MAD. Bimodality arises when cell
  types with very different RNA content share a capture, e.g. neuronal and glial nuclei in brain snRNA-seq, in
  proportions that follow the tissue composition of each sample. The median then falls between the modes: the lower
  MAD limit lies below every cell and the upper one inside the mode of the larger cells, so the filter removes part of
  a cell type rather than poor cells. Procedure, per capture:
  1. Fit a Gaussian mixture with full covariance to (log1p total counts, log1p genes detected) for one to three
     components, with a fixed seed and several initializations (e.g. `sklearn.mixture.GaussianMixture`, `n_init=5`).
  2. Choose the number of components by the integrated completed likelihood, ICL = BIC + 2 × the entropy of the
     posterior assignments [Biernacki 2000†], not by BIC: with thousands of cells per capture, BIC adds a component for
     any departure from normality of one mode (skew, or truncation by an upstream filter) and splits it into
     overlapping components.
  3. Decide which components are populations: not a component whose weight is below a minimum (default 5%), nor one
     whose spread (the geometric mean of its SDs) is more than twice that of the heaviest component. Such a component
     models outlying cells, and its cells are measured against the nearest population component.
  4. Flag a cell when its squared Mahalanobis distance to its own population component (or the nearest one) exceeds
     $k^2$, with $k$ in SD units (comparable to the 3–5 MADs of `SC-QC-003`; report the equivalent $\chi^2$ quantile
     with as many degrees of freedom as metrics), **and** it lies in an outer tail: below the mean log genes of the
     lowest population component, or above that of the highest. Cells between the modes are never flagged.
  5. Remove the lower tail (low-quality cells). Flag the upper tail and review it with the doublets (`SC-QC-010`)
     before removing it.
  6. Report per capture the number of components, their weights and means, which are populations, and the cells
     flagged in each tail; plot
     the per-capture histogram of log genes detected coloured by component, with the flagged cells overlaid. The
     mitochondrial and nuclear-fraction filters of `SC-QC-003` still apply.
  * *Why:* a mixture models several populations per capture where the median and MAD assume one; SampleQC fits a
    Gaussian mixture across samples for this reason [Macnair 2023], and QC metrics differ between cell types
    [Subramanian 2022]. The outer-tail condition is needed because the distance to the assigned component is
    two-sided: without it, the cells in the valley between two modes, which the mixture as a whole explains well, are
    flagged. The upper tail of the highest component is where multiplets of the largest cells fall, and removing it
    before the doublet review can remove a population under study. The population condition is needed because the
    mixture can spend a component on the low-quality cells themselves: a light, tight one on a cluster of them, or a
    broad one over them and the cells of the valley. That component becomes the lowest, no cell lies below its mean,
    and none is flagged. In simulated captures of glial and neuronal nuclei with 60 low-quality cells, a third
    component took them in every case tested and none was flagged; with the condition, 38 to 60 were flagged and no
    cell of the two populations (`recipes/tests/test_scrnaseq_mixture_qc.py`).
  * *Trade-off:* the components are not cell types (they overlap where types have similar RNA content), so the
    mixture does not replace the per-population check of `SC-QC-015`. On matrices filtered upstream (a minimum of
    counts or genes, e.g. public filtered matrices) the lower tail is truncated: a Gaussian component overestimates it
    and flagged cells accumulate at the filter floor. A real population lighter than the minimum weight, or broader
    than twice the heaviest, is treated as outlying cells: in an outer position its cells are flagged, so audit what
    the lower tail removes per cluster (`SC-QC-015`) when a minor real population is suspected, before finalizing
    removal. With a third population between the two modes, the mixture can merge it with
    another and flag fewer low-quality cells (as few as 2 of 60 in the simulations above). $k$, the component grid,
    the minimum weight, the spread ratio and the seed are project parameters, recorded with the run.
  * Recipe: `mixture_outlier_flags` and `plot_mixture_qc` in `recipes/scrnaseq/qc.py`.
  * *Deviate when:* thresholds per cell type are needed: MAD per coarse cluster, as in ddqc [Subramanian 2022], or
    SampleQC across samples [Macnair 2023]. When ICL selects one component, the rule reduces to a Mahalanobis threshold
    on both tails of that component, like `SC-QC-003` in two dimensions.
* `SC-QC-015` **Check what the filters remove from each population before removing it.** After the first clustering (§4.3),
  tabulate per cluster the fraction of cells flagged by each metric. When one cluster loses a much larger fraction
  than the others, inspect it (lineage markers against signs of damage) and record whether its cells are removed.
  * *Why:* QC metrics differ between cell types (large or metabolically active cells have more counts or more
    mitochondrial RNA), so thresholds computed on the whole capture remove more cells from such populations.
    Stringent filtering raised clustering accuracy only up to a point, and applied within clusters it removed almost
    no cells, which suggests that what it removed globally were extreme subpopulations rather than damaged cells
    [Germain 2020].
* `SC-QC-004` **Mitochondrial genes are identified by chromosome** (`MT` in Ensembl, `chrM` in UCSC) from the GTF (gene transfer format) of the reference
  used, not by symbol prefix.
  * *Why:* with Ensembl IDs as index, prefixes depend on a symbol column that may be incomplete; a regex without the
    hyphen (`^MT`) also matches nuclear genes such as *MTOR* or *MTHFR*; capitalization differs between species.
* `SC-QC-005` **Mitochondrial thresholds depend on species, tissue and assay**: the common 5% cut-off is often unsuitable for
  human tissues [Osorio 2020]; model-based alternatives exist [Hippen 2021]. In nuclei, mitochondrial reads should be
  near zero.
* `SC-QC-006` **Define ribosomal and haemoglobin genes by explicit lists of stable Ensembl IDs**, since they have no
  dedicated chromosome. **Default lists ship with the recipes** (`recipes/common/data/gene_groups/`, human and mouse):
  cytoplasmic ribosomal proteins of the RPL and RPS families, without mitochondrial ribosomal proteins (MRPL, MRPS) or
  the RPS6K kinases; haemoglobin subunits, without HBEGF or HBS1L; each list with its source and annotation release. A
  project MAY replace them under *Overrides*. A group with no gene in the matrix is reported as not evaluated, never as
  a fraction of 0; genes of the list absent from the matrix are listed. **Their fractions are diagnostics, not
  filters**: a high haemoglobin fraction points to red blood cell contamination (or to erythroid cells, in blood and
  bone marrow), and the ribosomal fraction varies with cell state and helps explain what separates clusters. Cells are
  removed on them only for a recorded reason.
  * *Why lists, not prefixes:* prefixes on symbols also match unrelated genes (RPS6KA1, HBEGF), and with Ensembl IDs
    as index (`SC-DATA-006`) a prefix on `var_names` matches nothing and gives 0 for every cell, with no warning.
* `SC-QC-007` **MUST NOT filter cells by the expression of markers of the hypothesis being tested.**

* `SC-QC-008` **Recipe for §4.1–4.2: `recipes/scrnaseq/qc.py`** (gene groups from the GTF chromosome, nuclear fraction, per-capture
  MAD flags with the thresholds used per capture, Gaussian mixture flags for bimodal captures `SC-QC-017`,
  mitochondrial fraction on the logit scale with an optional floor, top-20-gene fraction, flagged fraction per cluster).

### 4.3 Doublets

* `SC-QC-009` **Detect doublets per capture, before integration, with two methods: Scrublet (`scanpy.pp.scrublet`)
  [Wolock 2019] and scDblFinder (R, through a script)** [Germain 2021]. A third detector MAY be added in large captures:
  DoubletDetection [Gayoso 2025] or Solo (`scvi-tools`) [Bernstein 2020]. Store every score and call, the number of
  detectors that evaluated and that called each cell (`doublet_n_evaluated`, `doublet_n_calls`), and derive
  `doublet_consensus` (every evaluated detector calls it, at least two evaluated) and `doublet_any` (at least one).
  * *Why two methods:* single methods are unstable across datasets, and combining methods improves accuracy and
    stability [Xiong 2022; Neavin 2024]. On in silico pools with known doublets (2–128 donors), scDblFinder, Scrublet
    and scds (R) were among the best detectors, while DoubletFinder (R) and DoubletDecon (R) had the lowest MCC and
    flagged more singlets as doublets [Neavin 2024]; an earlier benchmark had ranked DoubletFinder first [Xi 2021].
    scDblFinder also detected the most true doublets in most datasets of [Meier 2026]. DoubletDetection performed
    poorly in the smallest pools (about 1,500 droplets) and among the best from about 13,000 droplets, and Solo also
    improved with pool size [Neavin 2024].
  * *Trade-off:* scDblFinder needs R; it runs through a script with a file interface (`CODING_GUIDELINES.md` §3,
    languages).
  * *Deviate when:* without R, Scrublet with DoubletDetection or Solo; both performed poorly in small pools
    [Neavin 2024].
* `SC-QC-013` **Check the Scrublet threshold of every capture.** scanpy places it at the minimum between the two modes of
  the histogram of simulated-doublet scores, and the fraction of cells called changes markedly with its position.
  Inspect the histogram per capture; when it is not bimodal or the threshold does not separate the modes, set the
  threshold by hand and record it, or report Scrublet as not evaluated for that capture. When no automatic threshold is
  found, scanpy logs a warning and calls no doublet: this MUST NOT be read as a capture without doublets.
  * *Why:* the scanpy documentation recommends checking the threshold on that histogram; [Neavin 2024] set it by hand
    when it did not fall between the modes of a bimodal distribution; with automatic thresholds, Scrublet called none
    or very few doublets after SoupX or decontX in several datasets [Meier 2026].
  * *Trade-off:* a manual threshold is a judgement per capture; record the value and keep the histogram.
* `SC-QC-012` **Doublets are detected on counts without ambient correction** (`layers["counts"]`, `SC-DATA-004`). Counts
  corrected with SoupX [Young 2020] or decontX [Yang 2020] MUST NOT be the input of the detectors (`SC-QC-009`) or of
  the doublet review (`SC-QC-010`). With these two methods the whole procedure of `SC-QC-010`, first clustering
  included, runs on `counts`, and the correction is applied to the cells that remain. The method behind
  `counts_ambient_corrected` is read from `adata.uns["ambient_correction"]` (`SC-DATA-001`).
  * *Why:* in three multiplexed datasets (tumour cells, lavage cells, cortex nuclei), uncorrected counts matched or
    exceeded SoupX- and decontX-corrected counts in the fraction of true doublets detected, for each of six detectors in
    each dataset. Scrublet was the most affected: after decontX without empty droplets it found at most 1% of true
    doublets in all three datasets, and none after SoupX in one of them, so `doublet_consensus` would remove almost
    nothing. With known doublets (engineered from 10x Flex data, scDblFinder), 58% stayed undetected after decontX
    against 22% without correction. Both methods removed more counts from the doublets they hid: decontX models each
    droplet as one cell type plus contamination from the others, and the doublets it hid were mostly of two types with
    very unequal RNA contributions; SoupX scales the removal with the droplet's total counts, which are larger in
    doublets. In a tonsil dataset, a cluster of B–T doublets disappeared after decontX: CD3E fell and 98% of its cells
    joined B-cell clusters [Meier 2026].
  * *Trade-off:* uncorrected counts carry ambient transcripts, which add markers of abundant types to every cell; the
    recipe counts a lineage in a cell only when its markers reach a fraction of that lineage's level in its home
    cluster (`SC-QC-011`).
  * *Deviate when:* with CellBender, which runs first because it also calls cells (`SC-QC-001`), its
    `counts_ambient_corrected` MAY be the input, recorded in `PROJECT_CONTEXT.md`; the authors report that it mostly
    matched or improved on uncorrected counts. `counts` stays the default because, for Scrublet, scDblFinder and
    DoubletDetection, uncorrected counts gave an equal or higher Matthews correlation coefficient (MCC) than
    CellBender-corrected counts in seven of the nine detector–dataset pairs [Meier 2026].
  * *Note:* one preprint (2026). Ground truth comes from between-sample doublets and from engineered Flex doublets;
    tools ran at default parameters; in the nuclei dataset every detector performed poorly, corrected or not. The
    authors expect, without testing it, that removing doublets before SoupX or decontX also improves the correction.
* `SC-QC-014` **Pooled captures** (`SAMPLE_IDENTITY_GUIDELINES.md` §6): remove the doublets called by genotype
  demultiplexing (`ID-POOL-001`) in addition to those removed by `SC-QC-010`, and store them as `doublet_genotype`.
  Transcriptional detection (`SC-QC-009`) is still run: demultiplexers detect almost none of the doublets formed by two
  cells of one donor, which are a large share of all doublets when few donors are pooled [Neavin 2024].
  * *Deviate when:* more than 20 donors per capture in roughly equal proportions; demultiplexing alone MAY then be
    used [Neavin 2024]. Under random pairing, the expected share of doublets formed by two cells of one donor is the
    sum of the squared donor fractions, $\sum_i p_i^2$ ($1/D$ for $D$ equal donors), so a pool dominated by a few
    donors keeps many such doublets however many donors it has.
  * *Note:* giving the genotype doublets to scDblFinder as known doublets did not improve it [Neavin 2024].
* `SC-QC-010` **Flag first, remove later**:
  1. Keep all cells through a first clustering (on `counts` with SoupX or decontX, `SC-QC-012`).
  2. Remove cells with `doublet_consensus`.
  3. Remove clusters enriched in `doublet_any` that co-express markers of two lineages, measured on `counts`
     (`SC-QC-012`); review borderline clusters manually.
  4. Run the final clustering and all downstream analyses without doublets: doublets MUST be removed before final
     clustering, DE and abundance analysis, because they create spurious intermediate populations [Xi 2021].
  * *Why:* removing true singlets of rare types costs more than leaving isolated doublets, which the cluster-level
    evidence captures.
  * *Note:* this is a precision-first default. [Neavin 2024] compared, for every combination of detectors, calling a
    droplet a singlet when more than half of the methods do (for two methods: removing `doublet_any`) or when at least
    half do (for two methods: removing `doublet_consensus`); its recommended combinations use the first rule. Detectors
    were also biased against rare and proliferating cell types [Neavin 2024], the cost this default avoids.

* `SC-QC-011` **Recipe: `recipes/scrnaseq/doublets.py`** (Scrublet, scDblFinder through `recipes/scrnaseq/scdblfinder.R` and
  optionally DoubletDetection, per capture; Scrublet thresholds per capture, manual when given, automatic failures
  reported; consensus and union calls; per-cluster review table with an enrichment test and a lineage co-expression
  level; genotype doublets added to the removal mask; the input layer is checked against `uns["ambient_correction"]`).

## 5. Normalization and feature selection

*Read when:* you compute size factors, normalize or log-transform counts, or select highly variable genes.

* `SC-NORM-001` **Size factors from pooling (scran deconvolution) followed by `log1p`** [Lun 2016]; alternative:
  `scanpy.pp.normalize_total(target_sum=None)` (median total counts) followed by `log1p`.
  * In Python, pooled factors come from `scranPY` (`scranPY.compute_sum_factors`, a port of
    `scran::computeSumFactors`) [Fortmann 2023], installed from GitHub pinned to a commit. It is not the Bioconductor
    `scranpy` package (libscran bindings, which has no pooled size factors); the two share a distribution name and
    cannot be installed together. `scranPY` needs a dense matrix; when it does not fit in memory, use R scran through
    the recipe script. Pass clusters (e.g. a first Leiden clustering) so pools contain similar cells.
  * Recipe: `recipes/scrnaseq/normalization.py` (scranPY, R scran cross-check, median factors, `log1p`).
  * *Why:* "normalize every cell to 10,000 counts" is itself size-factor normalization with
    $s_i = \text{total}_i / 10^4$. The value 10,000 is arbitrary and changes the effective pseudocount of `log1p`; a
    shifted logarithm performs as well as more complex transformations when the reference total is reasonable
    (mean or median) [Ahlmann-Eltze 2023†]. Pooled size factors are more robust to many zeros and to differences in
    RNA content between cell types [Lun 2016]. Bulk normalization methods applied unchanged to single cells can
    mislead [Vallejos 2017].
  * *Deviate when:* analytic Pearson residuals (`scanpy.experimental.pp`) MAY be used for gene selection and PCA (principal component analysis); they
    outperform other transformations for these tasks [Lause 2021]. Regularized negative binomial residuals
    (sctransform) [Hafemeister 2019] and deviance-based gene selection [Townes 2019] are related alternatives.
* `SC-NORM-002` **Normalized values are for exploration, clustering and visualization**; condition DE MUST use counts, not normalized values (§10; layer as in §1.1).
* `SC-NORM-003` **Select about 2,000 highly variable genes in a batch-aware way** (per batch, then combined). Feature selection affects
  integration and reference mapping, and standard highly variable gene selection is an effective default
  [Zappia 2025; Luecken 2021].

## 6. Principal components

*Read when:* you choose the number of principal components or latent dimensions, or make a UMAP or t-SNE.

1. `SC-PC-001` **Compute enough PCs on the selected genes (default 50).** If the proposal of step 2 plus 5 exceeds the number
   computed, recompute with more components; never truncate the proposal to what was computed.
2. `SC-PC-002` **Propose a number $p$ with two criteria**: the elbow of the explained variance (maximum distance to the chord between
   the first and last point of the curve), and the Gavish–Donoho hard threshold on the singular values
   [Gavish 2014]. If they disagree, take the larger. Gavish–Donoho needs the full singular-value spectrum (with
   unknown noise, its threshold scales with the median singular value); when that spectrum cannot be computed, use
   the elbow alone and record that Gavish–Donoho was not evaluated.
3. `SC-PC-003` **Check robustness over $p \pm 5$**:
   1. Build the neighbour graph and Leiden clusters at the working resolution for $p$ (the reference clustering).
   2. Repeat for every $n$ from $p-5$ to $p+5$ with the same number of neighbours, resolution and seed (use steps of 2
      when one clustering takes more than a few minutes).
   3. Compare each clustering with the reference: adjusted Rand index (ARI) overall, and, for each reference cluster,
      the Jaccard index with its best-matching cluster.
   4. $p$ is robust if ARI ≥ 0.9 for every $n$ and every reference cluster of interest keeps Jaccard ≥ 0.75.
      Otherwise try another $p$ or a lower resolution and repeat; if no setting is robust, report that the data do
      not support a reproducible partition at that resolution.
   * *Why:* the elbow is subjective; random-matrix thresholds assume homogeneous noise; permutation methods such as
     JackStraw are statistically sound but slow [Chung 2014]. A clustering that changes when one or two PCs are added
     depends on what they carry: noise components, or a weak signal such as a rare population; check which (the genes
     with the largest loadings on the added PCs, the cells that change cluster). Too few PCs can merge rare populations;
     too many add noise dimensions that degrade neighbour graphs. Robustness to $p$ and to cell subsampling (§8) is not
     biological validity: check also that clusters are present across donors and captures rather than driven by one of
     them.
   * *Trade-off:* 11 extra clusterings.
   * *Note:* The robustness thresholds are project defaults: ARI 0.9 and Jaccard 0.75; the Jaccard value follows the
     stability reading of §8 [Hennig 2007].
4. `SC-PC-004` **The check runs on the embedding actually used for clustering**: after integration (§7), on the integrated
   embedding (e.g. Harmony-corrected PCs), and $p$ refers to its dimensions. For an embedding whose dimensions are
   not ordered by variance (the scVI latent space), vary the number of latent dimensions by refitting the model for
   each value, not by truncating one fit.

* `SC-PC-005` **Recipe: `recipes/scrnaseq/pc_robustness.py`.**
* `SC-PC-008` **Record $p$, the criteria evaluated (both, or the elbow alone: `SC-PC-002`) and the robustness table.**
* `SC-PC-009` **UMAP (uniform manifold approximation and projection) and t-SNE (t-distributed stochastic neighbour embedding) are for display only** [Chari 2023†].
  * *Why:* 2-D embeddings distort distances and densities; gaps, cluster sizes and relative positions in the plot are
    not quantitative evidence, and their appearance changes with parameters. For t-SNE, use PCA initialization and
    settings adapted to dataset size [Kobak 2019].

## 7. Integration

*Read when:* samples or batches separate in PCA or UMAP, or you run or evaluate Harmony, scVI, scANVI or `scib-metrics`.

* `SC-INT-001` **Integrate only when samples separate by technical factors** that would otherwise dominate clustering; check first
  with PCA and UMAP coloured by `sample_id` and `batch`.
* `SC-INT-002` **Default: Harmony** [Korsunsky 2019].
  * *Why:* in a benchmark that applied eight methods to data whose batch labels carried no real batch effect and
    measured the distortion each introduced, Harmony was the only one without detectable artefacts
    [Antonsson 2025]; it is fast and among the best in an earlier benchmark [Tran 2020]. Benchmarks cover specific
    datasets, tasks and versions; this is a project default, not a universal ranking.
* `SC-INT-003` **Second opinion: scVI or scANVI** [Lopez 2018], also the choice for complex atlas-level integration, where they
  performed best [Luecken 2021]; reference mapping: scArches [Lotfollahi 2021].
  * *Why a second opinion:* if a conclusion depends on the integration method, it is a property of the method.
* `SC-INT-004` **Evaluate** with `scib-metrics` (batch mixing and conservation of biology) [Luecken 2021].
* `SC-INT-005` **Integrated embeddings and corrected values are for clustering and visualization only**; DE MUST use counts (not integrated values) with
  batch in the model [Nguyen 2023; Nygaard 2015†].
* `SC-INT-006` **If condition and batch are confounded, report as a limitation that integration can remove the biological
  effect.**

## 8. Clustering

*Read when:* you build a neighbour graph, run Leiden, choose a resolution, or store or apply decisions keyed by cluster labels.

* `SC-CLUST-001` **Cluster with Leiden on the neighbour graph** [Traag 2019].
* `SC-CLUST-002` **Choose the resolution by stability**:
  1. Run a grid of resolutions (e.g. 0.1 to 2.0 in steps of 0.1).
  2. For each resolution, subsample 80% of cells $N$ times and re-cluster (neighbour graph recomputed on the subsample
     from the same embedding, same parameters, different seed). Default $N$ by dataset size: $N = 10$ up to 50,000
     cells, $N = 5$ up to 200,000, $N = 1$ above. With $N = 1$ the result is indicative only; say so.
  3. For each original cluster, compute the Jaccard index with its best-matching cluster in each subsample, and take
     the median [Tang 2020a; Hennig 2007]. Reading [Hennig 2007]: below 0.5 the cluster dissolves; 0.6–0.75
     indicates a pattern but is doubtful; 0.75 or more is stable. The recipe labels the whole interval [0.5, 0.75) as
     `doubtful`.
  4. Choose the highest resolution at which all clusters of interest are stable.
  5. Inspect splits across resolutions with a clustering tree [Zappia 2018]; subsampling robustness scores
     [Patterson-Cross 2021] and stability-based estimates of the number of clusters [Yu 2022] are alternatives.
  6. Optionally, test whether neighbouring clusters differ significantly and merge those that do not [Grabski 2023].
  * *Why:* resolution is the main driver of how many "cell types" appear; without a criterion, over-clustering produces
    clusters that differ only by noise [Kiselev 2019; Grabski 2023].
  * *Trade-off:* $N$ clusterings per resolution; the size-dependent $N$ keeps the cost bounded on large datasets.
  * Recipe: `recipes/scrnaseq/clustering_stability.py`.
* `SC-CLUST-003` **Record resolution, PCs, number of neighbours, random seed and stability values.**
* `SC-CLUST-004` **Clusterings that drive decisions MUST NOT depend on the thread count.** A clustering that drives
  decisions on cells (QC removal by cluster, doublet clusters, subsetting, annotation by cluster) MUST give the same
  partition at any thread count (`CODE-REPRO-005`), with the CPU model it was validated on recorded: exact k-NN with a
  tree algorithm on the embedding in float64 rounded to a stated precision (1e-6), single-threaded, passed to
  `scanpy.pp.neighbors` as precomputed `distances` in scanpy's convention (`n_neighbors - 1` neighbours, the cell itself
  excluded; zero distances between duplicated cells replaced by a negligible positive value, because scanpy drops stored
  zeros); Leiden and UMAP with a fixed seed. Approximate search (pynndescent, scanpy's default) and scanpy's exact brute
  force (`transformer="sklearn"`, distances through BLAS) are for exploration only.
  * *Why:* the clustering is recomputed whenever the stage reruns. Observed on brain snRNA-seq captures (8-23 thousand
    nuclei, 50 PCs, 15 neighbours, resolution 2): both scanpy options changed the partition between 1 and 8 threads
    (ARI 0.72); the tree search gave identical graphs, partitions and UMAP on three CPU models with 1 and 8 threads.
    umap-learn 0.6, whose parallel layout is deterministic, does not fix it: the embedding layout is not the graph that
    Leiden uses.
  * *Trade-off:* the tree search takes seconds to tens of seconds per capture; for atlas-scale graphs use a fixed
    thread count and CPU, record them, and say that the partition is environment-specific.
  * Recipe: `recipes/scrnaseq/_clustering.py` (`tree_knn_distances`; `leiden_labels(..., knn="tree")`).
* `SC-CLUST-005` **Store decisions keyed by cluster label with a fingerprint of the clustering.** Human decisions keyed by cluster label (keep or remove, annotation, merges) MUST be stored with a
  fingerprint of the clustering they refer to (SHA-256 of the barcode-to-label pairs sorted by barcode), and code MUST
  refuse to apply them when the fingerprint of the current clustering differs.
  * *Why:* any upstream change (parameters, versions, input cells) renumbers or reshapes clusters, and the decisions
    would apply silently to other cells.
  * Recipe: `recipes/scrnaseq/_clustering.py` (`labels_fingerprint`).

## 9. Annotation and marker genes

*Read when:* you assign cell types: label transfer from an atlas, CellTypist, a marker dictionary, or ranking marker genes.

* `SC-ANNOT-001` **Annotate in three steps**: automatic, manual review with known markers, verification [Clarke 2021].
* `SC-ANNOT-002` **With a reference atlas**: label transfer (scANVI) or CellTypist with a pretrained or custom-trained model
  [Domínguez Conde 2022]; a general classifier is also effective [Abdelaal 2019].
* `SC-ANNOT-003` **With a marker dictionary and no reference** (frequent case): CellTypist does not accept marker dictionaries (it
  needs a model trained on annotated cells). Use:
  * CellAssign (`scvi.external.CellAssign`), a probabilistic model on counts with a binary marker matrix
    [Zhang 2019]; or
  * marker-set scoring with `decoupler` (ULM: univariate linear model, or ORA: over-representation analysis, per cell), aggregated to clusters; positive and negative markers
    improve specificity [Ianevski 2022]. Hierarchical marker classifiers are an R alternative [Pliner 2019]; strategies
    are reviewed in [Pasquini 2021].
  * Optionally, train a CellTypist model on confidently annotated cells to transfer labels to **other** datasets; within
    the same dataset this is circular and does not validate the labels.
  * Recipe: `recipes/scrnaseq/marker_annotation.py` (decoupler ULM per cell, majority label and agreement per
    cluster).
* `SC-ANNOT-004` **Dictionaries are species-specific and versioned in the project; record unmatched markers** (§1.3).
* `SC-ANNOT-005` **Marker genes**: Wilcoxon, t-test and logistic regression perform best [Pullin 2024]. **Their p-values are not
  evidence of differences between clusters**, because clusters were defined on the same data
  (`STATISTICS_GUIDELINES.md` §6, circular analysis); report effect sizes (log fold change, fraction of expressing
  cells).
  * Specificity of a gene across cell types is summarized with tau on log pseudobulk means per cell type; tau was the
    most robust of nine tissue-specificity metrics, with Gini close behind [Kryuchkova-Mostacci 2017].

## 10. Differential expression between conditions

*Read when:* you compare conditions within cell types: pseudobulk, DESeq2, edgeR, limma or mixed models; you count, rank or
interpret DE genes, pick genes for validation, or test detection, variability or distribution shape.

### 10.1 Pseudobulk and mixed models

* `SC-DE-001` **Compare conditions with pseudobulk or mixed models, never with tests that treat cells as replicates.** MUST
  use pseudobulk, or mixed models with the donor (and the sample, when donors have several) as random effects; MUST NOT
  use tests that treat cells as independent replicates to compare conditions [Squair 2021†;
  Crowell 2020†; Junttila 2022†; Murphy 2023†]. This includes marker functions called with the condition as the grouping
  variable (`scanpy.tl.rank_genes_groups`, Seurat `FindMarkers`), which run such tests (`SC-ANNOT-005`). A mixed model
  fitted to cells is not one of them: its random effects carry the variance between donors (`SC-DE-004`).
  * *Why:* donors of the same condition differ in expression, for biological and technical reasons. A test that treats
    cells as replicates sees only the variance within donors, so it underestimates the variance of each gene and
    attributes the differences between donors to the condition. The underestimate is largest for the genes that vary
    most between donors, which are the highly expressed ones, so such tests favour them and report hundreds of DE
    genes even between random groups of control donors. Pseudobulk keeps the donor as the replicate, and with it that
    variance; it agreed best with matched bulk RNA-seq and its calls were confirmed in situ more often [Squair 2021†].
  * *Note:* more cells per donor make tests that treat cells as replicates worse, not better; more donors help. Human tissue varies more
    between donors than mouse models and is the most exposed [Squair 2021†].
* `SC-DE-002` **Build pseudobulk samples and test them as bulk RNA-seq, in these steps**:
  1. Sum raw counts per aggregation unit and cell type. The unit is the experimental unit of the comparison: the
     sample, or the donor only when each donor contributes to one level of every compared factor (§2). Sum the counts
     layer that `SC-DATA-004` selects for pseudobulk, never `X` after normalization or log-transformation (e.g.
     `sc.get.aggregate(adata, by=[unit_key, celltype_key], func="sum", layer=input_layer(adata, "pseudobulk"))`, with
     `input_layer` from `recipes/scrnaseq/layers.py`; `X` is used when no layer is given), and normalize after
     aggregation with the DE tool (size factors, TMM).
     * *Why:* summed counts followed by bulk normalization performed systematically better than the mean of
       single-cell-normalized values [Junttila 2022†], ranked first overall in [Crowell 2020†] and were recommended with
       DESeq2 [Thurman 2021†]. The one benchmark in which the mean did better had simulated data without
       normalization, which penalizes the sum when cell numbers are unbalanced [Murphy 2022†].
  2. Drop pseudobulk samples with fewer than a minimum number of cells (e.g. 10–20) and record the threshold. Check it
     on the data: plot the first principal components of the pseudobulk samples of each cell type against the log
     number of cells; when samples below some count drift away from the rest, raise the threshold to that count. Fix
     it before the DE results are seen, apply it to all groups (`STATISTICS_GUIDELINES.md`, `STAT-EXPL-004`) and
     report the units removed per group.
     * *Why:* in 1,494 snRNA-seq donors, the first principal component of the pseudobulk profiles followed the number
       of cells per donor, and donors with fewer than about 30 cells deviated progressively from the rest
       [Crampton 2026†].
     * *Trade-off:* a higher threshold removes donors, and donors carry most of the power (`SC-DES-007`).
     * Recipe: `min_cells_diagnostic` in `recipes/scrnaseq/pseudobulk.py`, on an aggregation with `min_cells=1`.
  3. Filter genes and run DE per cell type as in `RNASEQ_BULK_GUIDELINES.md` §5–8, with batch and other covariates in
     the design (§2 for several samples per donor).
* `SC-DE-003` **Recipe: `recipes/scrnaseq/pseudobulk.py`** (aggregation with cell counts per pseudobulk sample; DE per cell type
  through `recipes/bulk/deseq2.py`; per-cell-type and global adjusted p-values; interval of each log fold change, rank
  and quartile of significance; detectability of genes of interest, global-null diagnostic, minimum-cells diagnostic,
  and units, cells per unit and UMIs per cell per cell type).
* `SC-DE-006` **MUST NOT create replicates by partitioning the cells of one sample** (random or arbitrary groups of
  cells, each summed as a pseudobulk sample). Pseudobulk samples come from distinct experimental units (§2); with one
  unit per condition, follow `SC-DES-004`.
  * *Why:* summing random groups of cells into "pseudo-replicates", or running pseudobulk tools on individual cells,
    removed the advantage of pseudobulk methods and brought back both the bias towards highly expressed genes and the
    false discoveries in data without any difference between groups; shuffling cells between replicates lowered the
    variance of 98.2% of genes in one dataset, and the mean variance in all 46 datasets examined [Squair 2021†]. The
    groups look like replicates but carry only within-sample variance.
  * Recipe: `aggregate_counts(..., sample_keys=[...])` in `recipes/scrnaseq/pseudobulk.py` raises when the cells of one
    sample (of one donor, in pooled captures) fall in more than one aggregation unit.
* `SC-DE-004` **Mixed models with a random effect for donor are an alternative** [Zimmerman 2021a†].
  * *Trade-off:* against matched bulk data, a linear mixed model performed worse than pseudobulk, and Poisson or
    negative binomial GLMMs matched pseudobulk from about 500 cells on, at hours per cell type against minutes
    [Squair 2021†].
  * *Deviate when:* the question needs within-donor structure that aggregation discards [Crampton 2026†].
  * Precision-weighted pseudobulk (dreamlet) models the number of cells and reads per sample with precision weights
    and the donor with a random effect, and controlled the false positive rate in large cohorts [Hoffman 2026†]. Use it
    when the number of cells per pseudobulk sample varies widely or the design has repeated measures (§2).

### 10.2 Correction, calibration and reading DE lists

* `SC-DE-005` **State whether multiple-testing correction is per cell type or across all tests** (`STATISTICS_GUIDELINES.md`
  §7).
* `SC-DE-007` **Run a global-null diagnostic when the control group has enough donors** (e.g. 6 or more): split the
  control donors at random into two groups, or permute the condition labels of donors as in
  `RNASEQ_BULK_GUIDELINES.md` (`BULK-DE-005`), and re-run the whole pseudobulk pipeline per cell type. Report the
  scheme, the number of splits and the discoveries per split and cell type.
  * *Why:* random splits of control donors gave hundreds of DE genes with pipelines that ignore donor variance and
    almost none with pseudobulk [Squair 2021†]; the diagnostic catches unmodelled donor structure (a wrong aggregation
    unit, pooled captures, donors with many samples) that the design table does not show.
  * *Trade-off:* one full DE run per split; halving the controls lowers power, so passing shows that the pipeline does
    not create discoveries from nothing, not that it controls the FDR (`BULK-DE-005`). The exchangeability caveats of
    `STATISTICS_GUIDELINES.md` §10 apply.
  * Recipe: `null_split_de` in `recipes/scrnaseq/pseudobulk.py` (random splits of the control units or permuted labels,
    per cell type), built on `recipes/bulk/fdr_calibration.py`.
* `SC-DE-008` **The number of DE genes per cell type is not a measure of how strongly each cell type responds.** It
  depends on the number of donors with that cell type, the cells per donor and the UMIs per cell. Before comparing
  cell types (or studies) by their number of DE genes, report these three quantities per cell type, and compare at
  matched depth (cells subsampled per donor and UMIs binomially thinned to the shallowest cell type) or compare
  effect-size estimates with their intervals.
  * *Why:* reducing astrocyte data to the cells per donor and UMIs per cell of microglia removed about 55% of the DE
    genes found by DESeq2 and edgeR, while limma-voom became unstable and reported more than five times as many; and a
    cell type with less data yields a smaller list of strong effects that can look more reproducible [Crampton 2026†].
  * *Trade-off:* matching depth discards data from the deeper cell types; it serves the comparison, not the main
    analysis.
  * *Note:* one preprint (2026), on sex differences in three brain cell types of one cohort (1,494 donors); the 55% is
    a figure of that comparison, not a general rate.
  * Recipe: `power_inputs` in `recipes/scrnaseq/pseudobulk.py` (units, cells per unit and UMIs per cell, per cell type
    and group) and `recipes/scrnaseq/depth_matching.py` (cells per unit subsampled and UMIs thinned to the reference
    cell type).
* `SC-DE-009` **A gene or gene set absent from a DE list is not evidence that it does not change**
  (`STATISTICS_GUIDELINES.md`, `STAT-EFF-003`). For the genes or pathways the question is about, report the pseudobulk
  mean expression, the log fold change with its interval and the donors and cells per donor behind the test; call the
  result inconclusive when the interval includes effects of interest.
  * *Why:* at a fixed design (50 donors, 1,000 oligodendrocytes per donor), predicted power at |log2 FC| = 2 exceeded
    0.8 for 89–96% of chromatin regulators, ubiquitin ligases and loss-of-function-intolerant genes but for 30–38% of
    intermediate filaments, forkhead transcription factors and cytokines, which are expressed at lower levels; at
    |log2 FC| = 0.2 no gene reached it [Crampton 2026†].
  * *Trade-off:* that power model is reliable at its extremes and poor between 0.2 and 0.8 [Crampton 2026†]; use such
    models to flag genes as practically undetectable, not to compute exact power.
  * *Note:* one preprint (2026); the power model was fitted to sex differences in three brain cell types of one cohort
    (1,494 donors), and the study did not test it on other tissues or contrasts.
  * Recipe: `detectability_report` in `recipes/scrnaseq/pseudobulk.py` (status per gene and cell type; "no change of
    interest" only from an equivalence test against a margin fixed in advance, Holm-adjusted across the genes).
* `SC-DE-010` **Treat DE genes near the FDR cut-off as the least reproducible part of the list.** Report each gene's
  rank and adjusted p-value. Choose genes for validation from the most significant ones; a claim about a single gene
  needs family-wise control (`STATISTICS_GUIDELINES.md`, `STAT-MT-003`). State that the list is incomplete (with low
  power it misses true changes), enriched for large effects and highly expressed genes, and contains false
  discoveries at the rate the procedure controls (on average; one list can contain more).
  * *Why:* in a held-out benchmark, all reference genes passed BH-adjusted p < 0.05, but recall fell sharply from the
    most to the least significant quartile, and only the top quartile was recovered reliably [Crampton 2026†]; with
    low power, significant results are less likely to be true and their effects are exaggerated
    (`STATISTICS_GUIDELINES.md`, `STAT-DES-008`).
  * *Note:* one preprint (2026), on sex differences in three brain cell types of one cohort (1,494 donors), with the
    reference genes from a held-out half of it.
  * Recipe: columns `rank` and `significance_quartile` of `pseudobulk_de` in `recipes/scrnaseq/pseudobulk.py`.

### 10.3 Other aggregations, detection, variability and zero inflation

* `SC-DE-011` **Other aggregation functions are not the default input for DE between conditions.**
  * `mean` of log-normalized values MAY be tested with limma-trend; it detected DE almost as well as summed counts
    but estimated log fold changes less accurately [Crowell 2020†], consistent with the mean of logs not being the log
    of the mean, with a difference that depends on depth [Lun 2018†]. Report log fold changes from summed counts.
  * `mean` of normalized (linear-scale) values is for display and reference profiles (dot plots, deconvolution
    signatures), not for count-based DE tools.
  * `median` MUST NOT be the input of count-based DE tools: with sparse counts it is zero for most genes and is not a
    count.
  * `var` is not a DE input; within-sample variance across cells MAY serve to build precision weights (`SC-DE-004`)
    or as a diagnostic.
  * *Why:* the benchmarks that compared aggregation functions favour the sum [Junttila 2022†; Crowell 2020†]; the
    apparent advantage of the mean in [Zimmerman 2021a†] came from a simulation without normalization and does not
    show that the mean is better [Murphy 2022†].
* `SC-DE-012` **Differential detection (DD) MAY complement DE** when the question is whether the fraction of cells
  expressing a gene changes, or for lowly expressed genes. Aggregate binarized counts per unit and cell type
  (`func="count_nonzero"` on the counts layer, or muscat `fun = "num.detected"`), keep the number of cells per unit as
  the number of trials, and test with the number of cells and a normalization offset in the model; among eight DD
  workflows, the edgeR-based one of muscat (edgeR_NB_optim) had good type I error control and generally the highest
  sensitivity [Gilis 2025†]. Combine DD and DE with stage-wise testing and report them as separate hypotheses.
  * *Why:* the detection rate tracks mean expression in sparse data, and pseudobulk DE on detection rates gave F1
    scores similar to counts [Bouland 2021†; Bouland 2023†].
  * *Trade-off:* DD misses changes in genes detected in more than about 90% of cells and loses power with few cells
    per unit [Bouland 2023†]; a plain binomial GLM is anti-conservative [Gilis 2025†].
  * *Note:* when the cellular detection rate is confounded with the condition, DD p-values are not uniform under the
    null [Gilis 2025†]; check the detection rate per unit during QC.
* `SC-DE-013` **Test changes in variability or in the shape of the distribution with methods that separate them from
  changes in mean and sequencing depth**, with donors as replicates.
  * MUST NOT compare Gini indices (equivalently, areas under Lorenz curves), skewness, percentiles or fractions
    detected computed per donor on counts or normalized counts as measures of heterogeneity: with sparse counts they
    follow mean expression and depth [Eling 2018†]. GiniClust uses the Gini index only after normalizing it against
    expression [Jiang 2016†].
  * Options: per-sample empirical distribution functions compared by hierarchical permutation (distinct)
    [Tiberi 2023†]; per-donor distributions and distances between donors tested with PERMANOVA (IDEAS)
    [Zhang 2022†]; method-of-moments estimates of mean, residual variance and correlation (memento) [Kim 2024†];
    residual over-dispersion (BASiCS) [Eling 2018†].
  * *Note:* for changes in mean, pseudobulk remains the default (`SC-DE-001`); distinct used to compare means did not
    beat a random baseline in one benchmark [Hafner 2025†].
* `SC-DE-014` **Model UMI counts without zero inflation.** Poisson or negative binomial models account for the zeros of
  droplet UMI data [Svensson 2020†; Kim 2020†; Jiang 2022†] and remain the default for them; a per-donor model fit
  does not replace summed counts for changes in mean (`SC-DE-002`). Two other model families answer other questions:
  * zero-inflated mixtures add a source of extra zeros to a count distribution; they are for read counts without UMIs
    (e.g. Smart-seq2), where they fit about half of the genes [Jiang 2022†];
  * hurdle (two-part) models, e.g. MAST [Finak 2015], model detection (zero or not) separately from the level in the
    cells where the gene is detected, and do not assume that UMI counts have extra zeros; they are an alternative when
    detection and level are modelled jointly, while the pseudobulk workflow of `SC-DE-012` stays the default for
    differential detection. Fitted to cells, they need the donor as a
    random effect (`SC-DE-001`).

## 11. Differential abundance

*Read when:* you compare cell counts or cell-type proportions between conditions or samples.

* `SC-DA-001` **Count cells per sample and cell type, with explicit zeros**, and use donors as replicates.
  * Recipe: `recipes/scrnaseq/abundance.py`.
* `SC-DA-002` **Account for compositionality**: proportions sum to 1, so a real increase of one type lowers the proportions of all
  others; tests on separate proportions report spurious decreases. Compositional methods use a reference type or model
  the whole composition.
* `SC-DA-003` **Choose the method by question and design** [Yi 2024]:
  * **Per cluster**: propeller (R; transformed proportions with limma; fast, needs a few samples per group)
    [Phipson 2022]; scCODA (`pertpy`; Bayesian compositional; suited to few samples; needs a reference cell type)
    [Büttner 2021]; sccomp (R; models variability and outliers) [Mangiola 2023].
  * **Without clusters** (changes inside or across clusters): Milo (`pertpy`) on k-NN (k-nearest neighbours) neighbourhoods [Dann 2021];
    DA-seq [Zhao 2021b].
  * In a benchmark, Meld was most accurate without batch effects and Milo with them; including batch in the model
    improved all methods, and all methods performed poorly with strong imbalance between cell types [Yi 2024].
* `SC-DA-004` **MUST NOT test proportions with a chi-square test on pooled cell counts**: it treats cells as replicates.

## 12. Cell-cell communication

*Read when:* you infer ligand–receptor communication between cell types or compare it between conditions.

* `SC-CCC-001` **Inference combines ligand–receptor databases with coordinated expression of ligands and receptors**
  [Armingol 2020].
* `SC-CCC-002` **Use a consensus across methods with LIANA+ [Dimitrov 2024], and state the resource and its version.**
  Predictions depend strongly on the ligand–receptor resource and the method [Dimitrov 2022; Liu 2022].
* `SC-CCC-003` **Comparisons between conditions** are done per sample, with samples as replicates (LIANA+ multi-sample workflows),
  not by comparing pooled scores.
* `SC-CCC-004` **Results are hypotheses**; support them with spatial co-localization (`SPATIAL_GUIDELINES.md` §10), expression of
  downstream targets, or experiments.

## 13. Trajectories, fate mapping and RNA velocity

*Read when:* you run PAGA, pseudotime, CellRank or RNA velocity, or compare trajectories between conditions.

* `SC-TRAJ-001` **Topology first**: PAGA summarizes connectivity between clusters and preserves global topology; use it to check that
  a trajectory is supported by the graph [Wolf 2019].
* `SC-TRAJ-002` **Pseudotime**: choose the method by the expected topology and dataset size [Saelens 2019]: diffusion pseudotime
  [Haghverdi 2016], Palantir [Setty 2019], Slingshot (R) [Street 2018]. A root cell or state MUST be justified by
  biology.
* `SC-TRAJ-003` **Fate mapping with CellRank 2** [Lange 2022; Weiler 2024]. Kernels provide directionality from different sources and
  can be combined with weights:
  * `ConnectivityKernel`: expression similarity, undirected; used in combination;
  * `PseudotimeKernel`: biases transitions along a pseudotime;
  * `CytoTRACEKernel`: developmental potential [Kang 2024];
  * `RealTimeKernel`: experimental time points;
  * `VelocityKernel`: RNA velocity (see caveats below).
  The GPCCA (generalized Perron cluster cluster analysis) estimator identifies macrostates and fate probabilities. Report the kernels, weights and parameters.
* `SC-TRAJ-004` **RNA velocity** [La Manno 2018; Bergen 2020] is a hypothesis, not evidence of direction:
  * results depend on spliced/unspliced quantification [Soneson 2021], on the k-NN graph [Zheng 2023] and on model
    assumptions [Gorin 2022; Bergen 2021];
  * use methods that report uncertainty (veloVI) to identify datasets where velocity is inappropriate [Gayoso 2023];
  * MUST NOT use velocity to validate the embedding it is projected on [Zheng 2023].
* `SC-TRAJ-005` **Comparisons across conditions** use methods that account for sample-to-sample variability [Hou 2023]; genes
  along trajectories are tested with dedicated models [Van den Berge 2020].

## 14. Human and mouse

*Read when:* the data are from mouse, or the analysis compares or transfers labels between species.

* `SC-SPEC-001` **Use species-specific annotation, marker lists, mitochondrial chromosome name and ribosomal lists.**
* `SC-SPEC-002` **Cross-species comparisons use one-to-one orthologs from a stated release.**

## 15. What to report

*Read when:* you write the methods, report or results summary of a single-cell analysis.

Following minSCe [Füllgrabe 2020] and `STATISTICS_GUIDELINES.md` §12:

1. `SC-REP-001` **Tissue handling:** dissociation or nuclei protocol, chemistry, multiplexing.
2. `SC-REP-002` **Quantification:** STAR version and `--solo*` parameters (or the alternative tool), reference and annotation release.
3. `SC-REP-003` **Per capture:** barcodes, cells after each QC step (cell calling, ambient, nuclear fraction, filters, doublets), final
   cells per cell type; the ambient-correction method and the layer read by doublet detection (`SC-QC-012`); the
   Scrublet threshold and whether it was set by hand (`SC-QC-013`).
4. `SC-REP-004` **Processing:** normalization, gene selection, PCs and criteria, integration method and metrics, clustering resolution and stability.
5. `SC-REP-005` **Annotation:** method, references or dictionaries, unmatched markers.
6. `SC-REP-006` **Downstream analyses:** DE, abundance, communication and trajectory methods with parameters, pseudobulk thresholds and designs, the
   aggregation function and the layer it was applied to, and per cell type the donors tested, cells per donor and UMIs
   per cell (`SC-DE-008`).

## 16. Implementation

*Read when:* you are about to implement a step and need its tool or recipe, or you configure `nf-core/scdownstream`.

| Task | Python | R reference (via script) |
|---|---|---|
| Quantification | `nf-core/scrnaseq` (STARsolo); alternatives in the same pipeline: `simpleaf`/alevin-fry, kallisto\|bustools | — |
| Matrix to clustered object | `nf-core/scdownstream` (pinned commit; parameters below) | — |
| Data structure | `anndata` | — |
| QC, normalization, HVG (highly variable genes), PCA, Leiden, UMAP, PAGA | `scanpy` | — |
| Cell calling and ambient RNA | STARsolo `EmptyDrops_CR`, `cellbender` (CLI) | SoupX, DropletUtils (EmptyDrops) |
| Cell filters in bimodal captures (`SC-QC-017`) | `recipes/scrnaseq/qc.py` (`mixture_outlier_flags`, `plot_mixture_qc`), on `sklearn.mixture.GaussianMixture` | SampleQC [Macnair 2023] |
| Doublets | `scanpy.pp.scrublet`; optional `doubletdetection`, Solo (`scvi-tools`) | scDblFinder (default, via script), scds |
| Size factors | `scranPY` (GitHub, pinned commit) | scran |
| Integration | `harmonypy` (or `scanpy.external`), `scvi-tools` | — |
| Integration metrics | `scib-metrics` | — |
| Annotation | `celltypist`, `scvi-tools` (scANVI, CellAssign), `decoupler` | scType, Garnett |
| Pseudobulk and condition DE | `decoupler`, `pydeseq2` | muscat, DESeq2, edgeR, limma, dreamlet |
| Differential detection, distribution and variability | memento | muscat (detection), distinct, IDEAS, BASiCS |
| Differential abundance | `pertpy` (scCODA, Milo) | speckle (propeller), sccomp, miloR |
| Cell-cell communication | `liana` | — |
| Pseudotime and fate | `scanpy` (DPT, diffusion pseudotime), `palantir`, `cellrank` | slingshot, tradeSeq, Lamian |
| RNA velocity | `scvelo`, `velovi` | — |

### Baseline parameters for `nf-core/scdownstream`

Level 1 of `CODE-PIPE-002`, read against the code of `dev` at commit `0048567` (2026-10-28); re-check at each pinned
commit (`CODE-PIPE-005`).

```yaml
ambient_correction: cellbender          # SC-QC-001
use_ambient_corrected_counts: true      # SC-DATA-004; doublets on CellBender counts: SC-QC-012, Deviate when (record in PROJECT_CONTEXT.md)
doublet_detection: scrublet,scdblfinder # SC-QC-009
doublet_removal: false                  # SC-QC-010 (flag first)
normalization_method: scran             # SC-NORM-001
feature_selection: hvgs                 # SC-NORM-003
integration_n_features: 2000            # SC-NORM-003
integration_methods: symphony,scvi      # SC-INT-002 (Harmony via symphonypy), SC-INT-003 (scVI)
scib: true                              # SC-INT-004
clustering_resolutions: '0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0,1.2,1.4,1.6,1.8,2.0'  # SC-CLUST-002 grid
mito_genes: mito_genes_from_gtf.txt     # SC-QC-004: symbols of the MT/chrM genes of the GTF
```

* Samplesheet: only `unfiltered`, so that CellBender calls the cells (`SC-QC-001`); with `filtered`, the pipeline
  keeps those calls and skips empty-droplet removal. Give `symbol_col` and `batch_col`. In nuclei, set
  `pct_counts_mt_nmads` to 0.
* First pass of `SC-QC-016`, per sample in the samplesheet: `log1p_total_counts_nmads`,
  `log1p_n_genes_by_counts_nmads`, `pct_counts_in_top_20_genes_nmads` and `pct_counts_mt_nmads` at 0 and
  `max_mito_percentage` at 100 (the values the input schema documents as disabling them), `min_genes` and
  `min_counts_cell` at 0; and the pipeline parameters `sample_n` and `sample_fraction` unset. Two filters have no off value at that commit:
  `min_ribo_percentage` and `max_hb_percentage` are applied even at 0 and 100 (as `>=` and `<`), and after feature
  selection a filter fixed in the code (`min_genes` 1) removes cells with no counts in the selected genes. Compare,
  per sample, the cells of the first-pass object with the row `filtered` (after cell calling) of the report's
  "Number of cells" table; its row `thresholded` counts the cells left after the filters.
* Differences from this guide at that commit, handled in the review between the two passes:
  * the cell filter removes cells before any clustering (`SC-QC-015` asks to flag first; the first pass disables it,
    as above);
  * MADs are unscaled (5 unscaled ≈ 3.4 scaled) and used on both tails of the raw mitochondrial percentage, with
    `max_mito_percentage` as a separate cut-off, not a floor (`SC-QC-003`);
  * a MAD of 0 is not handled: every cell above the median is removed (the reason for `pct_counts_mt_nmads` 0 in
    nuclei);
  * ribosomal and haemoglobin fractions use prefixes on `var_names`, which give 0 with Ensembl IDs (`SC-QC-006`);
  * Scrublet keeps only its calls, not its scores, so its threshold cannot be checked (`SC-QC-013`);
  * one switch (`use_ambient_corrected_counts`) sets the input of doublet detection and of normalization; with SoupX
    or decontX, `SC-QC-012` cannot be met inside the pipeline;
  * Harmony runs on 30 principal components fixed in the module (§6 chooses the number).
