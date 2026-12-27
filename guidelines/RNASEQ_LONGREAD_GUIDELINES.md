# Long-read RNA-seq guidelines

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 1.0.2 (2026-12-27)
>
> Key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT** and **MAY** follow RFC 2119. Bracketed keys such as
> `[Pardo-Palacios 2024a]` point to `OMICS_REFERENCES.md`; keys with a dagger point to `STATISTICS_REFERENCES.md`.
> Each rule is followed by its rationale: ***Why*** (mechanism), ***Trade-off*** (cost) and ***Deviate when***
> (situations the rule does not cover; after a MUST rule they are outside its scope, not exceptions to it), where they
> apply.
> A rule without a key word is a default with the force of SHOULD. Rules carry stable identifiers (e.g.
> `LRRNA-ASM-003`); overrides refer to them (`CODING_GUIDELINES.md` §0, rule identifiers).
>
> Each section opens with a *Read when* line that lists the situations that call for it, and each rule opens with a
> bold headline that states what it requires. Use them to decide which sections to read; the full text of a section,
> with its *Why*, *Trade-off* and *Deviate when*, governs.
>
> Numbers attributed to a source are that source's defaults or results under its design (platform, chemistry, tissue,
> depth), not defaults of this guide. A project fixes its own values after a pilot (`LRRNA-DES-008`) and records them
> in *Overrides*.

## 0. Scope and purpose

*Read when:* you decide whether a project or task falls under this guide (RNA read with ONT or PacBio, or a catalogue
or matrix built from such reads), adopt it, choose its companion guides and pipelines, take the short route for
quantification only, or decide what to ask the user before designing the analysis.

* **What this guide covers.** Human and mouse RNA sequenced as long reads: ONT PCR-cDNA, direct cDNA and direct RNA
  (RNA002, RNA004); ONT amplicons and hybridization capture; PacBio Iso-Seq and Kinnex; hybrid long- and short-read
  designs; single cells and nuclei (§16). ONT is the primary platform; PacBio steps are given where they differ. Inputs
  range from raw signal (POD5, FAST5) to BAM, GTF and count matrices, including public data and external catalogues
  (Isopedia, IsoAtlas, GTEx long-read); a reanalysis enters at the section of its input and records the QC it cannot
  reconstruct (`LRRNA-RQC-006`).
* **What it does not cover.** Long-read DNA; short-read-only RNA-seq (`RNASEQ_BULK_GUIDELINES.md`,
  `SCRNASEQ_GUIDELINES.md`); de novo transcriptomes without a genome; microbial profiling
  (`MICROBIAL_PROFILING_GUIDELINES.md`). Fusions (§15) and RNA modifications (§13) have entry rules, not full
  protocols. Long-read spatial, nascent and translational assays follow the QC and end rules here plus their own
  controls [Monzó 2025b].
* **Activation.** Adopt this guide when the project description, the sample manifest, the workflow or the provenance
  of a result shows long-read RNA, including mixed projects, external catalogues and reanalyses from a BAM, a GTF or a
  matrix. The words ONT, Nanopore, PacBio, POD5, minimap2 or StringTie alone do not activate it: check the molecule
  (RNA or DNA) and the assay.

  | Project or task | Routing |
  |---|---|
  | ONT cDNA of brain with matched Illumina RNA-seq | This guide and `RNASEQ_BULK_GUIDELINES.md`; hybrid rules (`LRRNA-ASM-008`) only if the evidence is combined |
  | ONT direct RNA with poly(A) or modification calls | This guide, §13 included; cDNA-only steps skipped |
  | Kinnex of single nuclei | This guide (§16) and `SCRNASEQ_GUIDELINES.md` |
  | A GTF from Iso-Seq and a count matrix, no reads | This guide from §7; raw QC not assessable (`LRRNA-RQC-006`) |
  | ONT DNA plus Illumina-only RNA-seq | `RNASEQ_BULK_GUIDELINES.md` only |

* **Audience and language.** Coding agents and computational biologists with introductory statistics. Command-line
  tools run in a workflow manager (`CODE-PIPE-001`, `HPC_GUIDELINES.md` §5); Python first for tables and figures
  (`polars`, `pydeseq2`, `RNApysoforms`); R packages (bambu, edgeR, DEXSeq, DRIMSeq, satuRn, ggtranscript, PSQAN)
  through scripts (`CODING_GUIDELINES.md` §3).
* **Companion guides.** Copy with `OMICS_REFERENCES.md`, `STATISTICS_GUIDELINES.md`, `STATISTICS_REFERENCES.md` and
  `RNASEQ_BULK_GUIDELINES.md` (its §7 to §9 for differential analysis); `SCRNASEQ_GUIDELINES.md` for cells, nuclei or
  repeated samples per donor; `SEX_INFERENCE_GUIDELINES.md` and `SAMPLE_IDENTITY_GUIDELINES.md`; `HPC_GUIDELINES.md`
  for cluster runs; `DECONVOLUTION_GUIDELINES.md` for cell composition of bulk tissue. This guide keeps only what is
  specific to long reads.
* **Reference practice.** Several defaults follow Mina Ryten's group and collaborators (IsoMatch, Isopedia, IsoAtlas,
  PSQAN, ORFannotate, RAPID, SALRR) [Zheng 2026a; Zheng 2026b; Zheng 2026d; Sethi 2025; García-Ruiz 2026;
  Montgomery 2026; Kouam 2026]; independent benchmarks and reviews decide where they disagree or are silent
  [Pardo-Palacios 2024a; Su 2024; Dong 2023; Chen 2025; Monzó 2025b].
* **Established pipelines** (`CODE-PIPE-001`). No maintained nf-core pipeline covers bulk long-read discovery. SALRR
  (Snakemake, ONT cDNA from POD5 to a cohort catalogue) is the reference implementation [Kouam 2026]; RAPID for
  targeted ONT [Montgomery 2026]; `epi2me-labs/wf-transcriptomes` as an established alternative; `nf-core/scnanoseq`
  for single-cell ONT. `nf-core/nanoseq` has had no release since 3.1.0 (2023). Run a pinned release or commit and
  record deviations (`CODE-PIPE-004`).
* **Priority when rules conflict:** structural validity and artefact control > traceability and reproducibility >
  sensitivity of discovery > speed.
* **Questions the agent MUST ask the user rather than decide** (`CODE-AGENT-001`), unless *Overrides* answers them:
  (1) the objective and unit of interest (`LRRNA-DES-001`); (2) the exact chemistry and kit; (3) whether matched short
  reads, spike-ins, CAGE or 3′-end data, DNA of the same donors or, for modifications, in vitro transcribed controls
  exist; (4) whether the reference annotation is treated as complete; (5) tissue condition (postmortem, degraded, low
  input) and loci with pseudogenes or paralogs of interest; (6) the reference against which novelty will be reported
  (`LRRNA-NOV-001`); (7) the quantifier for differential transcript analyses (`LRRNA-QUANT-002`).
* **Short route for quantification against a fixed catalogue:** `LRRNA-DES-001`, §2 to §5, `LRRNA-ASM-001`, §9 and §10.
  Discovery adds §6 to §8 and §11 to §12.

## 1. Design, protocol and sample preparation

*Read when:* you plan a long-read RNA study or a sequencing batch: objective, protocol (PCR-cDNA, direct cDNA, direct
RNA, Iso-Seq, Kinnex, amplicon, capture), replicates and donors, depth, flow cells and multiplexing, RNA integrity,
postmortem tissue, spike-ins, PCR conditions, or a pilot to fix thresholds and tools.

* `LRRNA-DES-001` **State the objective and the unit of interest before choosing protocol, depth and tools: genes,
  intron chains, transcript ends, full-length isoforms or events.**
  * Objectives: quantification against a fixed catalogue, discovery, DTE/DTU, targeted diagnosis, poly(A) length or
    modifications; record the choice in `PROJECT_CONTEXT.md`. Identification benefits from longer and more accurate
    reads, quantification from more reads [Pardo-Palacios 2024a]; filter stringency follows the objective
    [Pardo-Palacios 2024b].
  * *Example:* two models with identical introns, one starting 120 nt downstream, are one unit for an intron-chain
    question and two for a promoter question (`LRRNA-NOV-002`).
* `LRRNA-DES-002` **Replicate biologically with at least three donors or independent cultures per group; a structure
  seen in a single sample is a candidate, not a finding.**
  * The biological sample is the experimental unit: re-sequencing runs of one library are summed (`BULK-DES-001`);
    samples that share a donor are dependent, and the donor is modelled (`STAT-DES-002`, `SC-DES-005`).
  * *Why:* detection across replicates is bimodal, and single-sample transcripts are mostly novel and lowly expressed
    [Monzó 2025a; Monzó 2025b]; DTU recall rose from four to eight replicates [Lio 2025].
  * *Trade-off:* about one PromethION flow cell per sample [Aguzzoli Heberle 2024].
  * *Deviate when:* a targeted clinical case processed with a pooled control (§14).
* `LRRNA-DES-003` **Choose the protocol for the objective, record kit, chemistry and PCR conditions exactly, and state
  the protocol's known biases.**

  | Protocol | Use for | Known biases |
  |---|---|---|
  | ONT PCR-cDNA (e.g. SQK-PCS114) | Cohort quantification, DTE/DTU, low input; highest yield | Highly expressed genes absorb more reads; some genes amplify incompletely [Chen 2025]; 3′ under-representation [Lane 2026] |
  | ONT direct cDNA | Quantification without PCR (gene–pseudogene pairs) | More RNA, lower yield [Chen 2025] |
  | ONT direct RNA (RNA004) | Native poly(A), modifications, no RT or PCR bias | Lowest throughput; 5′ coverage loss [Lane 2026; Calvo-Roitberg 2024] |
  | PacBio Iso-Seq, Kinnex | Highest per-read accuracy for discovery | Kinnex more truncated than Iso-Seq [Monzó 2025b]; bias against transcripts below 1.25 kb [Wissel 2026] |
  | ONT amplicon (RAPID), capture | Up to about five candidate genes | PCR favours short exon-skipping amplicons [Montgomery 2026] |
  | CapTrap-seq | Capped 5′ ends | Lower yield [Monzó 2025b] |

  * ONT under-detected transcripts above about 5 kb and PacBio those below about 1.25 kb in one benchmark
    [Botta 2026]; DTU calls were largely protocol-specific while gene-level quantification agreed [Lane 2026;
    You 2025]. R2C2, TEQUILA-seq, adaptive sampling and Nano3P-seq are reviewed in [Monzó 2025b].
  * PCR-cDNA: record cycles, extension time and bead ratios and keep them constant; 11–14 cycles with at least 6 min
    of extension limited bias against transcripts above 2 kb [Aguzzoli Heberle 2024]. Automated preparation shortened
    the median aligned read from 2.0 to 1.7 kb and is a batch [Kouam 2026].
* `LRRNA-DES-004` **Plan depth from the objective and check it with saturation curves (downsampling); published depths
  belong to their designs and guarantee nothing.**
  * Reference values: about 10 M high-quality PacBio reads detected about 80% of known isoforms, and rare isoforms
    needed more than 20 M [Monzó 2025b]; 10 M ONT reads recovered more than half of the DTE of the full data
    [Dong 2023]; at least 5 M reads for splicing and DGE/DTE [Gao 2023; Wissel 2026]; 30–35 M aligned reads in
    postmortem cortex, where 20% of the reads found 490 of 1,534 new isoforms [Aguzzoli Heberle 2024]; at least 40 M
    mapped reads in SALRR [Kouam 2026]; at least 100 reads per isoform for poly(A) [Chang 2025]; targeted designs from
    the smallest fraction to detect, by a binomial model [Montgomery 2026].
  * MUST NOT use direct RNA below about 1 M reads per replicate for comparative quantification or DTE/DTU
    [Pardo-Palacios 2024a].
  * *Why:* depth raises sensitivity, not the precision of transcript models [Su 2024; Monzó 2025b].
* `LRRNA-DES-005` **Record RNA integrity, postmortem interval, batches and cDNA size, and match or model them before
  attributing isoform diversity or novel junctions to a condition.**
  * Same fields as `BULK-DES-004`. Vendors recommend RIN above 8 [Monzó 2025b]; ONT direct RNA behaved as undegraded
    above RIN 9.5 and was usable above 7 with correction [Prawer 2023]; SALRR tested RIN 8.2–10 only [Kouam 2026];
    postmortem cortex used short intervals, dissection without thawing and RIN of at least 6, preferably 8–9
    [Aguzzoli Heberle 2024]. Claim no robustness outside the range tested.
  * *Why:* degradation favours short isoforms, moves coverage 3′ and creates ISM models [Prawer 2023; Monzó 2025b];
    mis-splicing rises with age, neurodegeneration and degradation, and novel junctions scale with depth
    [García-Ruiz 2025]. Fully confounded quality and condition cannot be separated (`BULK-HF-001`).
  * *Deviate when:* degraded material is unavoidable: analyse genes or intron chains, model integrity
    (`LRRNA-DE-003`), require orthogonal 5′ evidence, and consider rRNA-depleted short reads in a hybrid design
    (`LRRNA-ASM-008`) [Shinder 2026].
* `LRRNA-DES-006` **Add spike-ins to every library when accuracy, length bias or detection will be assessed; use each
  control only for what it measures.**
  * SIRVs are equimolar and measure detection; ERCC measures quantitative accuracy (SIRV Set 4, 150 ng per 500 ng of
    RNA in [Kouam 2026]); sequins give known DTE and DTU [Dong 2023]. Check compatibility with direct RNA [Chen 2025]
    and lot-specific ERCC artefacts [Aguzzoli Heberle 2024; Chang 2025]. Endogenous single-isoform genes (TUSCO)
    complement synthetic controls [Liu 2026].
  * *Trade-off:* no control covers degradation, abundance and complexity together [Monzó 2025b]. Without controls, use
    replicate concordance and orthogonal evidence, and state that absolute precision is not estimated.
* `LRRNA-DES-007` **Multiplex with barcodes and distribute groups across flow cells and runs; pool equimolarly after
  requantifying cDNA, and record each run.**
  * Up to 24 ONT and 12 PacBio barcodes per run [Monzó 2025b]. Record flow cell type and identifier, active pores at
    start, run length, MinKNOW version and acquisition Q (SALRR: more than 6,500 pores for primary runs, Q 8)
    [Kouam 2026].
  * *Why:* one sample per run confounds run with sample; unequal pools imbalance depth.
* `LRRNA-DES-008` **Run a pilot spanning batches, integrity and depth before fixing tools or thresholds as project
  defaults.**
  * Compare at matched depth a primary method, one alternative and the integration step; record runtime and memory.

  | Question | Minimal comparison | Evidence |
  |---|---|---|
  | Which known transcripts are quantified well? | Reference-restricted IsoQuant versus oarfish | Error on controls, replicate stability, length bias, ambiguous fraction |
  | What does a second assembler add? | IsoQuant, StringTie and their IsoMatch merge | Additional chains with independent support; accuracy on controls; split models; lost ends |
  | Join reads or merge models? | Both on a subset (`LRRNA-ASM-007`) | Subgroup-restricted isoforms, artefacts, memory |
  | Does a novelty claim hold? | Primary versus unified annotation; exact versus tolerant matching; population index without shared donors | Locus, junction, chain and end agreement, reported separately |

  * *Why:* two methods on the same reads measure agreement, not truth; controls, replicates and orthogonal data
    measure accuracy.

## 2. Reference genome and annotation

*Read when:* you choose the genome build or the annotation release, build a unified annotation from GENCODE, RefSeq and
CHESS, decide how to treat pseudogenes or readthrough loci, use MANE, or work with mouse.

* `LRRNA-REF-001` **Use one genome and one annotation release for every step: guided discovery, merging,
  classification, quantification and comparison with short reads.**
  * GRCh38 no-alt analysis set or GRCm39; GENCODE comprehensive (`BULK-REF-001`, `BULK-REF-003`). For novel junctions,
    mask unplaced contigs and the ENCODE blacklist v2.0 [García-Ruiz 2025]; sex-matched references as
    `SEX_INFERENCE_GUIDELINES.md` §4.
  * *Why:* the annotation changes what is novel and how reads are assigned: Ensembl 88 versus 107 changed the number
    of new isoforms [Aguzzoli Heberle 2024]. SALRR discovered with GENCODE v43 and classified with v49 [Kouam 2026],
    so its novelty mixes two releases.
* `LRRNA-REF-002` **Do not mask expressed pseudogenes; partition readthrough loci with duplicated exons by genomic
  overlap before quantifying them.**
  * *Why:* masking sends a pseudogene's reads to its parent gene; GBA1 and GBAP1 share 96% identity
    [Gustavsson 2024]. Long reads still misassigned 10–25% of reads between CLN3 and the readthrough CLN3-NPIPB7
    [Zhang 2024]. Measurement at these loci: `LRRNA-LOC-001`.
* `LRRNA-REF-003` **Classify against the primary annotation and against a unified annotation (GENCODE, RefSeq, CHESS)
  built with IsoMatch; report novelty per reference.**
  * GENCODE v49, RefSeq 110 and CHESS 3.1.3 shared 7.7% of 464,936 merged human models [Zheng 2026d]. Against the
    combined reference, full-splice matches rose from 12.0–13.6% to 18.0% in 119 PacBio transcriptomes
    [Zheng 2026a]: an effect of the reference on the label, not a measure of accuracy. Restrict query and reference to
    primary chromosomes [Zheng 2026c].
  * Recipe: `recipes/longread/catalogue.py` (`compare_by_reference`: the highest level reached against each
    reference, with the levels of `LRRNA-NOV-007`).
* `LRRNA-REF-004` **Use MANE Select as the anchor for display and clinical description, not as the analysis catalogue.**
  * *Why:* restricting analysis to MANE removes the biology that motivated discovery [Zheng 2026c]. MANE transcripts
    are mostly supported by long reads (about 92.8% in Isopedia) [Zheng 2026b], but other reference transcripts can
    lack support: one TP53 transcript had none in 1,035 samples [Zheng 2026d].
* `LRRNA-REF-005` **Mouse: GENCODE M on GRCm39; convert coordinates before querying resources built on GRCm38, and use
  mouse-specific TSS and TES evidence.**
  * The IsoAtlas mouse index uses mm10 and GENCODE M25 [Zheng 2026d]; refTSS and PolyASite guides are
    species-specific. Human and mouse identifiers MUST NOT be mixed (`BULK-SPEC-001`).

## 3. Raw signal, basecalling and read preprocessing

*Read when:* you archive POD5 or FAST5, run or rerun Dorado (model, trimming, poly(A) estimation), run pychopper or
cutadapt, process PacBio Iso-Seq or Kinnex reads, or screen reads for contamination.

* `LRRNA-RAW-001` **Archive every run's raw signal (POD5, FAST5 or BLOW5; PacBio unaligned HiFi BAM) read-only until
  the project closes.**
  * It is an input of record (`CODE-PROV-001`); unaligned BAM as raw format: `CODE-DEPO-002`.
  * *Why:* rebasecalling changes reads, poly(A) estimates and modification calls [Keil 2025; Ghohabi Esfahani 2026].
  * *Trade-off:* several times the size of FASTQ; keep it compressed on cold storage (`HPC_GUIDELINES.md` §1).
* `LRRNA-RAW-002` **Basecall every sample of a comparison with the same Dorado version, model and pore chemistry; SUP
  for discovery, poly(A) and modifications; never FAST.**
  * Record the model string, e.g. `dna_r10.4.1_e8.2_400bps_sup@v5.0.0` with Dorado v1.2.0 [Kouam 2026].
  * *Deviate when:* quantification only, where HAC is acceptable [Botta 2026]. Mixed basecallers, tiers or chemistries
    are a batch variable (`LRRNA-DE-003`).
* `LRRNA-RAW-003` **For cDNA trimmed downstream, basecall with `--no-trim`; add `--estimate-poly-a` when tails will be
  used, and carry the tag to the alignment.**
  * SALRR converts with `samtools fastq -T '*'` and aligns with `minimap2 -y`, which keeps the `pt:i` tail tag
    [Kouam 2026].
  * *Why:* pychopper needs intact primers to orient reads, trim them and split fused reads [Kouam 2026].
* `LRRNA-RAW-004` **Preprocess reads by assay with the tool for the exact kit, and record the fractions retained,
  rescued and discarded.**
  * cDNA: pychopper (SALRR: v2.7.10, `phmm`, kit PCS114, Q ≥ 10, length ≥ 300 nt) [Kouam 2026]; discard reads without
    both primers for high-confidence discovery [Aguzzoli Heberle 2024]. Amplicons: cutadapt per amplicon, at least
    200 nt [Montgomery 2026]. Direct RNA: no pychopper; reads are already sense.
  * PacBio: record the read definition (HiFi consensus, Kinnex segmentation, full-length refinement) with versions; it
    changes read length and truncation [Monzó 2025b; Wissel 2026].
* `LRRNA-RAW-005` **Screen a subset of reads for contamination when sample origin or reagents are uncertain.**
  * SALRR runs FastQ Screen on 100,000 reads [Kouam 2026]. Microbial reads: `MICROBIAL_PROFILING_GUIDELINES.md`.

## 4. Read, alignment and sample quality control

*Read when:* you produce or review per-run and per-sample QC, gene body coverage, spike-in recovery, SQANTI-reads, sex
and identity checks, comparisons with matched short reads, or start from a GTF or matrix without reads.

* `LRRNA-RQC-001` **Report per run and per sample: yield, length (median, N50), quality, mapping rate, and the fractions
  retained, rescued and discarded at each filter, with reasons.**
  * Cramino on BAM or CRAM, NanoPlot or NanoComp, and chopper, which replace NanoStat, NanoFilt and NanoLyse
    [De Coster 2023]; LongReadSum for signal files [Perdomo 2025]; MultiQC [Ewels 2016]. Report gap-compressed
    identity [De Coster 2023].
  * Exclusion follows criteria fixed in advance (`BULK-EXPL-003`).
* `LRRNA-RQC-002` **Plot gene body coverage per sample and relate it, with integrity and full-length fraction, to group
  and batch.**
  * RSeQC `geneBody_coverage.py` [Kouam 2026]; watch U-shaped profiles above 6 kb [Wissel 2026]. The direction of the
    bias differs between PCR-cDNA and direct RNA [Lane 2026]. In postmortem tissue add interval and cell composition.
* `LRRNA-RQC-003` **Align spike-ins first and separately, and report detection and quantitative accuracy per sample.**
  * minimap2 with `--splice-flank=no` to the spike-in reference, unmapped reads to the genome [Kouam 2026]; detection
    with `isomatch bench` [Zheng 2026a]; ERCC accuracy by log–log regression of observed on expected [Kouam 2026].
    Flag failing libraries before samples are merged.
* `LRRNA-RQC-004` **Run multi-sample read-level QC with SQANTI-reads before combining samples.**
  * Structural categories (all reads and reads above 1 kb), non-canonical junctions, intra-priming, RT-switching,
    unique junction chains and sample PCA; an excess of ISM reads indicates degradation [Keil 2025].
* `LRRNA-RQC-005` **Run sex and identity checks before combining samples (`SEX_INFERENCE_GUIDELINES.md`,
  `SAMPLE_IDENTITY_GUIDELINES.md`), excluding RNA-editing sites (REDIportal) from genotype comparisons.**
  * *Why:* against DNA of the same donors, RNA SNP calls had precision 0.38–0.42, and A>G plus T>C changes made up 39%
    of RNA-only calls [Kouam 2026]. Variant calls: `LRRNA-VAR-001`.
* `LRRNA-RQC-006` **When starting from a GTF or a matrix, verify provenance and comparability, and mark raw-read QC as
  not assessable rather than passed.**
  * Record platform, chemistry, annotation release, tool and version, count type and normalization.
* `LRRNA-RQC-007` **Compare with matched short reads at gene level first, and correct short reads for inferential
  variability before calling transcript-level discordance.**
  * SALRR correlated with matched short reads at r = 0.74 for genes [Kouam 2026]; one cell line on two platforms
    correlated less (0.60–0.67) than two cell lines on one platform (0.76–0.83) [Dong 2023]. Short-read transcripts
    are far more over-dispersed [Dong 2023]; corrected with `edgeR::catchSalmon`, Kinnex and Illumina agreed
    [Wissel 2026].

## 5. Alignment and BAM filtering

*Read when:* you run minimap2 on long RNA reads (genome or transcriptome), pass junctions with `--junc-bed`, filter by
MAPQ or flags, prepare BAMs for an EM quantifier, or investigate U12 introns or small exons.

* `LRRNA-ALN-001` **Align with minimap2 in spliced mode with the preset for platform and orientation, pass junctions
  with `--junc-bed` when available, and record the full command.**
  * ONT direct RNA or pychopper-oriented cDNA `-ax splice -uf -k14`; unoriented cDNA `-ax splice -k14`; PacBio
    `-ax splice:hq -uf` [Zheng 2026d; Shinder 2026; Li 2018]. SALRR aligns oriented cDNA with `-ax splice -y`, without
    `-uf -k14` [Kouam 2026]; record the convention. `-y` keeps basecaller tags; add `--MD` when a tool needs it.
  * Junctions come from the annotation or from short reads filtered for systematic errors (EASTR in [Shinder 2026]).
  * *Why:* `-uf` forces the transcript strand and is correct only for sense reads; `-k14` helps short exons. LRGASP did
    not compare aligners and found minimap2 errors during curation [Pardo-Palacios 2024a].
* `LRRNA-ALN-002` **For discovery and genome-based quantification keep primary alignments with a recorded MAPQ; keep
  the unfiltered BAM and report what each filter removed.**
  * SALRR: `samtools view -q 40 -F 2304` [Kouam 2026]; MAPQ ≥ 10 in [Aguzzoli Heberle 2024; Montgomery 2026].
  * *Trade-off:* a strict MAPQ removes evidence at paralogs and pseudogenes (`LRRNA-LOC-001`); measure that loss first.
* `LRRNA-ALN-003` **For transcriptome EM quantifiers keep all alignments grouped by read name: MUST NOT filter to
  primary, filter by MAPQ or sort by coordinate.**
  * oarfish reads `minimap2 -ax map-ont -N 100` output (or uses its own aligner) and the `AS` tag; most long reads have
    secondary alignments and minimap2 breaks ties at random [Zare Jousheghani 2025]. NanoCount likewise
    [Gleeson 2022].
  * *Deviate when:* the quantifier documents another input contract.
* `LRRNA-ALN-004` **When the question depends on U12 introns or small exons, verify their alignments or complement
  minimap2.**
  * minimap2 can turn a GT-AT U12 intron (as in ALG6) into a GT-AG intron plus a deletion, hiding the isoform from
    assemblers [Pardo-Palacios 2024a]. Complement with short-read junctions or uLTRA [Monzó 2025b]; exclude U12
    introns when scoring splice sites with major-spliceosome models such as MaxEntScan [García-Ruiz 2025].

## 6. Discovery, assembly and catalogue construction

*Read when:* you decide whether to assemble, run IsoQuant, StringTie, bambu, FLAIR, TALON or ESPRESSO, choose guided or
unguided discovery, merge models with IsoMatch, join reads or merge models across replicates, run hybrid assembly, or
handle mono-exonic models.

* `LRRNA-ASM-001` **With a fixed catalogue and no discovery question, quantify against it directly; do not assemble.**
  * SALRR's quantification mode runs IsoQuant with `--no_model_construction` and StringTie with `-e` [Kouam 2026].
    Reference-restricted quantifiers outperformed reconstruction tools against short reads [Paniagua 2026].
* `LRRNA-ASM-002` **Guide discovery with the project annotation; run unguided discovery only for annotation-agnostic
  comparisons, and say so.**
  * A better annotation raises true positives in guided mode [Su 2024]; IsoMatch ran StringTie unguided on 1000
    Genomes data to avoid bias towards the annotation [Zheng 2026a].
  * *Trade-off:* guidance changes novelty per tool: guided bambu lost more than half of its sensitivity for
    unannotated SIRVs on direct RNA, while StringTie3 and IsoQuant did not [Shinder 2026].
* `LRRNA-ASM-003` **Default discovery for ONT bulk: IsoQuant and StringTie (`-L`) per sample, filtered by abundance and
  merged with IsoMatch, keeping each model's provenance.**
  * IsoQuant `--data_type nanopore --genedb <gtf> --complete_genedb` [Prjibelski 2023]; StringTie
    `-L -G <gtf> -t -c 2.5 -f 0.05` [Kouam 2026]; StringTie 3 adds handling of poly(A)-priming artefacts
    (`LRRNA-IQC-003`) [Shinder 2026].
  * The pre-merge filter is a recorded, depth-aware parameter: SALRR (commit 03fb579) requantifies StringTie models
    with IsoQuant unique reads and keeps CPM above 1 in both branches [Kouam 2026], a placeholder until calibrated
    (`LRRNA-DES-008`).
  * *Why:* IsoQuant had the best precision in guided ONT discovery [Prjibelski 2023; Su 2024]; StringTie2 was the most
    accurate and bambu the most sensitive for novel isoforms in an ONT benchmark [Dong 2023]; StringTie3 had the
    highest precision at matched sensitivity in its authors' benchmark [Shinder 2026]; tools recover complementary true
    positives [Pardo-Palacios 2024a].
  * *Trade-off:* twice the compute; agreement of two tools on the same reads is not independent validation.
  * *Deviate when:* the pilot justifies one method (`LRRNA-DES-008`); a cohort needs calibrated novelty and integrated
    quantification (bambu, `LRRNA-ASM-004`); incomplete annotation, total RNA or hybrid data (StringTie3,
    `LRRNA-ASM-008`); legacy high-error ONT reads without short reads (ESPRESSO, `LRRNA-ASM-005`).
* `LRRNA-ASM-004` **With bambu, run per-sample read classes and joint discovery, set the novel discovery rate (NDR)
  explicitly, and document what bambu cannot discover.**
  * NDR of at most 0.1, or bambu's recommendation, in well-annotated genomes; 0 for quantification only [Chen 2023].
    bambu reports multi-exon transcripts unless trained [Shinder 2026], misses isoforms that differ only at their ends,
    and drops subset models with `remove.subsetTx = TRUE` [Aguzzoli Heberle 2024]. Its GTF keeps every annotated
    transcript, so detection comes from counts [Dong 2023].
* `LRRNA-ASM-005` **Do not build an annotation from a single tool, nor run tools without error handling on deep, noisy
  ONT data with default settings.**
  * With defaults on deep ONT PCR-cDNA, FLAIR, Cupcake and TALON had the lowest precision [Dong 2023]; LRGASP asks for
    agreement of more than one tool for annotation claims [Pardo-Palacios 2024a]. ESPRESSO corrects noisy junctions
    without short reads, at high cost and without resolving ends [Gao 2023].
* `LRRNA-ASM-006` **Merge per-sample models with IsoMatch (`index`, `merge`, `classify`) and record every tolerance;
  MUST NOT use `stringtie --merge`, gffcompare or TAMA for cohort merges.**
  * Defaults (commit 27f467d): canonical junctions exact (`-d 0 -a 0 -u 0`), non-canonical within 3 nt
    (`-D 3 -A 3 -U 3`), ends within 50 nt with `--terminal-refine both`, mono-exonic reciprocal overlap 0.9
    (`--mono-ovlp 0.9`); optional `--guide-tss` (refTSS) and `--guide-tes` (PolyASite) with a 10 nt flank and their
    releases recorded [Zheng 2026a]. Exact collapse: `--ignore-canonical --terminal-refine none --mono-ovlp 1.0`.
  * Keep `ISOM_SRC` (no `--chop` in the analysis copy), `track.tsv.gz`, `present_absent.tsv.gz`, `merged_params.json`
    and the original models.
  * *Why:* `stringtie --merge` lost 99% of the chains that are subsets of longer ones, StringTie and gffcompare
    collapse alternative ends, gffcompare runs out of memory near 100 inputs and TAMA does not scale beyond about 10
    [Zheng 2026a].
* `LRRNA-ASM-007` **Declare whether reads are joined before reconstruction or per-sample models merged afterwards;
  replicates stay separate for inference in both cases.**
  * Joining reads was generally better for discovering novel isoforms, merging calls often better for well-replicated
    data when novelty was secondary; the best choice depended on the tool [Jetzinger 2026]. SALRR merges per-sample
    calls [Kouam 2026].
* `LRRNA-ASM-008` **Use hybrid assembly (`stringtie --mix`) only with short reads from the same samples, and nascent
  mode when those short reads are rRNA-depleted.**
  * `--nasc` keeps nascent intermediates, tagged, in the GTF; `-N` models them but reports only mature transcripts.
    Hybrid assembly reconstructed long transcripts best and, guided, gained 53.8% precision and 28.8% sensitivity over
    StringTie2; nascent mode adds little on long reads alone [Shinder 2026].
  * Short reads support a junction; they do not show that a model's junctions coexist in one molecule.
* `LRRNA-ASM-009` **Keep mono-exonic models apart in counts and precision estimates, and out of novelty claims without
  end evidence and a repeat check.**
  * Their number varies mainly with the protocol [Zheng 2026a]; the SQANTI3 machine-learning filter does not assess
    them [Pardo-Palacios 2024b]; IsoQuant reports novel ones only with `--report_novel_unspliced` [Shinder 2026]. End
    evidence: `LRRNA-NOV-002`; repeats: `LRRNA-LOC-002`.

## 7. Structural classification, artefacts and curation

*Read when:* you classify models (FSM, ISM, NIC, NNC) with SQANTI3 or IsoMatch, filter intra-priming, RT-switching,
non-canonical junctions or 5′-degraded models, choose a SQANTI3 filter, run rescue, set expression or reproducibility
filters, or judge whether novel junctions are noise.

* `LRRNA-IQC-001` **Classify models with SQANTI categories, and audit filtered or priority sets with SQANTI3 QC using
  all available orthogonal evidence; record tool, version and filter.**
  * FSM, ISM, NIC, NNC, genic, antisense, fusion and intergenic say nothing about complete ends, artefacts or
    translation: 8% of FSM lacked 5′ support, and 11.2% of ISM had CAGE support [Pardo-Palacios 2024b].
  * IsoMatch `classify` scales to cohorts (97.6% agreement with SQANTI3, 100% for FSM) [Zheng 2026a]; SQANTI3 QC takes
    short-read junctions, CAGE or refTSS, PolyASite, poly(A) motifs and the TSS ratio [Pardo-Palacios 2024b].
  * A SQANTI-format table does not show that the SQANTI3 filter ran: SALRR filtered each sample with SQANTI3 rules on
    v43 and classified its cohort with IsoMatch on v49 [Kouam 2026].
* `LRRNA-IQC-002` **Flag technical artefacts with recorded thresholds and keep flagged models apart.**
  * Values in sources: intra-priming with at least 60% A in the 20 nt downstream of the TTS (`perc_A_downstream_TTS`,
    SQANTI3) or above 80% (PSQAN); RT-switching (`RTS_stage`); non-canonical junctions without 3 short reads or other
    independent support; introns outside 25 nt to 1 Mb; anchors below 5–8 nt; TSS ratio of at most 1.5 for a
    5′-degraded model; models outside their gene [Pardo-Palacios 2024b; Sethi 2025; García-Ruiz 2025].
* `LRRNA-IQC-003` **Handle terminal poly(A/T) stretches in assembly explicitly, and record the rule applied.**
  * StringTie3 marks aligned poly(A/T) ends (20 nt scan, windows of at least five A/T with at least 80% A/T),
    discards single-exon alignments with them, trims terminal exons of multi-exon ones, and anchors cleavage sites on
    5 nt bins of at least 20 unaligned tails; this raised ONT cDNA precision by 43% over StringTie2 [Shinder 2026].
  * *Why:* internal oligo(dT) priming creates false 3′ ends and false single-exon transcripts.
* `LRRNA-IQC-004` **Use the SQANTI3 rules filter by default and its machine-learning filter only with 250 true positives
  and 250 true negatives; match stringency to the objective.**
  * Machine-learning filter: probability 0.7; drop the columns that define the training sets (`--remove_columns`) to
    avoid leakage [Pardo-Palacios 2024b]. Without orthogonal training sets, or in a poorly annotated genome, it learns
    the annotation's gaps.
  * Stringency: annotation, machine-learning filter with orthogonal data; rare discovery, permissive filter and
    planned validation; isoform-level differential analysis, consistent detection across samples
    [Pardo-Palacios 2024b].
* `LRRNA-IQC-005` **Run SQANTI3 rescue with the same filter, and count models entering and leaving each step by
  structural category.**
  * Reference QC with `--min_ref_len 0`; rescue reassigned about 89% of artefacts to valid models
    [Pardo-Palacios 2024b]. Table: raw, filtered, rescued, expression-filtered, with mono-exonic rows apart.
  * Recipe: `recipes/longread/curation.py` (`attrition_table`: models per step, category and exon class, with
    entries, exits and reclassifications).
* `LRRNA-IQC-006` **Treat low-support novel partial junctions as splicing noise until recurrence or orthogonal evidence
  shows otherwise.**
  * GTEx had about 14 novel junctions per annotated intron, mostly noise, more at 3′ than at 5′ sites and rising with
    age and disease; nonsense-mediated decay hides part of it in coding genes [García-Ruiz 2025].
* `LRRNA-IQC-007` **Choose expression and reproducibility filters from the data, show the sensitivity of results to
  them, and keep subgroup-restricted candidates apart.**
  * Whole transcriptome: median CPM above 1 across samples on unique-read counts, a depth-dependent value
    [Kouam 2026; Aguzzoli Heberle 2024]. Candidate genes: thresholds from PSQAN detectability curves (GBA1: at least
    0.1% of gene reads in at least 80% of samples, mean at least 0.3%) [Sethi 2025; Gustavsson 2024].
  * A cohort median hides subgroups: an isoform at 30 CPM in two of ten donors has median zero. Also test recurrence
    in at least *k* samples of one group, with *k* recorded, and keep such candidates with per-donor evidence if they
    pass the technical filters.
  * Keep the extended catalogue and the robust subset as separate outputs [Aguzzoli Heberle 2024].
  * Recipe: `recipes/longread/curation.py` (`expression_filter`: robust, subgroup or below, with the denominators
    recorded; `threshold_sensitivity`: counts per status over several thresholds).

## 8. Novelty, recurrence and prioritization

*Read when:* you call or count isoforms as novel, treat ISM models, check transcript ends, query Isopedia or IsoAtlas,
interpret population prevalence, compare with an external catalogue, or choose isoforms for follow-up.

* `LRRNA-NOV-001` **Never report a percentage of novel isoforms without reference and version, novelty definition,
  tolerances, filters and depth; report ISM models apart.**
  * *Why:* 30–70% of isoforms were called novel across 48 publications using different references and definitions
    [Zheng 2026c]; novelty describes the reference, not the transcript.
  * Without independent 5′ evidence an ISM model is possible degradation, not a novel isoform [Pardo-Palacios 2024b;
    Calvo-Roitberg 2024].
* `LRRNA-NOV-002` **Record the evidence for each transcript end apart from the splice chain, with separate tolerances
  for junctions, TSS and TES.**
  * TSS: CAGE or refTSS within about 50 nt, 5′ coverage, integrity; TES: PolyASite or 3′-end data, an upstream poly(A)
    motif, no internal priming [Pardo-Palacios 2024b; Zhang 2024]. Without evidence, report the end as uncertain.
  * For the example of `LRRNA-DES-001`, a promoter question keeps both models and checks integrity, 5′ coverage and
    CAGE.
* `LRRNA-NOV-003` **Before calling a human isoform novel, query a population long-read index (Isopedia, IsoAtlas),
  excluding samples shared with the study.**
  * Isopedia (1,007 human data sets) reduced apparent novelty up to 26-fold; 29 shared samples were excluded when
    re-evaluating GBA1 [Zheng 2026b]. Across three studies, 78.0–94.2% of models were in Isopedia against 41.3–59.5%
    in the unified annotation [Zheng 2026c]. IsoAtlas (1,035 human and 414 mouse samples) takes up to 100 transcripts
    on the web; larger sets go through `isopedia isoform -i <index> -g <gtf> -f 0` [Zheng 2026d].
  * Record index, release and query date. A structure is re-identified when present in at least two samples, and two
    technologies where possible [Zheng 2026b].
* `LRRNA-NOV-004` **Report population support in separate columns: FSM chain, FSM with 5′, 3′ or both ends, direct
  RNA, partial reads and junctions only.**
  * IsoAtlas tiers use ends within 50 nt, one read makes a sample positive, and group prevalence was shown only for
    groups of at least 10 samples [Zheng 2026d]; Isopedia separates exact, tolerant and statistically assigned reads
    [Zheng 2026b].
  * IsoAtlas assigns every compatible ISM read to a novel query without EM: those estimates MUST NOT be summed across
    novel transcripts nor used for prevalence [Zheng 2026d]. Junction support, including Snaptron short reads, does
    not establish the isoform.
* `LRRNA-NOV-005` **Interpret population prevalence as recurrence among indexed samples, a context and not a filter
  equivalent to an allele frequency.**
  * Samples of one donor can appear separately; 29.2% of human samples are blood and 49.3% of mouse samples central
    nervous system [Zheng 2026d]. A tissue-specific isoform is absent elsewhere, and prevalence differs from abundance
    and usage [Zheng 2026c].
  * A truncated query gets FSM support from equally truncated reads; agreement of PacBio and ONT argues against
    platform error, not against shared library artefacts; direct RNA support argues against RT artefacts
    [Zheng 2026d].
* `LRRNA-NOV-006` **Prioritize candidates along five separate dimensions, technical credibility first, and keep a
  support table; do not merge them into one score.** [Zheng 2026c]
  1. *Technical credibility:* read and junction support, evidence per end (`LRRNA-NOV-002`), no artefact (§7).
  2. *Context-specific prevalence:* recurrence in the relevant tissue (`LRRNA-NOV-005`), apart from abundance.
  3. *Reproducibility:* across replicates, cohorts and technologies (PacBio, ONT cDNA, direct RNA).
  4. *Molecular consequence:* frame, premature stop and NMD, domains, UTRs, variants on the same molecules (§11).
  5. *Phenotype or function:* association (not causation), translation, perturbation of vetted candidates.
  * The support table holds reads per sample and donor, strand, junction and end evidence, population tiers, class per
    reference, filters passed, the five dimensions and the reason to keep or drop each candidate.
  * *Why:* deep profiling of 31 risk genes gave 363 novel isoforms [Zheng 2026c]; not every important transcript is
    translated, common or disease-associated.
* `LRRNA-NOV-007` **When comparing with an external catalogue, report locus overlap, shared junctions, identical chain
  and end agreement separately.**
  * *Why:* SALRR counted any gffcompare class other than `u` as overlap with a previous catalogue [Kouam 2026];
    genomic overlap does not make two models the same isoform.
  * Recipe: `recipes/longread/catalogue.py` (`compare_catalogues`, `summarize_levels`; mono-exonic models apart).

## 9. Quantification

*Read when:* you freeze a catalogue and requantify samples, choose a quantifier (oarfish, IsoQuant, bambu, lr-kallisto,
NanoCount, Isosceles), use total, unique or full-length counts, normalize for length, or compare protocols and
platforms.

* `LRRNA-QUANT-001` **Requantify every sample against one frozen, versioned cohort catalogue with one assignment
  policy; MUST NOT compare abundances taken from per-sample GTFs.**
  * Record the checksum of the GTF quantified [Kouam 2026; Aguzzoli Heberle 2024].
* `LRRNA-QUANT-002` **Choose the quantifier by objective; for DTE and DTU default to oarfish with the coverage model
  and bootstraps against the frozen catalogue.**
  * oarfish: `--model-coverage` (halved error in direct RNA) and `--num-bootstraps` (0 by default)
    [Zare Jousheghani 2025]; most efficient on Kinnex [Wissel 2026]; used in independent benchmarks [Botta 2026;
    You 2025]. It needs a transcriptome alignment (`LRRNA-ALN-003`).
  * IsoQuant (SALRR): evidence counts by assignment type, no bootstraps [Kouam 2026; Prjibelski 2023]. bambu: NDR 0 on
    a fixed catalogue [Chen 2023]. Isosceles: bulk, pseudobulk and single cell [Kabza 2024]. lr-kallisto (`k = 63`):
    R10.4.1 SUP or HiFi, and MUST NOT be used on ONT reads with about 10% error or more [Loving 2025]. NanoCount: direct
    RNA only; its defaults MUST NOT be applied to unoriented cDNA [Gleeson 2022]. Salmon `--ont` underperformed
    [Wissel 2026; Gleeson 2022].
  * *Trade-off:* an open project decision: a project following SALRR may keep IsoQuant and record the override.
* `LRRNA-QUANT-003` **Keep total, unique and full-length counts apart, label each output and its ambiguous fraction,
  and build gene counts by summing transcripts.**
  * SALRR assigned 45% of reads uniquely, and 15% spanned the full transcript [Kouam 2026]; IsoQuant needs one unique
    read per isoform [Prjibelski 2023]. bambu's own gene counts include intronic reads [Chen 2023].
* `LRRNA-QUANT-004` **Choose length normalization by platform after checking length bias; MUST NOT apply short-read
  effective-length TPM to ONT counts by default.**
  * TPM compensated short-molecule loss in PacBio but distorted ONT, where CQN or EDASeq reduced length bias
    [Paniagua 2026]; effective-length correction degraded ONT accuracy unless error was uniform and below about 2%
    [Chen 2025; Loving 2025]. Differential tools take counts (`BULK-QUANT-004`); checks as `BULK-NORM-003`.
* `LRRNA-QUANT-005` **Make no quantitative claim below about 1–2 CPM, and report unique or full-length support for
  isoforms nested inside longer ones.**
  * Error rose sharply at low abundance in every tool, and EM misassigned nested spike-ins [Chen 2023;
    Pardo-Palacios 2024a; Wissel 2026].
* `LRRNA-QUANT-006` **Do not compare abundances across protocols or platforms without modelling the protocol or
  platform.** [Chen 2025; Dong 2023; Lane 2026; Wissel 2026] Platform effects: `LRRNA-RQC-007`.

## 10. Differential expression, transcript usage and enrichment

*Read when:* you run DGE, DTE or DTU on long-read counts (DESeq2, edgeR, limma-voom, DEXSeq, DRIMSeq, satuRn), choose
covariates or filters, propagate quantification uncertainty, report usage changes, analyse time courses, or run
enrichment.

* `LRRNA-DE-001` **Run DGE, DTE and DTU as distinct analyses and report each; isoform switches can leave gene
  expression unchanged.**
  * Definitions in `BULK-TX-001` [Xu 2025; Aguzzoli Heberle 2024; Gleeson 2022]. A change in one transcript (S1), a
    shift among several (S2) and a switch of the dominant isoform (S3) are detected differently by each method
    [Lio 2025].
* `LRRNA-DE-002` **Analyse counts within the framework of `RNASEQ_BULK_GUIDELINES.md` §7 to §9; for DTE use DESeq2,
  edgeR quasi-likelihood or limma-voom, not NOISeq.**
  * Models take counts, never TPM, CPM or NFLR (`BULK-QUANT-004`). On long reads the three had similar sensitivity and
    false discovery control, and NOISeq the highest FDR [Dong 2023]. Filters: `filterByExpr`, or at least 10 counts in
    at least 3 samples [Dong 2023].
* `LRRNA-DE-003` **Include integrity, batch, flow cell, basecaller and library method as covariates, or show that they
  are balanced across groups.** [Monzó 2025b] (`BULK-HF-001`)
* `LRRNA-DE-004` **Propagate quantification uncertainty in DTE and DTU: oarfish bootstraps into edgeR divided counts,
  as `BULK-TX-002`.**
  * Use the edgeR importer if the installed version has one; otherwise convert as for Salmon [Baldoni 2023;
    Baldoni 2025]. Without bootstraps (IsoQuant counts), filter more strictly and say so.
* `LRRNA-DE-005` **Treat DTU as method-dependent: pair a conservative and a sensitive method, test genes before
  transcripts, and report the intersection as primary.**
  * *Why:* on long reads DEXSeq, DRIMSeq and satuRn exceeded 0.2 FDR on spike-ins while edgeR `diffSpliceDGE` kept it
    below 0.05 with the lowest power, and only 14.4% of DTU transcripts agreed between ONT and Illumina [Dong 2023];
    the review recommends several tools and their intersection [Monzó 2025b].
  * Default pair: edgeR `diffSpliceDGE` on divided counts [Baldoni 2025] with DEXSeq, DRIMSeq or satuRn; the union is
    exploratory. Test genes first (stageR [Love 2018] or `DEXSeq::perGeneQValue`): genes were identified more reliably
    than the switching transcript [Lio 2025], and ranking is evaluated apart from FDR control [Zhang 2026].
  * Report the usage change in percentage points with the gene's coverage; at least 10 points is a common minimum
    [Xu 2025].
  * *Deviate when:* time courses: Spycone rather than TSIS, which over-called lowly expressed switches [Lio 2025].
* `LRRNA-DE-006` **Filter before DTU with recorded thresholds, keeping only genes with at least two expressed
  isoforms.**
  * Transcripts with at least 10 counts in at least 3 samples and genes with at least 10 in every sample [Dong 2023];
    two isoforms above the expression threshold [Aguzzoli Heberle 2024]. Prefiltering lowly used isoforms improves
    false discovery control [Soneson 2016b].
* `LRRNA-DE-007` **Check power before reporting DTU or pathway results; with six or fewer samples per group report
  them as exploratory.** [Aguzzoli Heberle 2024]
* `LRRNA-DE-008` **In noisy ONT data, do not call DTU between alternative 5′ or 3′ splice sites 10 nt or less apart
  without orthogonal support.** [Tang 2020b; Xu 2025]
* `LRRNA-DE-009` **For enrichment, test detection against gene length in the data before applying a short-read length
  correction such as goseq.**
  * Full-length reads remove the fragment advantage of long genes [Tang 2020b], but long-read protocols have their own
    length biases (`LRRNA-DES-003`); `BULK-ENR-003` applies when a bias is present.

## 11. Molecular consequence, functional annotation and visualization

*Read when:* you predict ORFs, CDS and UTRs, uORFs or nonsense-mediated decay, analyse consequences of isoform switches,
rank isoforms within genes (PSQAN, NFLR), use mouse counterparts, or plot isoform structures and usage.

* `LRRNA-FUN-001` **Annotate ORFs, CDS, UTRs, Kozak context, uORFs and NMD into the GTF with ORFannotate (or SQANTI3's
  ORF prediction), recording the CPAT model and cut-off.**
  * Species-specific CPAT model, Kozak −6 to +4, non-overlapping uORFs, NMD by the 50–55 nt rule, top alternative ORFs
    in FASTA [García-Ruiz 2026]. Consequences of switches for domains and UTR features: IsoformSwitchAnalyzeR or
    tappAS [Monzó 2025b].
* `LRRNA-FUN-002` **Keep predicted consequence, evidence of translation and experimental function as separate claims.**
  * An isoform predicted as an NMD target was detected as protein [Zhang 2024]. Ribo-seq and proteomics show
    translation, perturbation shows function, and a variant is read in the isoforms where it lies [Zheng 2026c].
* `LRRNA-FUN-003` **Rank isoforms within genes by normalized full-length reads (NFLR) and PSQAN categories; never use
  NFLR alone for differential expression.**
  * Seven categories (coding known complete or alternative ends, coding novel, NMD known or novel, non-coding known or
    novel). APPRIS principal isoforms carried on average about 51% of their gene's reads [Sethi 2025].
  * *Why:* a within-gene proportion discards depth [Sethi 2025].
* `LRRNA-FUN-004` **For each priority gene, show absolute reads, within-gene fraction, threshold sensitivity, exon
  structure with MANE highlighted, junctions, ends and per-donor support.**
  * RNApysoforms in Python [Aguzzoli Heberle 2025]; ggtranscript in R (`shorten_gaps()`, `to_diff()`,
    `geom_junction()`) [Gustavsson 2022]; IGV sashimi plots of reads carrying the complete chain within 20 nt
    [Kouam 2026].
* `LRRNA-FUN-005` **Before using a mouse model for a human isoform, check that a supported counterpart exists in the
  relevant mouse tissue.**
  * IsoAtlas links reference human and mouse transcripts (ExTraMapper scores, no threshold; novel models unmapped)
    [Zheng 2026d].

## 12. Orthogonal validation

*Read when:* you plan or report validation of novel isoforms, ends or junctions: CAGE, PolyASite, short-read junctions,
other long-read data sets, RT-PCR or RT-qPCR, proteomics.

* `LRRNA-VAL-001` **Plan validation by level (ends, junctions, other data sets, RT-PCR, proteomics) and report the level
  each claim reached; short reads support junctions, not isoforms.**
  * Ends: refTSS, FANTOM5 CAGE or H3K4me3; PolyASite, 3′-end sequencing and poly(A) motif. Junctions: at least 3
    uniquely aligned short reads, Snaptron, SpliceVault, RJunBase. Other data: GTEx long-read [Glinos 2022] and
    population indexes (`LRRNA-NOV-003`) [Pardo-Palacios 2024b; Aguzzoli Heberle 2024; Zheng 2026d].
  * BUSCO duplication is not a QC metric for an isoform catalogue: it counts isoforms of one gene as duplicated genes
    [Monzó 2025b].
* `LRRNA-VAL-002` **For RT-qPCR, check primer specificity against the unfiltered extended transcriptome, and use
  2^−ΔCt, not 2^−ΔΔCt, for relative abundance within a gene.**
  * Reference gene stable in the tissue (CYC1 in postmortem brain) [Aguzzoli Heberle 2024].
* `LRRNA-VAL-003` **For proteomic support, re-verify peptide uniqueness against the search database and by blastp
  against RefSeq, and require more than five unique spectra.** [Aguzzoli Heberle 2024; Gustavsson 2024]

## 13. Poly(A) tails, direct RNA and RNA modifications

*Read when:* you estimate poly(A) tail length (cDNA or direct RNA), summarize tails per isoform, call m6A,
pseudouridine or other modifications from direct RNA, or choose controls for modification calls.

* `LRRNA-DRNA-001` **Estimate tails with Dorado `--estimate-poly-a` (0.9.0 or later) and summarize each isoform's
  tails by their density mode (`maxpeak`) over at least 100 reads.**
  * *Why:* tails are bimodal through fragmentation, so mean and median mislead; Dorado before 0.5.3 had severe errors;
    tailfindr does not read Dorado output from POD5 [Chang 2025].
  * Recipe: `recipes/longread/polya.py` (`summarize_tails` with `LRRNA-DRNA-002`; `check_dorado_version`;
    `tails_from_sam` reads the `pt:i` tag).
* `LRRNA-DRNA-002` **Exclude failed, zero and ceiling tail estimates, and do not read tails near the detection floor as
  deadenylation.**
  * cDNA in SALRR: ceilings 400 nt nuclear and 250 nt mitochondrial, floor about 6 nt [Kouam 2026]. Direct RNA: the
    adapter sets a floor near 10 nt; peaks below 10–20 nt need 3′ degradation ruled out [Chang 2025].
* `LRRNA-DRNA-003` **MUST NOT transfer RNA002 heuristics for modifications (U-to-C mismatches) to RNA004 data.**
  [Ghohabi Esfahani 2026]
* `LRRNA-DRNA-004` **Before reporting modified sites, mask genomic variants, subtract the false-positive rate of an in
  vitro transcribed control, and set coverage and occupancy minimums.**
  * Dorado SUP; variants from matched DNA (Clair3); per-9-mer subtraction of the IVT control; at least 20 valid reads
    and 20% adjusted occupancy; no other putative site within 5 nt. These kept false positives below 10^-4 per site
    [Ghohabi Esfahani 2026].
* `LRRNA-DRNA-005` **Report each modification type with its maturity: m6A and pseudouridine with IVT controls; m5C,
  inosine and 2′-O-methylation only with orthogonal validation.**
  * Jaccard overlap with orthogonal maps: m6A 68%, pseudouridine 76%, m5C 27%, inosine 22% [Ghohabi Esfahani 2026].

## 14. Targeted long reads and clinical splicing

*Read when:* you analyse amplicon or capture long-read RNA of candidate genes (RAPID), assess a splice variant of
uncertain significance, design primers on an expressed isoform, set display thresholds, or reclassify a variant with
RNA evidence.

* `LRRNA-TGT-001` **For candidate-gene questions use amplicon (RAPID) or capture designs with a pooled control processed
  in parallel; the control gives context, not between-donor variance.**
  * RAPID: PAXgene blood, NEBNext low input, Native Barcoding Kit 24 V14, MinION R10, cutadapt, minimap2, StringTie
    merge, comparison with GENCODE and MANE, commercial pooled leukocyte control [Montgomery 2026]. Capture:
    RepeatMasker-filtered 120-mer probes over exons and introns (intronic density 0.2×), Iso-Seq [Gustavsson 2024].
    Parameters tuned on PacBio targeted data need new justification on ONT [Gustavsson 2024; Evans 2024].
* `LRRNA-TGT-002` **Check that the gene is expressed in the accessible tissue, and design primers on the isoform
  expressed there, not necessarily MANE.** [Montgomery 2026]
  * *Example:* SLC39A4, whose MANE transcript is not the one expressed in blood [Montgomery 2026].
* `LRRNA-TGT-003` **Set display thresholds from detectability curves: 5% of the gene's reads, 1% for highly spliced or
  NMD-sensitive loci; they are not inference thresholds.** [Montgomery 2026]
* `LRRNA-TGT-004` **Read as evidence a case-only transcript, loss of a control isoform, and reduction or escape from
  NMD, correcting proportions for PCR length bias.**
  * Case-only: absent from controls, GENCODE, GTEx and population indexes (`LRRNA-NOV-003`); PCR favours short
    exon-skipping amplicons [Montgomery 2026].
  * *Example:* in CSF1R, a case-only exon-skipping isoform (about 63% of transcripts) with a last-exon stop predicted to
    escape NMD supported reclassification to likely pathogenic [Wade 2026].
* `LRRNA-TGT-005` **Apply ACMG and ACGS criteria so that RNA evidence replaces the in silico splice prediction and is not
  counted again as functional evidence.**
  * PVS1 (RNA) at strong level replaces SpliceAI-based PP3 and is not added to PS3 [Montgomery 2026; Wade 2026].
* `LRRNA-TGT-006` **MUST NOT call nucleotide variants from targeted RNA reads; confirm them in DNA.** [Montgomery 2026]

## 15. Difficult loci and fusions

*Read when:* you analyse genes with pseudogenes or paralogs, repeat-rich novel transcripts, mitochondrial transcripts,
or fusion transcripts.

* `LRRNA-LOC-001` **At gene–pseudogene and paralog loci, compare long- and short-read quantification and measure the
  effect of MAPQ filtering before reporting.**
  * More than half of GBA1 short reads also map to GBAP1 [Gustavsson 2024]; pseudogenes show more isoform diversity
    and lower expression [Zheng 2026b]. Readthrough loci: `LRRNA-REF-002`.
* `LRRNA-LOC-002` **Flag novel transcripts rich in repeats or transposable elements, and mono-exonic models overlapping
  them.** [Chen 2025; Su 2024]
* `LRRNA-LOC-003` **Quantify spliced mitochondrial isoforms from full-length counts only, and report processing
  intermediates and multi-gene chains apart.**
  * Polycistronic reads inflate spliced mitochondrial isoforms in EM counts; one study required a median above 40
    full-length reads [Aguzzoli Heberle 2024]. SALRR's 103 mitochondrial models were mostly multi-gene chains and
    antisense models [Kouam 2026].
* `LRRNA-LOC-004` **For isoform-level fusions, detect breakpoints with a fusion caller, then reconstruct and quantify
  fusion isoforms on synthetic fusion contigs.**
  * JAFFAL then bambu [Chen 2025]; Isopedia's fusion mode for recurrence across samples, e.g. normal against tumour
    [Zheng 2026b]; other callers in [Monzó 2025b]. This is an entry rule, not a full protocol.

## 16. Single-cell and single-nucleus long reads

*Read when:* you process long-read single-cell or single-nucleus RNA, assign barcodes and UMIs, discover or quantify
isoforms per cell type, or test differential usage between cell types.

* `LRRNA-SC-001` **Assign barcodes and UMIs with a dedicated tool, deduplicate UMIs, and report barcode, UMI, gene and
  isoform steps separately.**
  * BLAZE without a short-read whitelist [You 2023], `nf-core/scnanoseq`, or barcodes from paired short reads
    (Sicelore) [Lebrigand 2020]; a benchmark scored these steps separately [Hamraoui 2026]. Cell QC:
    `SCRNASEQ_GUIDELINES.md` §4.
* `LRRNA-SC-002` **Discover isoforms on pseudobulk, and treat transcripts seen only in single-cell data as false until
  bulk data support them.**
  * Truncation creates models that simple filters miss [Botta 2026; You 2025]; StringTie3 assembles pooled reads
    and quantifies each cell against that assembly [Shinder 2026].
* `LRRNA-SC-003` **Keep the donor as the replicate unit in differential analyses (pseudobulk), as `SC-DES-005`.**
* `LRRNA-SC-004` **Expect lower sensitivity in nuclei and limits of 3′ or 5′ kits for transcript-level questions.**
  * Nuclei gave fewer assigned reads and more doublets [You 2025]; tag kits limit isoform resolution
    (`SC-QUANT-002`). Quantify with oarfish [Botta 2026] or Isosceles [Kabza 2024].
* `LRRNA-SC-005` **For usage between cell types, satuRn favours recall and DTUrtle precision; prefer DTUrtle in
  unbalanced designs, and do not aggregate cells into meta-cells.**
  * In simulations, satuRn reached recall 0.86 against 0.70, with precision near 0.75 against near 1; meta-cells of
    unbalanced data gave precision 0.5 and recall 0.1 [Lio 2025].

## 17. Variants and allele-specific expression

*Read when:* you call variants from long-read RNA, use RNA genotypes for identity or phasing, filter RNA-editing sites,
or test allele-specific isoform expression.

* `LRRNA-VAR-001` **Use variant calls from long-read RNA only as supporting evidence, filter known editing sites, and
  benchmark them against DNA from the same donors.**
  * Clair3-RNA (`ont_r10_dorado_cdna`) with REDIportal tags and PASS at QUAL ≥ 8, depth ≥ 4 and allele fraction
    ≥ 0.08: only 58–64% of DNA SNPs had enough RNA coverage, recall was 0.78–0.84 and precision 0.38–0.42 [Kouam 2026].
* `LRRNA-VAR-002` **Test allele-specific isoform expression on variants phased within the same reads, reporting
  heterozygous sites and their coverage per donor.**
  * Tools: LORALS, FLAIR2, IsoLaser, RPVG [Monzó 2025b].

## 18. What to report

*Read when:* you write the methods, results or supplementary tables of a long-read RNA analysis, or check that it can
be reproduced from the report.

In addition to `STATISTICS_GUIDELINES.md` §12 and `RNASEQ_BULK_GUIDELINES.md` §12:

1. `LRRNA-REP-001` **Samples, library and run:** manifest (donor, tissue, RIN or DV200, postmortem interval, sex,
   batch, manual or automated library), objective, replicates; kit, chemistry, input, PCR cycles and extension,
   spike-ins, flow cell and starting pores, run length, MinKNOW version, barcodes.
2. `LRRNA-REP-002` **Basecalling and preprocessing:** signal format, basecaller version and model, trimming, poly(A)
   estimation, pychopper or cutadapt settings, fractions retained, rescued and discarded.
3. `LRRNA-REP-003` **Quality control:** per-run and per-sample table (`LRRNA-RQC-001`), spike-ins, gene body coverage,
   SQANTI-reads, sex and identity, QC not assessable.
4. `LRRNA-REP-004` **Reference and alignment:** genome, single annotation release, minimap2 command, junction source,
   MAPQ and flag filters and what they removed.
5. `LRRNA-REP-005` **Catalogue and curation:** tools, versions and parameters of each branch, joining strategy, IsoMatch
   parameters file, classification tool and reference, SQANTI3 filter and rescue, counts per step and category
   (mono-exonic apart), expression and PSQAN thresholds, checksum of the GTF quantified.
6. `LRRNA-REP-006` **Novelty:** references and versions, novelty definition, tolerances, population index and release,
   shared samples excluded, support tiers, prioritization of featured candidates.
7. `LRRNA-REP-007` **Quantification and differential analyses:** quantifier, bootstraps, count types, ambiguous
   fraction, normalization; DGE, DTE and DTU methods, filters, design, contrasts, FDR, agreement between DTU methods,
   effect sizes and gene coverage.
8. `LRRNA-REP-008` **Function, specialized assays and validation:** ORF tool and model, NMD rule, poly(A) exclusions,
   modification controls, ACMG and ACGS criteria, validation level of each claim.
9. `LRRNA-REP-009` **Deliverables:** manifest, versions, loss report per stage, original and curated GTF with
   equivalences, count matrices with denominators, support table (`LRRNA-NOV-006`), log of filters, rescues and class
   changes, panel per priority gene (`LRRNA-FUN-004`).

## 19. Implementation

*Read when:* you pick the tool for a long-read RNA step.

| Task | Default | Alternatives |
|---|---|---|
| Basecalling | Dorado (SUP) | — |
| QC | Cramino, NanoPlot or NanoComp, RSeQC, MultiQC; SQANTI-reads | LongReadSum, pycoQC |
| Preprocessing | pychopper; cutadapt for amplicons | Restrander (not reviewed) |
| Alignment | minimap2 | uLTRA for small exons |
| Discovery | IsoQuant and StringTie (≥ 3) | bambu; ESPRESSO for legacy noisy ONT |
| Merge and classification | IsoMatch | SQANTI3 QC for priority sets |
| Curation | SQANTI3 filter and rescue; PSQAN for candidate genes | — |
| Quantification | oarfish (inference); IsoQuant (evidence counts) | bambu, Isosceles, lr-kallisto, NanoCount (direct RNA) |
| Function | ORFannotate | SQANTI3 ORFs; IsoformSwitchAnalyzeR, tappAS |
| Population context | Isopedia (command line), IsoAtlas (web) | GTEx long-read; Snaptron, SpliceVault for junctions |
| DGE and DTE | `pydeseq2`; edgeR quasi-likelihood on divided counts (R) | DESeq2, limma-voom |
| DTU | edgeR `diffSpliceDGE` with DEXSeq, DRIMSeq or satuRn; stageR | Spycone for time courses; DTUrtle and satuRn for single cell |
| Visualization | RNApysoforms (Python) | ggtranscript (R), IGV |
| Single-cell barcodes | BLAZE, `nf-core/scnanoseq` | FLAMES, Sicelore |
| Fusions and variants | JAFFAL then bambu; Clair3-RNA | LongGF, CTAT-LR-fusion; LORALS, FLAIR2 |
| Poly(A) and modifications | Dorado | Callers reviewed in [Monzó 2025b] |
| Pipelines | SALRR (bulk ONT), RAPID (targeted ONT) | `epi2me-labs/wf-transcriptomes`, `nf-core/scnanoseq` |
