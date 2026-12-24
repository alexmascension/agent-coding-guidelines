# Recipes: reference implementations

Tested implementations of non-obvious procedures of the guidelines (`CODING_GUIDELINES.md` §26, recipes). Tests use
synthetic data: they check the contract of the code (inputs, outputs, edge cases, planted signals), not the
validity of a method on real data.

Status: **implemented** (module and tests here), **external** (run with the cited tool; the guide describes how),
**planned** (not yet available).

## Standalone notebook project

[Git and DVC walkthrough](notebook_project/README.md). Copy the project from a source checkout.
[Inspect](notebook_project/src/notebooks/010_quality/010_inspect.ipynb) and
[filter](notebook_project/src/notebooks/010_quality/020_filter.ipynb) run independently.
[Summarize](notebook_project/src/notebooks/020_reporting/010_summarize.ipynb) consumes both outputs.
The example versions its data and results with DVC (`CODE-EXP-003`), so its outputs have stable paths instead of
run directories, and it is checked with `common/workspace/`. Its optional dependencies live in the example's own
environment; the example is excluded from the recipes wheel. The [tests](tests/test_notebook_project.py) cover the
reading route, links, input checks and synthetic counts.

## Exploration, notebooks and runs

`common/workspace/` is one command, `python -m recipes.common.workspace`, for the rules on exploratory work
(`AGENTIC_GUIDELINES.md` §2), maintained notebooks (`CODING_GUIDELINES.md` §22) and analysis runs (§13). It needs only
the standard library; the `workspace` extra adds PyYAML (to read `dvc.yaml`), papermill and nbconvert (for
`runs execute`).

| Group | Commands | What they do |
|---|---|---|
| `research` | `init <question>`, `init-env <name>`, `check`, `decision` | Create `_research/YYYYMMDD_<question>/` or `_sandbox/YYYYMMDD_<name>/` with `notes.md`; check that maintained code, links and `.gitignore` keep exploration out (CI); print a decisions-log entry |
| `notebooks` | `check`, `index [--write]` | Names, stripped outputs, `parameters` cell, anti-patterns and local links; the README route from `dvc.yaml` or notebook headers |
| `runs` | `new`, `execute`, `seal`, `supersede`, `status` | Create `results/YYYYMMDD_<descriptor>/` and its `RUNS.tsv` row; run notebooks with papermill into the run with their HTML; seal (read-only, tags from `PROJECT_CONTEXT.md`); supersede; check the registry (`--registry-only` in CI) |

Notebooks and scripts write outputs through `open_run(RUN_ID)`, with `RUN_ID` from the cell tagged `parameters`
(`"dev"` by default, a scratch run never registered). The agent runs `runs status` at the end of a session and
seals the runs it used; the user decides which runs are `key`.

Each run's `provenance.json` holds, besides commit and dirty state, one entry per writer:

| Field | Comes from |
|---|---|
| `environment` | Python, platform and installed package versions of the process that wrote (the kernel, under `runs execute`), stored once under `environments` |
| `parameters` | The defaults of the `parameters` cell overridden by those passed to `runs execute`; non-literal defaults go to `parameters_unevaluated` as source text |
| `inputs` | SHA-256 of the declared inputs (`dvc.yaml` or the header's `Inputs:`; `open_run(inputs=...)` for scripts), cached in `results/.workspace/`; size and date above `Input checksum limit:` |
| `job` | Slurm job, array index, node and image digest (`PROJECT_IMAGE_SHA256` from `hpc/job.slurm`); empty outside a job |
| `commands` | Every `run.call([...])`: command, executable, version, exit status and timing |
| `slurm_accounting` | `sacct` rows of the recorded jobs, added by `runs seal` |

On a cluster site (`$PROJECT_WORK` outside the clone) a run whose `results/` does not resolve into `WORK` is
refused, and caches outside `WORK` raise a warning.

### Worked example: a hidden dependency on a draft

A draft notebook writes `_research/20261201_doublets/excluded_cells.tsv`, and the maintained analysis starts to
filter with that table. Copying the file into `data/` would leave unexplained how the cells were chosen. Adoption
(`CODE-EXP-002`):

1. Identify the sources, versions, parameters and manual corrections that produced the table.
2. Move the transformation into the package and document the meaning of each column.
3. Keep the irreducible manual decisions as a documented input, with provenance and the reason for each.
4. Generate the list from the maintained code into a new run, and compare the cells kept and excluded with the
   draft's.
5. Update the consumers, `README.md`, `PROJECT_CONTEXT.md` and `CODE_MAP.md`; mark the draft `promoted to <path>`.
6. Run the analysis again from a clean checkout with declared inputs only and without the exploratory roots
   (`workspace research check` finds direct references, not globs or environment variables).

Also check transitive dependencies: a module that imports a function which reads a draft file, a recursive glob
that picks up exploratory samples, personal configuration, symbolic links, kernel objects and restored caches.

## Coverage by guideline

| Guideline | Procedure | Status | Module | Test scope and limits |
|---|---|---|---|---|
| CODING §12, §13, §22; AGENTIC §2; HPC §2, §3, §7 (`AGT-EXP-001`, `CODE-EXP-001`, `CODE-EXT-001` to `CODE-EXT-004`, `CODE-NB-011` to `CODE-NB-014`, `CODE-PROV-003`, `CODE-PROV-007`, `HPC-ENV-003`, `HPC-FLOW-002`, `HPC-PROV-001`) | Exploratory folders and notes, independence check, decisions-log entries; notebook names, outputs, parameters cell, anti-patterns and README route; run directories, `RUNS.tsv`, papermill execution with HTML, sealing and superseding | implemented | `common/workspace/` | Synthetic projects in a temporary Git repository: references from code and notebook code cells, links into `_research/`, missing `.gitignore` entries; duplicate positions, legacy names, outputs kept, repeated upper-case variables and functions, cycles, order violations, `dvc.yaml` against headers; run suffixes, overwrite refusal, interactive writes blocking the seal, read-only files, closed tag list, superseded runs refused, citations of open or superseded runs, changed code hash. Package versions, input checksums and their cache, Slurm job and image fields, `sacct` rows at sealing (a fake `sacct`), `run.call` records and failures, defaults of the `parameters` cell, runs outside `WORK` refused and caches outside `WORK` reported. One real papermill and nbconvert run when both are installed. Globs, environment variables and caches are not detected |
| SCRNASEQ §1.1 (`SC-DATA-004`) | Input layer per step (QC, doublets: `counts`; normalization, pseudobulk: `counts_ambient_corrected` if it exists, else `counts`); integer check for count-based DE; count layers protected from derived output | implemented | `scrnaseq/layers.py` | Objects with deliberately different layers: defaults follow the table, explicit layers honoured; a non-integer corrected layer refused with its name and the remedies (explicit rounding recorded, or `layer="counts"`); derived layers refused on count layers |
| SCRNASEQ §1.3 | Annotation from GTF, stable IDs, marker resolution | implemented | `common/gene_ids.py` | Ensembl/GENCODE versions, PAR suffix, duplicated and missing symbols |
| SCRNASEQ §3 | STARsolo mapping and counting | external | — | — |
| SCRNASEQ §3 | Library QC from STARsolo `Summary.csv` and `Barcodes.stats` (nf-core/scrnaseq layout), comparison across libraries, `uns["library_qc"]` | implemented | `scrnaseq/library_qc.py` | Feature names in rows (`GeneFull_Ex50pAS`), `NoMulti` kept missing, malformed lines, whitelist mismatch, cells vs loaded; MAD = 0 and fewer than 3 libraries not evaluated; nullable flags written to h5ad. Thresholds across libraries are a project default |
| SCRNASEQ §4.1 | CellBender, EmptyDrops_CR | external | — | — |
| SCRNASEQ §4.1–4.2 | Mito by chromosome, nuclear fraction, per-capture MAD flags; mitochondrial fraction on the logit scale with a project floor; top-20-gene fraction; flagged fraction per cluster; minimum MAD for fraction metrics; ribosomal and haemoglobin fractions from the default lists | implemented | `scrnaseq/qc.py` | minimum MAD applied and recorded (nuclei with MAD 0), not applied to log metrics, non-finite values, absolute mito limit, empty ribo/hb group missing (not 0), panels without mito genes; low mito not flagged, cells beyond the MAD threshold but below the floor kept; fractions outside [0, 1] (percentages) refused before the logit; top-20 fraction against a direct computation (sparse and dense), both tails; cluster that loses most cells marked. Inspection thresholds per cluster are a project default |
| SCRNASEQ §4.2 (`SC-QC-017`) | Per-capture Gaussian mixture on log total counts and log genes for bimodal captures: number of components by ICL, populations by minimum weight and spread, Mahalanobis flags in the outer tails only (lower tail removed, upper tail for review with doublets), MAD count and gene flags replaced in evaluated captures; per-capture report and figure | implemented | `scrnaseq/qc.py` (`mixture_outlier_flags`, `plot_mixture_qc`) | Simulated glial and neuronal nuclei: low-quality cells as a cluster or a continuous tail, multiplets, cells in the valley never flagged; a light or a broad component over the low-quality cells not taken as a population (without the condition none is flagged); MAD rule missing them; ICL choosing one component where BIC splits a skewed mode; small captures not evaluated and their MAD flags kept; other metrics kept; non-finite values invalid; reproducible with the seed. Not tested on real captures; with a third population between the modes, recall falls |
| SCRNASEQ §4.2 (`SC-QC-006`) | Default ribosomal and haemoglobin lists (human, mouse; Ensembl IDs) and their builder from HGNC gene groups and HGNC-curated MGI orthologues | implemented | `common/gene_groups.py`, `common/build_gene_groups.py`, `common/data/gene_groups/` | Shipped lists without RPS6K kinases, MRPL/MRPS, HBEGF, HBS1L; metadata present; malformed and duplicated files rejected. Builder, offline with hand-written responses: atomic writes, no overwrite without `--overwrite`, byte-for-byte source snapshot with checksums and identical rebuild with `--from-snapshot`. A networked build is not run in CI |
| SCRNASEQ §4.3 | Scrublet, scDblFinder (R) and optional DoubletDetection; consensus/union; Scrublet thresholds; cluster review; genotype doublets | implemented | `scrnaseq/doublets.py`, `scrnaseq/scdblfinder.R` | Planted doublets; mixed singlets vs true doublets; capture-adjusted rates; input layer refused when SoupX- or decontX-corrected (also by the direct scDblFinder wrapper), warning when such a layer exists before the review; failed automatic Scrublet threshold raised or marked not evaluated; manual thresholds; scDblFinder test skipped without R. The AND/OR combination is a project default |
| SCRNASEQ §5 | Pooled size factors (scranPY; R scran), median factors, log1p | implemented | `scrnaseq/normalization.py`, `scrnaseq/scran_size_factors.R` | Agreement scranPY–R scran on simulated composition differences; equivalence with `normalize_total(target_sum=None)`; invalid factors; default input layer per `SC-DATA-004`; output refused on count layers and on the input layer |
| SCRNASEQ §6 | Number of PCs and robustness to p ± 5 | implemented | `scrnaseq/pc_robustness.py` | Separated clusters vs pure noise; no truncation of the proposal; criteria evaluated recorded, warning when Gavish–Donoho is not evaluated; degenerate spectra and unknown clusters of interest refused |
| SCRNASEQ §7 | Harmony, scVI/scANVI | external | — | — |
| SCRNASEQ §8 | Resolution by subsampling stability; deterministic tree k-NN (`SC-CLUST-004`) and cluster fingerprint (`SC-CLUST-005`) | implemented | `scrnaseq/clustering_stability.py`, `scrnaseq/_clustering.py` | Separated clusters; `knn="tree"` deterministic across BLAS thread counts; does not test stability across donors |
| SCRNASEQ §9 | Marker-dictionary annotation (decoupler ULM) | implemented | `scrnaseq/marker_annotation.py` | Planted markers; ties, unscored cells, index alignment, contradictory signs |
| SCRNASEQ §9 | CellAssign, CellTypist | external | — | — |
| SCRNASEQ §10 | Pseudobulk aggregation and DE per cell type; pseudo-replicate guard; interval, rank and quartile of significance; detectability of genes of interest (equivalence test); global-null diagnostic; minimum-cells diagnostic; units, cells and UMIs per cell type | implemented | `scrnaseq/pseudobulk.py`, `scrnaseq/units.py` | Planted DE gene; numeric covariates kept numeric; absent combinations reported; samples split across units rejected, pooled captures accepted with a donor key; missing unit IDs and IDs that collide as strings (`1`, `"1"`) rejected; no gene passing the filter reported not testable; no finite p-value leaves the global adjustment missing; quartiles only for significant genes; changed, no-change-of-interest, inconclusive and not-tested statuses; few discoveries on null controls; drift of low-cell units. The null diagnostic does not establish FDR control |
| SCRNASEQ §10 | Cell types compared at matched depth (cells per unit, binomial thinning of UMIs) | implemented | `scrnaseq/depth_matching.py` | Cells per unit and mean UMIs per cell matched; counts integer and not above the originals; reproducible; non-integer counts rejected. Does not match composition, ambient RNA or capture efficiency |
| SCRNASEQ §2 | Empirical power of pseudobulk DE over donors × cells, against a held-out reference | implemented | `scrnaseq/empirical_power.py` | Large planted effects recovered; infeasible designs and splits without a testable reference marked. Recall and precision measure agreement with an imperfect reference, not true power or precision: recall tends to be optimistic and precision pessimistic, but neither is a guaranteed bound; every design is a full DE run |
| STATISTICS §10 | Held-out reference splits (disjoint, stratified, seeded) | implemented | `stats/heldout.py` | Disjointness, proportions per stratum, reproducibility, invalid input |
| SCRNASEQ §11 | Count table with explicit zeros (input of DA methods) | implemented | `scrnaseq/abundance.py` | Zeros, manifest with samples that lost all cells; a cell-type list that omits observed types refused unless declared a sub-composition (denominator recorded); manifest values that contradict `obs` refused; imports without pydeseq2. The DA tests (propeller, scCODA, sccomp, Milo) are external |
| SCRNASEQ §12–13 | Cell-cell communication, trajectories, velocity | external | — | — |
| RNASEQ_BULK §4 | Gene tables (nf-core) and tximport `lengthScaledTPM` | implemented | `bulk/counts_io.py`, `bulk/tximport_lengthscaled.R` | Version stripping; library-size preservation in R. No test of isoform-switch length correction yet |
| RNASEQ_BULK §5, §8 | Design-based filter, pydeseq2 with standard table, VST | implemented | `bulk/deseq2.py` | Planted DE genes, threshold test, unused categories, exact coefficients, count validation (exact integers, int64 range, no genes). Agreement with R DESeq2: see tests (skipped without R) |
| RNASEQ_BULK §5 | Gene-length bias diagnostics | implemented | `bulk/length_bias.py` | Planted slope vs none. Diagnostic only; correction (cqn, EDASeq) is external |
| RNASEQ_BULK §7 | Sensitivity to k hidden factors; residual PCs (exploratory) | implemented | `bulk/hidden_factors.py` | Recovery of an unconfounded factor; rank limits; factors actually used. Not qSVA/RUV/SVA (external) |
| RNASEQ_BULK §8 | Global-null permutation diagnostic | implemented | `bulk/fdr_calibration.py` | Null data, invalid p-values, Monte Carlo bound. Does not establish FDR control under alternatives |
| STATISTICS §10 | Permutation within strata, $p=(b+1)/(m+1)$, binomial bound | implemented | `stats/permutation.py` | Strata preserved, same permutations for a seed across `PYTHONHASHSEED` values, non-finite statistics rejected. Two-sided p doubles the smaller one-sided p (SciPy convention): comparing absolute values of $T$ is also valid under exchangeability but matches a two-sided alternative only when the null of $T$ is centred at 0 and roughly symmetric |
| SEX_INFERENCE | Sex calls, homolog ratio, in-silico mixtures | planned | — | — |
| SAMPLE_IDENTITY | Count hashing, correlation outliers, somalier parsing | planned | — | somalier, NGSCheckMate, Picard are external |
| DECONVOLUTION §4–§5 (`DECON-METH-002`, `DECON-VAL-005`) | Closed-simplex NNLS baseline, 1-component open-simplex semi-supervised NMF baseline, Gamma–Multinomial fixed-library-size count (and TPM) perturbation, LODO × bulk-noise/seed stability grid (enforcing unperturbed final predictions), and dual 95% perturbation-interval scatter plot | implemented | `deconvolution/stability.py` | Synthetic complete and LOCTO mixtures (exact NNLS recovery; semi-NMF recovers missing cell-type proportion and profile and beats closed-simplex spillover), exact library-size preservation and overdispersion CV / TV distance calibration on count perturbations, deterministic and non-deterministic stability grids enforcing unperturbed final predictions, ANOVA variance shares, and dual-interval plot. Rectangle, Deconomix, DICEPro, DeconX, BLEND, Bisque, MuSiC, BayesPrism and hspe are external |
| META_ANALYSIS | Per-gene random effects (PM + HKSJ), prediction interval | planned | — | — |
| SPATIAL | Per-section statistics to donor-level test, negative-control FDR | planned | — | — |
| MICROBIAL_PROFILING §5 (`MPROF-DB-004`) | LCA collapse of an accession-to-taxon map; lineages and LCA from `nodes.dmp` | implemented | `microbial/taxonomy.py` | Toy taxonomy: LCA within and across genera and kingdoms, one-taxon accessions kept, cycles refused, unsorted input refused, unknown taxids refused or dropped and counted, command line refuses to overwrite. Not run on a full NCBI dump |
| MICROBIAL_PROFILING §6 (`MPROF-PROF-006`) | KrakenUniq report reader and unique k-mer filter per tier | implemented | `microbial/krakenuniq.py` | Hand-written report: thresholds per tier, explicit threshold, absent rank and unknown tier refused. Thresholds are the starting points of the guide, not calibrated values |
| MICROBIAL_PROFILING §7 (`MPROF-STD-003`, `MPROF-STD-005`) | Three-state count table (count, 0 when not reported, missing when the run failed); host lineage and unclassified removed; reads per million non-host | implemented | `microbial/counts.py` | Failed runs stay missing, not reported is 0, counts for failed runs, non-integer reads and duplicated taxa refused, host clade and taxid 0 removed, zero depth refused |
| MICROBIAL_PROFILING §4 (`MPROF-HOST-004`, `MPROF-HOST-006`) | Host-removal QC table with invariants | implemented | `microbial/qc.py` | Consistent table; the host = non-host bug of a reviewed notebook raises; increasing reads and missing steps reported |
| MICROBIAL_PROFILING §8–9 (`MPROF-QC-003`, `MPROF-CONS-001`, `MPROF-CONS-005`) | Knee-based detection limit with floor fallback; strategy-aware vote; flag score on CLR values | implemented | `microbial/detection.py` | Knee at the start of a low tail; no knee with too few points (floor used, reported); missing runs stay missing; vote by strategy with a required strategy (missing when it did not run); agreement and dispersion flags; CLR scale invariance. Default flag thresholds are placeholders |
| MICROBIAL_PROFILING §10 (`MPROF-CONT-001`, `MPROF-CONT-004`) | Annotation against contaminant genera (Table 1 of Salter 2014, *Cutibacterium*); batch-structured screen | implemented | `microbial/contaminants.py`, `microbial/data/contaminant_genera.tsv` | Listed and unlisted genera; a taxon present only in one batch flagged, a random one not, a ubiquitous one not testable. Chi-square approximation is poor for small expected counts; a flag for review, not a test |
| MICROBIAL_PROFILING §6 (`MPROF-CAL-002` to `MPROF-CAL-006`) | Calibration on synthetic references: whole-genus split, dilution design, truth at a rank, per-library scoring, choice of a setting under a false-positive ceiling | implemented | `microbial/calibration.py` | Same seed gives the same split and design; genera never split; library totals and host-only libraries; out-of-database species counted only when their genus is represented; precision, recall, F1, L1 and false positives per million host reads on hand-computed cases; infeasible ceiling refused, ties go to the strictest. Read simulation is external; thresholds are the study's |
| MICROBIAL_PROFILING §9, §11 (`MPROF-CONS-006`, `MPROF-VAL-001`) | Read-level validation of candidate taxa pooled across samples or per group: `samtools depth` tables summed over BAMs; competitive assignment (own genomes, host, vectors, other taxa, ambiguous); per genome breadth against the Lander-Waterman expectation, share of depth on masked (shared) regions, share in the most covered window, Gini of window depths; status per taxon with the failed criteria | implemented | `microbial/validation.py` | Simulated depth: a genome covered throughout confirmed, a pile-up on a host-shared region and a host-like taxon rejected for the right criteria, too few reads not evaluated; reads on expressed genes spread over the genome pass; BED coordinates (0-based, half-open) against 1-based depth. Thresholds are placeholders to calibrate on the in silico controls; the alignments are external |
| MICROBIAL_PROFILING §3 (`MPROF-CTRL-003`, `MPROF-CTRL-004`) | In silico positive and negative controls with InSilicoSeq: reads of a library of the dilution design split over source records (transcripts) with an optional rRNA share; `--readcount_file` and `iss generate` / `iss model` commands; run with executable check, version log and stderr tail; host pairs drawn from the study's host reads and spiked with mates kept in step; reads per taxon read back from the FASTQ | implemented | `microbial/simulation.py` | Totals and weights of the split, rRNA share, inconsistent inputs refused; both mates counted in the read-count file; missing tool, failure and timeout of a command; reservoir draw of host pairs, mates in step, too few host pairs, files out of step; read names with underscores, foreign and malformed reads. A run of InSilicoSeq 2.0.1 reproduces the design (positive and host-only libraries); skipped without `iss` on PATH (not installed in CI). ART and Polyester are not wrapped |
| RNASEQ_LONGREAD §3–§6 | Basecalling (Dorado), full-length reads (pychopper), alignment (minimap2), discovery (IsoQuant, StringTie, bambu), merging and classification (IsoMatch), curation (SQANTI3) | external | — | — |
| RNASEQ_LONGREAD §7 (`LRRNA-IQC-005`) | Models entering and leaving each curation step by structural category, mono-exonic rows apart, with reclassifications counted (rescue can reassign a category) | implemented | `longread/curation.py` (`attrition_table`) | Hand-built steps: entries (rescue), exits, reclassifications in and out, every row balancing against the previous step; SQANTI3 names and abbreviations; unknown categories, repeated isoforms, zero exons and repeated step names refused |
| RNASEQ_LONGREAD §7 (`LRRNA-IQC-007`) | Median CPM filter with recurrence in at least *k* samples of one group (`robust`, `subgroup`, `below`), denominators recorded; counts per status over several thresholds, optionally per structural category | implemented | `longread/curation.py` (`expression_filter`, `threshold_sensitivity`) | Planted isoforms: robust, restricted to two cases (median 0, kept as subgroup), single sample and one sample in each group (below), exactly 1 CPM (below: strictly above); column totals as default denominators; *k* < 2, groups smaller than *k*, unlisted samples, negative counts and zero libraries refused; robust counts non-increasing with the threshold. The technical filters (`LRRNA-IQC-002`) are not applied here; *k* = 2 and 1 CPM are placeholders until the pilot |
| RNASEQ_LONGREAD §8, §2 (`LRRNA-NOV-007`, `LRRNA-REF-003`) | Query catalogue against a reference at separate levels (locus overlap, shared junction, identical chain, chain with TSS and TES within tolerance; mono-exonic reciprocal overlap apart); highest level per reference | implemented | `longread/catalogue.py` | Hand-built GTFs: ends within and beyond 50 nt, minus-strand TSS, subset chain, junction shifted by 2 nt (junction level exact, chain with 3 nt tolerance), intronic and antisense models, mono-exonic matches and partial overlaps, other contig, unstranded not evaluated; exons unsorted and gzip input; touching exons, mixed strands and missing `transcript_id` refused. Pure Python: 60,000 queries against 200,000 synthetic models in about 4 s; cohort merging is IsoMatch's |
| RNASEQ_LONGREAD §9 | Quantification (oarfish, IsoQuant, bambu) and divided counts in edgeR | external | — | — |
| RNASEQ_LONGREAD §13 (`LRRNA-DRNA-001`, `LRRNA-DRNA-002`) | Tail estimates from the `pt:i` tag (primary alignments), reads labelled used, failed, zero or ceiling (mitochondrial ceiling by contig), density mode per isoform over at least 100 reads, flag near the detection floor; Dorado version check | implemented | `longread/polya.py` | Simulated tails: the mode of fragmented tails stays at the full-length peak while the mean drops; second-peak ratio high for two peaks and low for one; bandwidth equal to R's `bw.nrd0` on hand-computed cases; secondary and supplementary records skipped, missing and negative tags failed; isoforms under 100 used reads not summarized; direct RNA modes near 15 nt flagged; Dorado older than 0.9.0 refused. Ceilings and floors are those of the sources; the direct RNA ceiling is not set |
| HPC §1–2, §4 | Role directories and links, site loader, staging, promotion with manifest; job template | implemented | `hpc/setup_storage.sh`, `hpc/load_site.sh`, `hpc/stage.sh`, `hpc/promote.sh`, `hpc/job.slurm`, `hpc/sites/*.env` | Temporary directories as role roots: links, no replacement of existing directories, local site, checksummed read-only promotion, refusal to overwrite or to copy symbolic links; staging verified by checksum (same size and modification time, different content), path containment for staging and promotion, no `USER` needed, promotion manifest computed on the source and readable like the run, `--dry-run` without side effects, a differing staged replica replaced only with `--overwrite`, symbolic links and empty sources refused. No scheduler in tests; `job.slurm` is only linted |

## Installation and tests

```bash
pip install "agent-coding-guidelines-recipes @ git+https://github.com/alexmascension/agent-coding-guidelines.git@<commit>"
pip install -e ".[scrnaseq,bulk,dev]"  # from a checkout, for development
pytest                                 # R-dependent tests are skipped unless RECIPES_RSCRIPT or Rscript is available
ruff check recipes && ruff format --check recipes
```

R scripts (`*.R`) are shipped inside the package and located with `recipes.common.resources.package_script`. They
need R with scran, scDblFinder, SingleCellExperiment, tximport, Matrix and optparse (and DESeq2 for the concordance
test).

`scranPY` is installed from GitHub at a pinned commit; its distribution name collides with the Bioconductor
`scranpy`, so the two cannot be installed in the same environment.
