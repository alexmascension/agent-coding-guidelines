# Spatial transcriptomics guidelines

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 3.2.0 (2026-12-03)
>
> Key words **MUST**, **SHOULD**, **MAY** follow RFC 2119. Bracketed keys such as `[Palla 2022b]` point to
> `OMICS_REFERENCES.md`; keys marked with a dagger, e.g. `[Squair 2021†]`, point to `STATISTICS_REFERENCES.md`.
> A rule without a key word is a default with the force of SHOULD. Rules carry stable identifiers (e.g.
> `SP-PLAT-001`); overrides refer to them (`CODING_GUIDELINES.md` §0, rule identifiers).

## 0. How to use this document

*Read when:* you adopt or update this guide, decide which companion guides and references a spatial project copies, or
check whether a platform or tool is covered.

* Audience: coding agents and people with introductory statistics. Each rule is followed by its rationale (*Why*, *Trade-off*, *Deviate when*) where it applies.
* Copy this file with `SCRNASEQ_GUIDELINES.md`, `OMICS_REFERENCES.md`, `STATISTICS_GUIDELINES.md` and
  `STATISTICS_REFERENCES.md`. Once a cell- or spot-by-gene matrix exists, QC (quality control), normalization, clustering and annotation
  follow `SCRNASEQ_GUIDELINES.md` except where this file says otherwise (summary by kind of data in §1).
* Platforms covered: 10x **Visium** (spot-based sequencing), 10x **Xenium** and **MERFISH (multiplexed error-robust fluorescence in situ hybridization)** (Vizgen MERSCOPE)
  (imaging-based, single-cell resolution). Human and mouse.
* Ecosystem: `spatialdata` and `spatialdata-io` for data and readers [Marconato 2024], `squidpy` for spatial
  statistics [Palla 2022b], `scanpy` for expression analysis. R tools are called through scripts
  (`CODING_GUIDELINES.md` §3, languages). Field reviews: [Moses 2022; Rao 2021; Palla 2022a; Moffitt 2022].

## 1. Two kinds of data

*Read when:* you start a spatial analysis and decide which `SCRNASEQ_GUIDELINES.md` QC and normalization rules apply to
Visium, Xenium, MERFISH or segmented whole-transcriptome data; or you record an imaging gene panel or run enrichment on
its genes.

| | Visium | Xenium, MERFISH |
|---|---|---|
| Unit of measurement | Standard Visium: spot of 55 µm containing several cells (Visium HD: 2 µm squares, usually binned to 8 or 16 µm; other geometry, other trade-offs) | Individual transcript with coordinates, assigned to segmented cells |
| Genes | Whole transcriptome (probe- or polyA-based) | Targeted panel (hundreds to a few thousand genes) |
| Key processing step | Deconvolution of cell types per spot (§7) | Cell segmentation (§5) |
| Main error sources | Mixed cell types per spot, tissue-dependent library size | Segmentation errors, transcript spillover, off-target signal |

Which QC and normalization rules of `SCRNASEQ_GUIDELINES.md` apply. The last column (whole-transcriptome data with
cells from segmentation) is not a platform of §0; it states only what follows from the rules of this guide.

| `SCRNASEQ_GUIDELINES.md` rule | Visium (spots) | Imaging panels (Xenium, MERFISH) | Whole transcriptome, segmented cells |
|---|---|---|---|
| Droplet cell calling and ambient correction (`SC-QC-001`) | No: spots under tissue (`SP-QC-007`) | No: transcript quality and negative controls (`SP-QC-001`, `SP-QC-002`) | No: segmentation evaluation (`SP-SEG-002`) |
| Adaptive thresholds on counts and genes (`SC-QC-003`) | Per section, after checking where low-count spots lie (`SP-QC-008`) | Per section, with lower minimum counts (`SP-QC-003`) | Per section (`SP-QC-003`) |
| Mitochondrial and nuclear-fraction filters (`SC-QC-002`, `SC-QC-003`) | Not as per-cell filters: a spot holds several cells (§1, `SP-QC-008`) | Not without mitochondrial or intronic probes (`SP-QC-004`) | Mitochondrial filter only if mitochondrial genes are measured; nuclear-fraction filter only if intronic reads are |
| Doublet detection (`SC-QC-009` to `SC-QC-014`) | No: a spot holds several cells by design; cell types per spot by deconvolution (`SP-TYPE-002`) | No: segmentation errors and spillover instead (`SP-SEG-002`, `SP-SEG-004`) | No: segmentation errors instead (`SP-SEG-002`) |
| Library-size normalization (`SC-NORM-001`) | Compared with no normalization when domains or clusters are a goal (`SP-NORM-001`, `SP-NORM-002`) | Total counts depend on the panel; MAY be compared with cell area (`SP-NORM-003`) | Compared with no normalization when domains or clusters are a goal (`SP-NORM-002`) |
| About 2,000 highly variable genes (`SC-NORM-003`) | Applies | All panel genes or a selection justified for the panel (`SP-QC-004`) | Applies |
| Marker sets and annotation (`SC-ANNOT-001` to `SC-ANNOT-005`) | Not per spot: deconvolution (`SP-TYPE-002`) | Panel markers only; no subtypes the panel cannot distinguish (`SP-TYPE-001`) | Applies (`SP-TYPE-001`) |

* `SP-PLAT-001` **For imaging platforms the gene panel is the upper bound of the universe**: genes not in the panel cannot be
  detected, and enrichment analyses MUST use as background the panel genes that remained eligible after filtering and
  mapping (never the genome) (`STATISTICS_GUIDELINES.md` §9, enrichment). Record the panel name and
  version, with the full gene list, in the project.
  * *Why:* an enrichment test against the whole genome compares the panel with genes that could never be measured,
    so any pathway over-represented in the panel design appears enriched.

## 2. Design

*Read when:* you plan a spatial study or judge what an existing one supports: donors or animals per condition, sections
per donor, placing conditions on slides and runs, tissue preparation and RNA quality, or a matched single-cell
reference.

* `SP-DES-001` **The experimental unit is the donor or animal.** Spots or cells of one section are not replicates, and
  sections from one block are nested in the donor: they can differ anatomically (depth, region, composition), but they
  add no independent donors [Squair 2021†; Zimmerman 2021a†].
  * *Why:* spots and cells of one section share donor, tissue processing and slide; treating them as replicates
    turns every donor difference into a significant result. *Trade-off:* spatial studies often have few donors; the
    remedy is more donors or descriptive claims, not counting spots.
* `SP-DES-002` **Spread conditions across slides and runs; the slide or run is a batch variable and MUST be recorded.**
  * *Why:* slide and run effects (permeabilization, imaging, chemistry lot) are large; if each condition sits on
    its own slide, condition and slide cannot be separated.
* `SP-DES-003` **Record tissue preparation, RNA quality, section thickness and time from sectioning to run.** Record
  tissue preparation (fresh frozen or FFPE: formalin-fixed paraffin-embedded), RNA quality (RIN: RNA integrity number,
  or DV200: percentage of RNA fragments longer than 200 nucleotides), section thickness, and time from sectioning to
  run. MERSCOPE results are especially sensitive to sample quality and protocol deviations [Wang 2025].
* `SP-DES-004` **Where possible, profile matched scRNA-seq or snRNA-seq from the same tissue and species;** it serves as
  reference for deconvolution, label transfer and contamination estimates.

## 3. Data structures and coordinates

*Read when:* you load Visium, Xenium or MERFISH outputs, build or save a `SpatialData` object, convert between pixel and
micrometre coordinates, or decide which tables to keep.

* `SP-DATA-001` **Load raw outputs with `spatialdata-io` readers into a `SpatialData` object that keeps images,
  transcript points, segmentation shapes and tables together, with explicit coordinate transformations**
  [Marconato 2024].
* `SP-DATA-002` **State the units of every coordinate system** (micrometres or pixels) and the transformation between image and
  transcript coordinates. Use one internal convention and convert at load time (`CODING_GUIDELINES.md` §11,
  coordinate convention).
* `SP-DATA-003` **For imaging platforms, keep the transcript-level table;** it is needed to re-segment and to assess
  contamination.

## 4. Quality control

*Read when:* you filter transcripts, cells or spots: quality scores, negative-control probes or blank codewords,
per-cell or per-spot thresholds, mitochondrial or highly-variable-gene defaults on panels, or concordance with scRNA-seq
or bulk data.

### 4.1 Imaging platforms (Xenium, MERFISH)

* `SP-QC-001` **Filter transcripts by the platform's quality score with the default threshold unless there is a reason
  to change it, and record the threshold.**
* `SP-QC-002` **Use negative controls** (negative-control probes, blank or unassigned codewords) to estimate the false-detection
  rate per section; platforms and runs differ widely in this rate [Ozirmak Lermi 2025].
  * *Why:* every imaging platform reports some signal that is not real; without an estimate of the false-detection
    rate per section, low-expressed genes cannot be interpreted.
* `SP-QC-003` **Per cell: transcripts, genes detected, cell area, and transcripts per µm². Thresholds are per section
  and adaptive** (`SCRNASEQ_GUIDELINES.md` §4.2, cell-level filters); with panels of a few hundred genes, minimum counts
  are much lower than in scRNA-seq.
* `SP-QC-004` **scRNA-seq defaults that do not transfer to targeted panels**: mitochondrial-fraction and nuclear-fraction filters
  (panels usually have no mitochondrial or intronic probes; `recipes/scrnaseq/qc.py` with `require_mito=False`), and
  selection of about 2,000 highly variable genes (with a panel of a few hundred genes, use all panel genes or a
  selection justified for the panel).
* `SP-QC-005` **Compare pseudobulk expression of each section with matched scRNA-seq or bulk RNA-seq for the panel
  genes;** poor concordance indicates technical problems [Wang 2025; Ozirmak Lermi 2025].
* `SP-QC-006` **Consult the benchmarked Xenium QC and analysis recommendations.** Practical QC and analysis
  recommendations for Xenium are benchmarked in [Marco Salas 2025].

### 4.2 Visium

* `SP-QC-007` **Keep only spots under tissue; inspect counts and genes per spot on the tissue image before filtering.**
* `SP-QC-008` **Do not apply single-cell thresholds blindly.** Library size correlates with tissue structure, so low-count spots
  can correspond to tissue regions with lower RNA content rather than to poor quality [Bhuva 2024]. Check where
  low-count spots lie on the image before removing them.

## 5. Cell segmentation (imaging platforms)

*Read when:* you segment cells on Xenium or MERFISH data (`nf-core/sopa`, Baysor, Proseg, Cellpose, Mesmer), choose a
nuclear expansion distance, evaluate a segmentation, correct transcript spillover, or record segmentation settings.

* `SP-SEG-001` **Segment through `nf-core/sopa` [Blampey 2024], pinned to a release, and treat the platform segmentation
  as a baseline or prior, not as ground truth.** Methods: transcript-based Baysor [Petukhov 2021] or Proseg
  [Jones 2025]; image-based Cellpose [Stringer 2020] on nuclear and membrane stains; Baysor with the platform
  segmentation or Cellpose as prior. Mesmer [Greenwald 2021] is not in sopa: run it through sopa's
  `custom_staining_based` with the sopa version of the nf-core/sopa release, so that patches, conflict resolution and
  aggregation stay sopa's (level 3 of `CODING_GUIDELINES.md`, `CODE-PIPE-002`).
  * *Why:* segmentation errors (merged neighbours, truncated cells) assign transcripts to the wrong cell, creating
    apparent co-expression and spurious cell states; the vendor default is optimized for general tissue, not for
    the tissue at hand. sopa runs these methods on one data structure (SpatialData) with the same patching and
    aggregation, so segmentations can be compared.
* `SP-SEG-002` **Evaluate segmentation** before downstream analysis:
  * fraction of transcripts assigned to cells;
  * cells co-expressing markers of mutually exclusive types (e.g. a neuronal and an oligodendrocyte marker), which
    indicates merged cells or spillover [Ozirmak Lermi 2025];
  * cell size distribution against expected morphology.
* `SP-SEG-003` **The expansion distance around nuclei trades sensitivity against contamination from neighbours; choose
  it deliberately and record it** [Marco Salas 2025].
* `SP-SEG-004` **For Xenium, transcript spillover between neighbouring cells can be estimated and corrected with
  snRNA-seq-informed methods (SPLIT)** [Bilous 2026]. Run it on the SpatialData output of sopa, before downstream
  analysis (level 3 of `CODE-PIPE-002`).
* `SP-SEG-005` **Record the segmentation method, version, input stains and parameters;** every downstream result depends
  on them. With nf-core/sopa, the release and its parameters file hold method, version and parameters; record the input
  stains.

## 6. Normalization

*Read when:* you normalize spatial counts, choose between library-size, total-count or cell-area normalization, or
domains or clusters change with normalization.

* `SP-NORM-001` **Library size in spatial data partly reflects biology**: it correlates with tissue structure, and standard
  scRNA-seq library-size normalization can impair the detection of spatial domains [Bhuva 2024].
  * *Trade-off:* not normalizing leaves technical depth differences between spots; normalizing can remove real
    differences between regions. Comparing both is a sensitivity analysis: a pattern that changes with normalization
    can reflect either, and the comparison alone does not say which. Judge it with histology, technical controls and
    replicate sections.
* `SP-NORM-002` **Keep raw counts in `layers["counts"]`. When domains or clusters are a goal, compare results with and
  without library-size normalization** and report which was used and why.
* `SP-NORM-003` **For imaging panels, total counts depend on panel composition; normalization by cell area MAY be
  compared with normalization by total counts.**

## 7. Cell typing and deconvolution

*Read when:* you cluster or annotate cells of imaging platforms, transfer labels from a reference, run Visium
deconvolution (cell2location, RCTD or another method), choose its reference, or report estimated cell-type abundances.

* `SP-TYPE-001` **Imaging platforms:** cluster and annotate as in `SCRNASEQ_GUIDELINES.md` §8–9 (clustering and annotation), or
  transfer labels from a matched single-cell reference. The panel limits the achievable resolution; MUST NOT report
  cell subtypes that the panel cannot distinguish.
* `SP-TYPE-002` **Visium deconvolution:** use cell2location [Kleshchevnikov 2022] or RCTD [Cable 2021], the top performers in
  independent benchmarks [Li 2022b; Sang-aram 2024]. A simple regression baseline outperforms many dedicated methods
  [Sang-aram 2024], so a new method is justified only by a benchmark on comparable data.
  * *Why:* each standard Visium spot (55 µm) contains several cells, so expression mixes cell types; deconvolution separates them.
    General rules on references, scale and validation are in `DECONVOLUTION_GUIDELINES.md`.
* `SP-TYPE-003` **The reference SHOULD contain all cell types expected in the tissue and come from the same species and,
  ideally, the same tissue and condition.**
* `SP-TYPE-004` **Deconvolution outputs are estimated abundances; report them with the reference used, and do not treat
  them as observed counts.**

## 8. Spatially variable genes

*Read when:* you search for, rank or interpret spatially variable genes (SpatialDE, SPARK, nnSVG, Moran's I) or their
p-values.

* `SP-SVG-001` **Use SpatialDE, SPARK or nnSVG for spatially variable genes, with Moran's I as a fast screen.** Methods:
  SpatialDE [Svensson 2018], SPARK [Sun 2020], nnSVG [Weber 2023]; Moran's I in `squidpy` as a fast screen.
* `SP-SVG-002` **Many spatially variable genes only reflect where cell types are.** Interpret them together with cell-type
  composition, or test them conditional on cell type.
  * *Why:* any marker of a cell type that is unevenly distributed is spatially variable; the interesting genes are
    those whose pattern is not explained by composition.
* `SP-SVG-003` **With thousands of spots or cells, p-values are tiny for weak patterns; rank genes by effect size or
  statistic, and apply multiple-testing correction** (`STATISTICS_GUIDELINES.md` §7–8, multiple testing and effect
  sizes).

## 9. Spatial domains

*Read when:* you identify, compare or validate spatial domains or tissue regions (BayesSpace, STAGATE, SpaGCN, Banksy),
or choose their method and parameters.

* `SP-DOM-001` **No method is best in all settings** [Yuan 2024]. Choose by data type and goal: BayesSpace for Visium
  [Zhao 2021a], graph-based methods such as STAGATE [Dong 2022] or SpaGCN [Hu 2021], or neighbourhood-aware clustering
  (e.g. Banksy).
  * *Trade-off:* without a single best method, results should be checked with a second method or across parameters;
    domains that depend on the method are not robust findings.
* `SP-DOM-002` **Validate domains against histology or known anatomy, and check their stability across parameters and
  sections.**

## 10. Neighbourhoods, co-localization and comparisons between conditions

*Read when:* you compute neighbourhood enrichment, co-occurrence or co-localization, compare spatial statistics or
expression between conditions, or run standard tests on neighbouring cells or spots.

* `SP-NBH-001` **Interpret permutation-based neighbourhood statistics knowing that strong tissue structure makes many
  pairs significant.** Neighbourhood enrichment and co-occurrence statistics (`squidpy`) use permutations of cell labels
  within a section. The permutation null assumes that labels are exchangeable inside the tissue; strong tissue structure
  makes many pairs "significant".
* `SP-NBH-002` **Inference across conditions uses donors as units**: compute the statistic per section, aggregate the sections of
  each donor to one value (or model sections nested in donors), then compare donors between conditions
  (`STATISTICS_GUIDELINES.md` §4, hierarchical data). State the aggregation or the model.
  * *Why:* a neighbourhood statistic computed on pooled cells from several donors reflects the donors with most
    cells, and sections of one donor are not independent (`SP-DES-001`). The per-section step avoids the first
    problem and the per-donor step the second; how much each donor weighs then depends on the aggregation or the
    model, which is why it is stated.
* `SP-NBH-003` **Differential expression between conditions:** pseudobulk per donor and cell type (imaging) or per donor and domain
  (Visium), then DE (differential expression) as in `SCRNASEQ_GUIDELINES.md` §10 (condition DE). Cells or spots MUST NOT be used as replicates.
* `SP-NBH-004` **Do not assume independence between neighbouring cells or spots in standard tests, even within one
  section.** Neighbouring cells and spots are correlated (spatial autocorrelation), which violates the independence
  assumption of standard tests even within one section.

## 11. Several sections

*Read when:* the analysis has more than one tissue section: integrating or comparing sections, or recording slide, run,
section and date as batch variables.

* `SP-SECT-001` **Each section keeps its own coordinate system; integration of expression across sections (§7 of
  `SCRNASEQ_GUIDELINES.md`, integration) is for clustering and annotation only.**
* `SP-SECT-002` **Record slide, run, section and processing date as batch variables.** Batch variables for spatial data:
  slide, run, section, and processing date.

## 12. What to report

*Read when:* you write the methods, report or results summary of a spatial transcriptomics analysis.

In addition to `STATISTICS_GUIDELINES.md` §12 (what to report):

1. `SP-REP-001` **Instrument and panel:** Platform, chemistry, panel name and version (with gene list), instrument
   software version.
2. `SP-REP-002` **Samples and sections:** Tissue preparation, RNA quality, section thickness, number of sections per
   donor.
3. `SP-REP-003` **Detection quality:** Transcript quality threshold, negative-control false-detection rate per section.
4. `SP-REP-004` **Cell segmentation:** Segmentation method, stains, parameters, expansion distance, and evaluation
   results.
5. `SP-REP-005` **Filtering:** QC thresholds and cells or spots retained per section.
6. `SP-REP-006` **Analysis methods:** Normalization choice, deconvolution or label-transfer reference, and methods for
   spatially variable genes, domains and neighbourhood statistics, with parameters.

## 13. Python implementation

*Read when:* you are about to implement a spatial step and need its Python package or R reference tool.

| Task | Python | R reference (via script) |
|---|---|---|
| Reading platform outputs | `spatialdata-io` | — |
| Data structure | `spatialdata` | `SpatialExperiment` [Righelli 2022] |
| Segmentation pipelines | `nf-core/sopa` (Baysor, Proseg, Cellpose, StarDist, ComSeg); `sopa` API for other methods (`custom_staining_based`) | — |
| Expression QC, clustering | `scanpy` | — |
| Spatial statistics (Moran's I, neighbourhoods) | `squidpy` | — |
| Deconvolution | `cell2location` | `spacexr` (RCTD) |
| Spatially variable genes | `squidpy`, `spatialde` | `nnSVG`, `SPARK` |
| Spatial domains | `banksy-py` | `BayesSpace` |
| Label transfer, integration | `scvi-tools`, `tangram-sc` | — |
