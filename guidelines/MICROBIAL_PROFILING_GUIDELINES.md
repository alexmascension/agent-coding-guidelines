# Microbial profiling of host RNA-seq leftovers: guidelines

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 2.0.5 (2026-12-27)
>
> Key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT** and **MAY** follow RFC 2119. Bracketed keys such as
> `[Salter 2014]` point to `OMICS_REFERENCES.md`; keys with a dagger, e.g. `[Gloor 2017†]`, point to
> `STATISTICS_REFERENCES.md`. Each rule is followed by its rationale: ***Why*** (mechanism), ***Trade-off*** (cost) and
> ***Deviate when*** (situations the rule does not cover; after a MUST rule they are outside its scope, not exceptions
> to it), where they apply.
> A rule without a key word is a default with the force of SHOULD. Rules carry stable identifiers (e.g.
> `MPROF-CTRL-001`); overrides refer to them (`CODING_GUIDELINES.md` §0, rule identifiers).

## 0. Scope and purpose

*Read when:* you adopt this guide, decide whether a microbial analysis falls under it (host RNA-seq leftovers rather
than metagenomics, amplicons, diagnostics or host DNA), choose its pipelines, or decide what to ask the user.

* **What this guide covers.** Taxonomic profiling of the **non-host reads left over from host RNA-seq**: the reads
  of a human (or other host) RNA-seq library that do not align to the host after host removal. Typical inputs are
  bulk RNA-seq of tissues (including postmortem tissue), total RNA-seq of biofluids and extracellular vesicles (EVs),
  small RNA and extracellular RNA (exRNA) libraries, and RNA-seq of cell lines.
* **What it does not cover.** It is not a guide for any other kind of microbial sequencing:
  * shotgun metagenomics or metatranscriptomics of microbial communities (stool, oral, skin, environmental samples),
    where microbes dominate the library;
  * 16S or ITS amplicon sequencing;
  * clinical diagnostic metagenomic sequencing of a single patient (e.g. cerebrospinal fluid in encephalitis
    [Wilson 2019b]), which has its own validation framework;
  * single-cell and spatial host data (`SCRNASEQ_GUIDELINES.md`, `SPATIAL_GUIDELINES.md`);
  * non-host reads of host DNA sequencing (WGS, WES). Their contamination problems are shared [Ge 2025], but the
    biology differs (no transcription, no poly(A) selection); rules MAY be borrowed with an override.
* **Why a separate guide.** In host RNA-seq the microbial signal is a by-product. The library is dominated by host
  RNA, the microbial fraction is a low-biomass sample by construction, and reagent, water and laboratory
  contaminants are read as signal [Salter 2014; Lusk 2014; Strong 2014]. Unmapped reads of human RNA-seq come from
  many sources, microbial reads among them [Mangul 2018]. A published cancer-microbiome analysis built on such reads
  was retracted after a reanalysis [Poore 2020; Poore 2024; Gihawi 2023]. The rules below aim at claims that survive
  that kind of reanalysis.
* Copy with `OMICS_REFERENCES.md`, `STATISTICS_GUIDELINES.md` and `STATISTICS_REFERENCES.md`. Related guides:
  `RNASEQ_BULK_GUIDELINES.md` (the host analysis that produces the leftovers), `CODING_GUIDELINES.md` §12
  (established pipelines, `CODE-PIPE-001` to `CODE-PIPE-005`), `HPC_GUIDELINES.md` (database builds and profiling
  on clusters), `SAMPLE_IDENTITY_GUIDELINES.md` (sample swaps; genotype contamination is a different problem).
* Other tools for microbial reads in host sequencing data exist (PathSeq and GATK PathSeq [Kostic 2011; Walker 2018],
  DecontaMiner [Sangiovanni 2019], Pathonoia [Liebhoff 2023]); the Kraken suite has a step-by-step protocol
  [Lu 2022]. The rules below apply whichever tool is used.
* Established pipelines (`CODE-PIPE-001`): nf-core/createtaxdb for database builds and nf-core/taxprofiler
  [Stamouli 2023] for profiling, run at pinned releases; taxpasta [Beber 2023] for standardized tables.
* Priority when rules conflict: **validity of a detection or association claim > transparency of what was done >
  sensitivity > convenience**.
* Questions the agent MUST ask the user rather than decide (`CODE-AGENT-001`): the claim type (§1), the parameter tier
  (§6), the objective and false-positive ceiling of the calibration (§6), the consensus strategy (§9), and the filters
  run as sensitivity analyses (§9).

## 1. Claims and interpretation

*Read when:* you plan what a microbial analysis of host RNA-seq will claim, interpret or write up microbial reads as
detection, association or presence, or work with blood, brain, postmortem or tumour tissue.

* `MPROF-CLAIM-001` **State the claim type before profiling.** (a) Technical QC: contaminants, mycoplasma, sample
  swaps, reagent signatures. (b) Association: a taxon's reads differ between conditions. (c) Presence: a microbe is
  in the tissue or fluid. Each type needs the evidence of the previous ones plus its own (§11).
  * *Why:* the same table of assigned reads supports (a) easily, (b) only after contamination and batch are handled,
    and (c) only with evidence from outside sequencing. Mixing the three is how low-biomass findings fail
    [Kennedy 2023; Gihawi 2023].
  * *Trade-off:* a study that wanted (c) may end with (b) or (a).
* `MPROF-CLAIM-002` **Reads assigned to a taxon MUST NOT be reported as evidence of living or resident microbes.** A
  claim of presence needs orthogonal, non-sequencing evidence with its own controls (imaging, culture, targeted
  assays).
  * *Why:* nucleic acids travel without cells, survive in reagents and are introduced during handling; reviews of
    low-biomass studies and of the brain-microbiome question reach the same conclusion [Fierer 2025; Bedarf 2021;
    Link 2021].
* `MPROF-CLAIM-003` **Treat blood and brain as tissues with a sceptical prior.** In 9,770 healthy individuals,
  84% had no microbial species detected in blood and the rest a median of one [Tan 2023]. Brain findings
  conflict [Branton 2013; Alonso 2019; Bedarf 2021], as do viral findings in Alzheimer's disease [Allnutt 2020].
  * *Why:* a prior of absence sets how much evidence a positive result needs.
* `MPROF-CLAIM-004` **Postmortem tissue: record postmortem interval, agonal state and storage**, and model them when
  they vary across samples [Javan 2016; Pechal 2018].
  * *Why:* microbial reads in postmortem tissue change with time after death and with handling, independently of
    disease.
* `MPROF-CLAIM-005` **Keep the cancer-microbiome debate in view as a record of failure modes.** A reanalysis found
  that human reads had been assigned to microbes and that a normalization step had created signal [Gihawi 2023];
  the original article was retracted [Poore 2020; Poore 2024]; its authors later reported signatures that persisted
  under stricter host depletion [Sepich-Poore 2024]; a whole-genome reanalysis found far less microbial content than
  reported earlier [Ge 2025]. Other tumour-microbiome studies used other data types and controls [Nejman 2020; Dohlman 2021; Li 2025].
  * *Why:* the debate shows that host removal, database contamination and normalization each change conclusions;
    §4, §5 and §12 address them.

## 2. Library protocol

*Read when:* you record library metadata (read length, platform, index design, lane), compare microbial results across
RNA-seq protocols (poly(A), rRNA-depleted, total, small RNA, exRNA) or across read lengths and platforms, see a taxon
spread across the libraries of a lane, or profile biofluid, EV, cell-line or postmortem libraries.

* `MPROF-PROT-001` **Record per library**: RNA selection (poly(A), rRNA depletion with kit and probe set, total RNA
  without depletion, small RNA), strandedness, read length, single or paired end, input amount, extraction kit and
  lot, library batch and sequencing run. Profiling results MUST be stratified by protocol or model it.
  * *Why:* the protocol decides which microbial RNA can enter the library (table below), so protocol differences
    look like biological differences.
* `MPROF-PROT-002` **Poly(A) libraries: absence is not evidence of absence.** Prevalence or abundance MUST NOT be
  compared across protocols without modelling protocol.
  * *Why:* poly(A) selection depletes bacterial transcripts and non-poly(A) viral transcripts; a virome atlas built
    on poly(A) data was criticised for exactly this omission [Altmäe 2020; Kumata 2020].
* `MPROF-PROT-003` **Small RNA and exRNA libraries: set a minimum read length per profiler**, and use an
  exRNA-aware workflow for the exogenous fraction [Rozowsky 2019].
  * *Why:* short inserts carry fewer informative k-mers or residues, so assignment becomes less specific. Plasma
    small RNA covers many human RNA classes [Freedman 2016] and a fraction of exogenous RNA, including bacterial and
    fungal sequences [Wang 2012], which must be separated from contaminants.
* `MPROF-PROT-004` **Low-input total RNA of biofluids and EVs is the lowest-biomass case.** New studies MUST include
  negative controls (`MPROF-CTRL-001`); reanalyses of existing data without them state the gap, apply
  `MPROF-CTRL-002`, and label their findings as hypotheses.
  * *Why:* with little input, contaminant RNA is a large share of the microbial reads [Salter 2014; Fierer 2025];
    total RNA protocols for biofluids recover many RNA classes from small volumes [Everaert 2019].
* `MPROF-PROT-005` **Cell lines: screen non-host reads for mycoplasma and other culture contaminants** as claim type
  (a) [Olarerin-George 2015].
* `MPROF-PROT-007` **Cohorts with several read lengths or platforms: record both per library, build Bracken per read
  length (`MPROF-DB-005`), calibrate per read length (§6) and model platform**; as a sensitivity analysis, trim all
  reads to the shortest length and profile again.
  * *Why:* a longer read carries more k-mers and residues, so the sensitivity and specificity of one parameter set
    change with read length. In the ALS reprocessing (local experience), HiSeq libraries have 2 × 125 bp reads and
    NovaSeq libraries 2 × 100 bp.
* `MPROF-PROT-008` **Record the index design and the lane; on patterned flow cells, expect index swapping between the
  libraries of a lane.** A taxon at low level in every library of a lane and abundant in one of them is a candidate
  swap; unique dual indexes reduce swapping [Costello 2018].
  * *Why:* swapped reads carry the composition of another library into the leftovers of this one, and a low-biomass
    fraction is sensitive to small transfers. Cross-sample contamination of host libraries also exists: highly
    expressed, tissue-enriched genes contaminate about 40% of GTEx samples at low level [Nieuwenhuis 2020]; the same
    routes can move microbial reads between samples of a run, so record the sequencing run and lane.

| Protocol | Microbial RNA that can appear | Main risk | Consequence |
|---|---|---|---|
| Poly(A)-selected mRNA | Poly(A) transcripts of eukaryotic microbes and many viruses; residual bacterial reads | Depletion of bacterial and non-poly(A) viral RNA [Altmäe 2020] | Detection only; weak abundance comparisons; no claims of absence |
| rRNA-depleted total RNA | Bacterial rRNA and mRNA, depending on the probe set | Probes may or may not deplete microbial rRNA | Most informative bulk protocol; record and model kit |
| Total RNA without depletion, low input (biofluid, EV) | Everything, at very low biomass | Reagent and kit contaminants [Salter 2014] | Negative controls; strict tier |
| Small RNA, exRNA | Short fragments, mostly rRNA and tRNA | Low specificity at short length | Minimum length; exRNA-aware tools [Rozowsky 2019] |
| Cell-line RNA-seq | Mycoplasma, viruses | Culture contamination [Olarerin-George 2015] | QC use (claim type a) |
| Postmortem tissue | Agonal and postmortem colonization | Postmortem interval [Pechal 2018] | Record and model the interval |

## 3. Design and controls

*Read when:* you design a microbial profiling study or reanalyse public data without blanks: negative and positive
controls, simulated reads, mock communities, batch layout and plate positions.

* `MPROF-CTRL-001` **New studies MUST include negative controls** (extraction blanks and library blanks) in every
  extraction and library batch, sequenced and profiled with the same pipeline as the samples.
  * *Why:* blanks are the only direct measurement of what the laboratory adds; low-biomass guidelines require them
    [Salter 2014; Eisenhofer 2019; Karstens 2019; Fierer 2025].
  * *Trade-off:* sequencing capacity spent on samples that carry no biology.
* `MPROF-CTRL-002` **Data without blanks (most public data): state it, and use the substitutes**: contaminant
  detection from batch structure (`MPROF-CONT-001`), published contaminant lists (`MPROF-CONT-004`) and the in
  silico controls (`MPROF-CTRL-003`, `MPROF-CTRL-004`).
  * *Why:* contaminant profiles depend on extraction kits and reagents [Salter 2014; Weiss 2014], and contaminants
    leave shared traces across unrelated samples processed in one laboratory, which can be detected without blanks
    [Liu 2022b].
* `MPROF-CTRL-003` **In silico positive control (MUST): simulated reads of known taxa, spiked into a host-read
  background, run through the whole pipeline.** It calibrates the parameter tier (§6), the detection limit (§8) and
  the consensus rule (§9). In order of importance:
  1. **Error profile learned from the study's own reads** where possible: InSilicoSeq builds an Illumina error model
     from a BAM file of real reads [Gourlé 2018]; ART accepts custom error and quality profiles [Huang 2011]. A
     comparison of six short-read simulators discusses how to choose one; report the choice [Milhaven 2022].
  2. **Real host background and a dilution series**: spike the simulated reads into host reads of the study (or into
     host-only simulated reads) at several microbial fractions spanning the fraction observed after host removal,
     with replicates per fraction.
  3. **Read length, pairing and strandedness as in the study.**
  4. **Source sequences from transcripts, not whole genomes**: rRNA operons and coding sequences for bacteria and
     archaea, with the rRNA share stated; transcripts of eukaryotic microbes and polyadenylated viruses for poly(A)
     libraries. Polyester simulates reads from a transcript set at chosen abundances [Frazee 2015].
  * *Why:* random fragments of whole genomes include regions that are not transcribed and carry no realistic errors,
    so they overestimate what profilers achieve on real leftovers. A benchmark of host-dominated RNA-seq used
    simulated low-abundance datasets to compare classifiers [Colajanni 2026]; the user's earlier workflow used 60
    simulated species [Ascensión 2025].
  * *Deviate when:* community-level truth tables are needed for many taxa; CAMISIM generates them [Fritz 2019].
  * The design of the panel, the scoring and the choice of settings are in §6, *Calibration on synthetic references*.
  * Recipe: `recipes/microbial/simulation.py`.
* `MPROF-CTRL-004` **In silico negative control (MUST): host-only simulated reads** (transcripts of the primary
  assembly and of T2T-CHM13) through the whole pipeline. Every taxon it reports is a false positive caused by the
  host.
  * *Why:* human sequence inside bacterial genome assemblies, and human reads that escape host removal, are assigned
    to microbes [Breitwieser 2019; Gihawi 2023].
  * Recipe: `recipes/microbial/simulation.py` (fraction 0 of the dilution design).
* `MPROF-CTRL-005` **Biological positive control when available**: a mock community, or cultured bacteria or bacterial
  EVs processed like the samples. In the workflow this guide builds on, cultured *Lactobacillus acidophilus* and
  *Bifidobacterium lactis* EV libraries gave 602 and 189 raw genera, reduced to 50 and 14 by the flag system
  [Ascensión 2025].
* `MPROF-CTRL-006` **Spread conditions across extraction, library and sequencing batches**; never one condition per
  batch (`STAT-DES-004`). Record plate positions where available, because contamination also moves between
  neighbouring wells [Minich 2019].

## 4. Host removal

*Read when:* you remove host reads, choose host references or aligners, count host mitochondrial or rRNA reads, filter
PhiX or vectors, handle paired-end mates, check reads assigned to retroviruses or other viruses against the host, or
build or check the per-library read-count QC table.

* `MPROF-HOST-001` **At least two host-removal passes with different aligners and references**, after adapter and
  quality trimming and low-complexity filtering: e.g. STAR against the primary assembly (the host analysis of
  `RNASEQ_BULK_GUIDELINES.md`), then bowtie2 or a dedicated tool against T2T-CHM13 and the primary assembly.
  * *Why:* the choice of host reference changes how many host reads remain [Gao 2025]; dedicated host-removal tools
    [Constantinides 2023] and pangenome references [Sepich-Poore 2024] remove more. The workflow this guide builds
    on removes host reads three times: two aligners, then the host genome inside each profiler database
    [Ascensión 2025].
  * *Trade-off:* compute; some microbial reads with host-like sequence are lost.
* `MPROF-HOST-002` **The host genome MUST be inside every classification database** (§5), so that residual host reads
  are assigned to the host, not to the nearest microbe.
  * *Why:* without it, the nearest microbial reference takes the host reads. In a dry run of the ALS reprocessing
    (local experience), a small database without the human genome produced many false positive genera that
    disappeared once the genome was added.
* `MPROF-HOST-003` **Remove PhiX and vector sequences and record their counts.** PhiX control reads have contaminated
  microbial genome assemblies [Mukherjee 2015].
* `MPROF-HOST-004` **Per-library QC table**: raw reads; reads after trimming and after each host-removal pass;
  non-host reads; per profiler, reads classified, reads assigned to the host, reads unclassified; read-length
  distribution of the non-host reads.
* `MPROF-HOST-005` **Paired-end data: record whether each profiler uses both mates.** In nf-core/taxprofiler 2.0.1,
  DIAMOND uses only the first mate.
* `MPROF-HOST-006` **The QC table is built by one tested function and its invariants are checked on every run**: per
  profiler, host + non-host + unclassified equals the reads given to the profiler; reads decrease monotonically along
  the host-removal steps. A failed invariant stops the analysis (`CODE-DOC-004`, `CODE-PROJ-005`).
  * *Why:* an analysis notebook reviewed for this guide (local experience) computed host counts with the filter of the
    non-host counts, so both columns were equal and the derived "unmapped" column was wrong; an invariant check
    catches this on the first run.
  * Recipe: `recipes/microbial/qc.py` (`host_removal_qc`: QC table with fractions; `QCInvariantError` lists every
    violated invariant).
* `MPROF-HOST-007` **The host reference includes the mitochondrial genome and the rDNA**, and host mitochondrial and
  rRNA reads are counted in the QC table. T2T-CHM13 contains the rDNA arrays that the primary assembly lacks.
  * *Why:* mitochondria descend from alphaproteobacteria, and cytoplasmic rRNA is the most abundant host RNA; host
    reads of either that escape host removal are assigned to bacteria with similar rRNA or proteins.
* `MPROF-HOST-008` **Viral assignments need a host check**: reads assigned to retroviruses, and to other viruses with
  host-like or integrated sequence, are re-aligned to the host genome (endogenous retroviruses included) before they
  count; in cell lines, vector-derived reads are reported as vector, not virus.
  * *Why:* the host genome carries endogenous retroviral sequence, and its transcripts can be assigned to exogenous
    retroviruses when the database lacks or masks the host copy; lentiviral and retroviral vectors share sequence with
    the viruses they derive from.

## 5. Reference databases

*Read when:* you build, download, screen or document a classification database: reference sets, taxonomy dumps, the host
genome, dereplication, protein accession maps, Bracken read lengths, manifests.

* `MPROF-DB-001` **Freeze one reference set and build every profiler database from it** with an established pipeline
  (nf-core/createtaxdb, `CODE-PIPE-001`): accession list with versions, download date, NCBI taxonomy dump date.
  * *Why:* RefSeq grows faster in species than in genera, so newer database versions classify more reads but fewer
    at species level [Nasko 2018]; parameter and database choice change results as much as the tool [Wright 2023].
    One frozen set makes profilers comparable.
* `MPROF-DB-002` **All domains plus the host**: bacteria, archaea, viruses, fungi and protists, and the host genome.
  * *Why:* databases restricted to one group push reads of other groups onto the wrong taxa [Marcelino 2020].
* `MPROF-DB-003` **Screen references for contamination**: drop or mask entries flagged as contaminated, and consider
  excluding small contigs of draft genomes.
  * *Why:* more than two million contaminated entries were found in public sequence databases [Steinegger 2020];
    human sequence in bacterial assemblies created thousands of spurious proteins, mostly in small contigs
    [Breitwieser 2019; Lu 2018].
* `MPROF-DB-004` **Dereplicate genomes before building. For protein databases, collapse an accession shared by
  several taxa to their lowest common ancestor (LCA).**
  * *Why:* duplicated accessions otherwise go to one arbitrary taxon. In the ALS reprocessing (local experience), the
    RefSeq protein-to-taxon map went from 78,505,495 to 65,940,148 accessions, 5,775,427 of them resolved by LCA.
  * Recipe: `recipes/microbial/taxonomy.py` (`collapse_accessions` and a command line that streams an accession map
    sorted by accession; refuses unsorted input and existing outputs).
* `MPROF-DB-005` **Bracken needs one database build per read length**; build every read length present in the cohort
  [Lu 2017].
* `MPROF-DB-006` **Write a manifest next to each database**: tool and version, build parameters, checksum of the
  input accession list, taxonomy dump date (`CODE-EXT-003`).

## 6. Profilers and parameter tiers

*Read when:* you choose, configure or run profilers (Kraken2, Bracken, KrakenUniq, Centrifuge, ganon, KMCP, Kaiju,
DIAMOND, MetaPhlAn) or nf-core/taxprofiler, pick parameters or a taxonomic rank, or calibrate settings and thresholds
on synthetic reference panels and simulated libraries.

* `MPROF-PROF-001` **Use profilers from different classification strategies**: nucleotide k-mer (Kraken2 with
  Bracken, KrakenUniq), nucleotide index or alignment (Centrifuge, ganon, KMCP) and protein (Kaiju, DIAMOND)
  [Wood 2019; Lu 2017; Breitwieser 2018; Kim 2016; Piro 2020; Shen 2022; Menzel 2016; Buchfink 2021].
  * *Why:* tools that share a strategy and a database make correlated errors; pairing strategies (k-mer, alignment,
    marker) combines their advantages [McIntyre 2017]. Benchmarks differ in which tool is best, depending on data and
    metric [Ye 2019; Sczyrba 2017; Meyer 2022]. In the analyses reviewed for this guide (local experience), the first
    principal coordinate of the profiles separated protein from nucleotide profilers.
  * *Trade-off:* compute and memory for several databases (§14).
* `MPROF-PROF-002` **Run the profilers with nf-core/taxprofiler at a pinned release** (`CODE-PIPE-001` to
  `CODE-PIPE-004`). A tool the release does not support (sylph and Centrifuger in 2.0.1) is added as a recorded
  deviation or left out.
* `MPROF-PROF-003` **Choose one parameter tier per study, before the outcome is seen; MUST NOT run defaults without
  justification.** Balanced is the default; strict for low-input biofluid and EV libraries and for claims of type
  (c); lenient only for screening, together with the contaminant layer (§10). The agent asks the user which tier.
  * *Why:* default parameters and databases perform poorly in benchmarks [Wright 2023]; with defaults, Kraken2 was
    sensitive but prone to false positives [Bradford 2024].
* `MPROF-PROF-004` **Calibrate the tier on the in silico controls** (`MPROF-CTRL-003`, `MPROF-CTRL-004`) with the
  procedure of *Calibration on synthetic references* below: report precision and recall per profiler and tier, at
  genus and species level.
  * *Why:* the ranges below are starting points from one workflow and the benchmark literature, not optima for a new
    protocol or read length. In metagenomes, a moderate Kraken2 confidence (0.2 or 0.4) with a comprehensive
    database improved accuracy [Liu 2024]; host leftovers have a much lower prior of being microbial, which moves the
    optimum upward.
* `MPROF-PROF-005` **Report at genus level by default; species only with species-level evidence** (unique k-mers,
  coverage; §11).
  * *Why:* species assignment degrades as databases grow [Nasko 2018]; the workflow this guide builds on reports
    genera [Ascensión 2025].
* `MPROF-PROF-006` **KrakenUniq: filter on unique k-mers per taxon.** `--hll-precision` sets the precision of the
  cardinality estimate and does not filter anything [Breitwieser 2018].
  * Recipe: `recipes/microbial/krakenuniq.py` (`read_report`, `kmer_filter` with the thresholds of the tiers below;
    lenient uses 500).
* `MPROF-PROF-007` **Marker-gene profilers (MetaPhlAn [Blanco-Míguez 2023]) MAY be added as a further strategy.** An
  RNA-seq benchmark recommended Kraken2 complemented with MetaPhlAn [Jurado-Rueda 2023].
  * *Trade-off:* markers are protein-coding genes, so in RNA data their counts reflect expression, and rRNA reads,
    often the majority, are not used. Report MetaPhlAn as its own strategy in the vote (§9).

Parameter tiers for 100 to 150 bp reads. Strict and lenient start from a reprocessing that adjusted modes 2 and 6 of
the published workflow [Ascensión 2025]; balanced lies between them. Each study narrows them on its controls
(`MPROF-PROF-004`).

| Profiler (parameters) | Strict | Balanced (default) | Lenient | Notes |
|---|---|---|---|---|
| Kraken2 `--confidence` | 0.85 to 0.95 | 0.5 to 0.7 | 0.2 to 0.4 | Default 0 is not acceptable here |
| Bracken `-r`, `-t` | `-r` read length; `-t` 25 to 50 | `-t` 10 | `-t` 5 | One build per read length (`MPROF-DB-005`) |
| KrakenUniq unique k-mers per taxon (post-hoc filter) | ≥ 2000 | ≥ 1000 | ≥ 200 to 500 | `--hll-precision 16` in every tier; not a filter |
| Centrifuge `--min-hitlen` | 41 to 50 | 31 to 40 | 22 to 30 | Default 22; scale down for short reads |
| ganon `--rel-cutoff` / `--rel-filter` | 0.9 / 0.35 | 0.8 / 0.25 | 0.7 / 0.15 | Check the defaults of the pinned version |
| Kaiju greedy `-E` / `-m` / `-e` | 0.001 / 35 / 3 | 0.01 / 30 to 32 / 3 | 0.05 / 27 / 4 | `-m` in amino acids |
| KMCP search `--min-query-cov` / `--min-query-len`; profile `-m` / `--max-fpr` | 0.70 / 39; 5 / 0.001 | 0.60 / 33; 4 / 0.01 | 0.50 / 27; 3 / 0.05 | Profile mode 5 is the strictest |
| DIAMOND blastx `--evalue` / `--id` / `--query-cover` | 0.001 / 80 / 80 | 0.01 / 70 / 65 | 0.05 / 60 / 50 | First mate only in taxprofiler 2.0.1 |

Corrections to Table S4 of [Ascensión 2025], which disagrees with the scripts that produced the results (the scripts
of the repository `NanoNeuro/EV_taxprofiling` are authoritative): (i) Kaiju `-m` / `-e`: the table gives 39/2 (mode
2) and 23/4 (mode 6); the scripts run 35/3 and 27/4. (ii) KMCP profile mode: the table gives mode 0 for the strict
mode 2, which inverts strictness; the scripts run 5. (iii) KrakenUniq `--hll-precision` is listed as if it filtered;
the filter is the unique k-mer threshold.

### Calibration on synthetic references

The tiers above are starting points. A study turns them into its own settings on synthetic libraries with a known
truth, before any real profile is compared between conditions (`MPROF-PROF-004`).

* `MPROF-CAL-001` **Build a synthetic reference panel from the frozen reference set (`MPROF-DB-001`) with three kinds
  of taxa:**
  1. *In-database taxa*: genomes or transcripts of taxa in the databases, spread across domains (bacteria, archaea,
     fungi, protists, DNA and RNA viruses), GC content and genome size; they include the genera the study expects
     (candidates, the contaminants of §10, the genera of its pilot) and genera that should not be there
     (environmental or extremophile genera).
  2. *Out-of-database taxa*: species absent from the build, either left out of it or released after the freeze; their
     correct assignment is their genus, if the genus is in the database, or a higher rank.
  3. *Host and technical decoys*: host transcripts, mitochondrial and rRNA transcripts and endogenous retroviruses
     included (`MPROF-HOST-007`, `MPROF-HOST-008`); PhiX, vectors and low-complexity sequence.
  * *Why:* real leftovers contain taxa absent from every database and host sequence that resembles microbes; a panel
    of database taxa alone measures performance on an easier problem. Benchmarks that included genomes absent from
    public databases found lower accuracy on them [Sczyrba 2017; Meyer 2022].
  * *Trade-off:* species released after the freeze are the cheap source of out-of-database taxa; leaving species out
    of a build costs a second build.
* `MPROF-CAL-002` **Simulate libraries that look like the study's leftovers** (`MPROF-CTRL-003`): the study's error
  model, read length, pairing and strandedness, one simulation per read length of the cohort (`MPROF-DB-005`);
  microbial reads mixed into a host background at a dilution series of microbial fractions spanning the observed
  non-host fraction on a log scale, plus host-only libraries (fraction 0, `MPROF-CTRL-004`); at least three replicate
  libraries per fraction, each with its own seed. Simulate the host background from an assembly other than the
  host-removal reference, so that polymorphic and missing host sequence escapes host removal as it does in real data.
  * *Why:* in host leftovers the false positives come from the host background and grow with it; replicates give the
    variance of each metric, which sets the tolerance of `MPROF-CAL-004`.
  * Recipe: `recipes/microbial/calibration.py` (`dilution_design`; reads are simulated with external tools).
* `MPROF-CAL-003` **Fix the objective and the false-positive ceiling before calibrating.** The setting chosen per
  profiler and read length maximizes recall (or F1) at genus level on the calibration taxa, subject to a ceiling on
  false-positive taxa per million host reads in the host-only libraries. The ceiling follows the claim type (§1),
  tighter for claims (b) and (c); the agent asks the user for it.
  * *Why:* with a low prior that a leftover read is microbial, a setting that trades many false taxa for some recall
    is worse than its F1 shows; a constraint puts specificity first, as the priority order of §0 does.
  * Recipe: `recipes/microbial/calibration.py` (`select_setting`; it refuses to relax the ceiling when no setting
    meets it).
* `MPROF-CAL-004` **Search a grid spanning the tiers and prefer the strictest setting within a tolerance of the best.**
  The grid covers the parameters of the tier table and the post-hoc thresholds (unique k-mers, detection limit);
  settings within the tolerance (e.g. one standard error across replicates) of the best feasible one are treated as
  equal, and the strictest of them is chosen.
  * *Why:* small differences on a simulation do not transfer to real data; the strict side of a tie costs little
    recall and protects against the false positives that the simulation does not reproduce.
* `MPROF-CAL-005` **Hold out whole genera**: settings are chosen on the calibration genera; performance is reported
  on held-out genera and on out-of-database taxa.
  * *Why:* a setting scored on the taxa it was tuned on overfits the panel; the held-out score is the estimate to
    report.
  * Recipe: `recipes/microbial/calibration.py` (`split_panel`).
* `MPROF-CAL-006` **Calibrate the pipeline end to end and score at the rank of the claim.** The detection limit (§8)
  and the consensus rule (§9) are calibrated on the same synthetic libraries as the profilers, because a reported
  detection is the output of the whole chain. The truth is built at genus level (and species level when species are
  reported, `MPROF-PROF-005`) with the frozen taxonomy. Report per profiler, setting and rank: precision, recall, F1,
  false-positive taxa per million host reads, false-read fraction and the L1 distance between observed and true
  relative abundances.
  * Recipe: `recipes/microbial/calibration.py` (`truth_at_rank`, `score_run`).
* `MPROF-CAL-007` **Check the transfer to real data without the condition**: on real libraries, compare the chosen
  setting with its neighbours in assigned fraction, host fraction, genera per library, agreement between strategies
  and share of genera on contaminant lists. A real profile far from the synthetic mixtures (e.g. many more genera per
  library) is reported, and the panel is extended with what the real data show.
  * *Why:* a simulation reproduces only the sources of error that were put into it.
* `MPROF-CAL-008` **Calibration never uses the condition, and its result is frozen.** Only synthetic libraries and
  condition-free summaries of real libraries are used (`MPROF-CONS-003`). The chosen settings, the panel (accessions
  and weights), the seeds, the simulator and its version go into the database manifest (`MPROF-DB-006`) and the
  analysis plan (`MPROF-STAT-002`) before real profiles are compared. A new database, pipeline release or read length
  needs a new calibration.
  * *Why:* settings tuned on the contrast become part of the result.

## 7. Standardization

*Read when:* you merge or summarize profiler outputs: taxpasta, counts at a rank, zeros versus failed runs, taxon names
and identifiers, host and unclassified rows before a transformation.

* `MPROF-STD-001` **Standardize all profiler outputs with taxpasta to one taxonomy** (the dump of `MPROF-DB-001`),
  keeping taxon identifier, name and rank [Beber 2023].
* `MPROF-STD-002` **Check how each profiler reports counts** (reads assigned directly to a taxon, or cumulative over its
  subtree) before summarizing at a rank. In the ALS reprocessing (local experience), ganon tables needed the
  cumulative column and Centrifuge needed its own report arguments; both are recorded deviations (`CODE-PIPE-004`).
* `MPROF-STD-003` **Keep three states apart:** a count above 0; 0 (the profiler ran and did not report the taxon);
  missing (the profiler failed or did not run on that sample). Missing MUST NOT be set to 0 (`STAT-EXPL-002`).
  * *Why:* merging the two inflates zeros for profilers that failed and hides failures.
  * Recipe: `recipes/microbial/counts.py` (`three_state_table` from long counts and a table of runs with status
    `ok`, `failed` or `not_run`).
* `MPROF-STD-004` **Key every table by taxon identifier**, not by name; names collide across ranks and kingdoms.
* `MPROF-STD-005` **Remove host taxa (the host's lineage) and unclassified reads from the microbial table before any
  compositional transformation**; their counts go to the QC table (`MPROF-HOST-004`).
  * *Why:* the host dominates the composition, so the composition of the rest reflects host removal rather than
    microbes.
  * Recipe: `recipes/microbial/counts.py` (`remove_host_and_unclassified`, `per_million_nonhost`).

## 8. Quality control of the profiles

*Read when:* profiler counts may track library depth or batch, you compare technical variables with condition, or you
set a minimum abundance or detection threshold per profiler.

* `MPROF-QC-001` **Report, per profiler, how assigned reads (total, host, non-host) relate to library depth and to the
  reads left after each host-removal step**; flag profilers whose non-host counts track depth more than the others,
  and include log non-host depth in the models (`MPROF-STAT-003`).
  * *Why:* in the analyses reviewed for this guide (local experience), the two protein profilers tracked depth more
    closely than the nucleotide profilers; a depth-driven profile is a technical signal.
* `MPROF-QC-002` **Screen technical variables against condition before any comparison**: tabulate condition against
  extraction date, library batch, sequencing run, center, input amount and RNA quality; test their association with
  condition and with non-host depth; keep the table in the report.
  * *Why:* in the analyses reviewed for this guide (local experience), the first sequencing batch differed from the
    second in extraction year and in the unmapped fraction, some genera were batch-specific, and the batches held the
    two conditions in different proportions (`STAT-DES-004`).
* `MPROF-QC-003` **Layer 0, detection limit**: remove the low tail of each profiler's table with a threshold set by an
  objective criterion, the knee of the rank-ordered abundance curve (abundance in reads per million non-host reads,
  log scale) found with the Kneedle algorithm [Satopää 2011], computed per profiler on all samples together and
  without the condition. A fixed floor (e.g. relative abundance 0.001 [Garrido-Sanz 2022]) is the fallback when the
  curve has no clear knee. Check the threshold on the in silico controls.
  * *Why:* most false positives sit in the low tail; a knee is a criterion that does not depend on the outcome.
  * *Trade-off:* rare true taxa are lost; that is the price of specificity in low-biomass data.
  * Recipe: `recipes/microbial/detection.py` (`knee_threshold`, `apply_detection_limit` with a report of the
    threshold and its source per profiler).

## 9. Consensus across profilers

*Read when:* you combine profilers into detections (votes, flag scores, pooled genome evidence), select taxa for
references, filters or features, or run alternative filters as sensitivity analyses.

* `MPROF-CONS-001` **A detection is a taxon that passes layer 0 (`MPROF-QC-003`) and one strategy from the menu
  below, chosen before the outcome is seen**, recorded as named parameters (`STAT-IMPL-003`). The agent asks the user
  which strategy to use. Options in order of recommendation:
  1. **Strategy-aware vote**: at least one nucleotide and one protein profiler report the taxon (or two of the three
     strategies). Recommended for any study [McIntyre 2017].
  2. **Flag score in compositional form** (`MPROF-CONS-005`), when a graded confidence per taxon is wanted.
  3. **Genome evidence pooled across samples** (`MPROF-CONS-006`), for candidate taxa before claims (b) or (c).
  4. **The contaminant layer** (§10), applied on top of any of the above.
  * *Why:* intersecting classifiers removed most false positive species, and a detection limit removed more
    [Garrido-Sanz 2022].
  * Recipe: `recipes/microbial/detection.py` (`strategy_vote`; missing when too few strategies ran).
* `MPROF-CONS-002` **Count agreement by strategy, not by profiler.** A plain vote of k of n profilers MUST NOT be the
  primary detection rule.
  * *Why:* two k-mer profilers on one database are not independent evidence; a k-of-n vote counts correlated
    errors twice. In the analyses reviewed for this guide (local experience), the cut-off of 3 to 6 profilers changed
    the p-value of the condition term from 0.02 to 0.11.
* `MPROF-CONS-003` **Any selection of taxa** (calibration references, log-ratio references, filters, features) **uses
  only information that does not involve the condition**: prevalence and abundance over all samples, the controls, or
  prior knowledge (`STAT-MT-005`, `STAT-CIRC-001`).
  * *Why:* in an analysis reviewed for this guide (local experience), reference genera for calibrating profilers
    were chosen by a test between conditions, so the outcome shaped the normalization.
* `MPROF-CONS-004` **Sensitivity filters are the user's choice and are all reported.** The agent asks which
  alternative filters run as sensitivity analyses (another tier, protein profilers only, k of n profilers), names the
  primary filter before the outcome is seen, and reports every filter run with the primary (`STAT-DES-010`).
* `MPROF-CONS-005` **A flag score, when used, is computed on scale-invariant quantities**, with thresholds calibrated
  on the controls. Adaptation of the flags of [Ascensión 2025]:
  1. Agreement by strategy: +2 flags if one strategy detects the taxon, 0 if two or three do.
  2. Dispersion: +1 flag if the standard deviation of the taxon's centred log-ratio (CLR) value across profilers,
     within the sample, exceeds a threshold. CLR differences are log-ratios, independent of library size and of a
     profiler's overall assignment rate [Gloor 2017†].
  3. Depth: replaced by layer 0, in reads per million non-host reads.
  4. Keep taxa with 0 or 1 flags, as in the original.
  * *Why:* the original flags use raw counts (coefficient of variation above 1, minimum below 100 reads, mean below
    250 reads), which depend on depth and on each profiler's scale, so the same taxon gets different flags in deep and
    shallow libraries.
  * Recipe: `recipes/microbial/detection.py` (`flag_scores`; the default thresholds are placeholders to calibrate).
* `MPROF-CONS-006` **Genome evidence for candidate taxa is gathered by pooling reads across samples** (or per group)
  when per-sample depth is too low: re-align the reads assigned to the taxon to its genomes and to the host, and test
  breadth and evenness of coverage. Assembly of pooled non-host reads MAY be added.
  * *Why:* per-sample genome evidence is rarely feasible at host-leftover depth. Assembly-based classification of
    host-dominated RNA-seq was accurate but needed depth, and a hybrid with assembly-free methods performed best
    [Colajanni 2026].
  * Recipe: `recipes/microbial/validation.py`.

## 10. Contaminants

*Read when:* you look for reagent, laboratory, water or skin contaminants, with or without blanks or batch information,
use decontam or similar tools, apply prevalence or abundance filters, or are about to report a genus.

* `MPROF-CONT-001` **Base contaminant screen (MUST when batch or center information exists)**: flag taxa whose
  prevalence or abundance tracks technical batches (extraction, library, sequencing run, center) rather than donor or
  condition.
  * *Why:* it needs no blanks; contaminants depend on kits and reagents rather than on donors [Salter 2014], and
    can be found from their recurrence across samples [Liu 2022b].
  * *Deviate when:* batch and condition are confounded; the screen then cannot separate them, and the study reports
    the comparison as confounded (`STAT-BATCH-004`).
  * Recipe: `recipes/microbial/contaminants.py` (`batch_screen`: chi-square of presence against batch with
    Benjamini-Hochberg, Cramér's V against batch and condition, and the batch-condition association).
  * *Note:* Prevalence and abundance filters reduce technical noise and complement contaminant removal; they do not
    replace it [Cao 2021].
* `MPROF-CONT-002` **With blanks, add a control-based method**: decontam's prevalence mode (taxa more prevalent in
  blanks than in samples) and frequency mode (taxa whose frequency falls as input rises) [Davis 2018], or source
  modelling with SCRuB [Austin 2023], read subtraction with microDecon [McKnight 2019], or control-aware comparison
  with Recentrifuge [Martí 2019].
* `MPROF-CONT-003` **For decontam's frequency mode in RNA-seq, use the input RNA amount** (or non-host reads per
  million as a proxy), recorded before profiling.
  * *Why:* contaminants appear at higher frequencies in low-concentration samples [Davis 2018]; input amount is
    usually in the library metadata.
* `MPROF-CONT-004` **Annotate every reported genus against published contaminant lists**: reagent and laboratory
  contaminants [Salter 2014; Weiss 2014], water-system contaminants such as *Bradyrhizobium* [Laurence 2014], and
  skin flora such as *Cutibacterium acnes* [Mollerup 2016]. A genus on such a list needs the evidence of §11 before
  it is reported in a claim of type (b) or (c).
  * Recipe: `recipes/microbial/contaminants.py` (`annotate_genera` with the shipped list of the genera of Table 1 of
    [Salter 2014] and *Cutibacterium*; a project MAY extend it with the genera of its blanks).

## 11. Validation of candidate taxa

*Read when:* a taxon is about to be reported in an association or presence claim: re-aligning its reads, checking
coverage, transcript classes or how many donors carry it.

* `MPROF-VAL-001` **Before a taxon is reported in a claim of type (b) or (c), confirm it at read level**: re-align its
  reads to its reference genomes and to the host; check breadth and evenness of coverage; check that reads do not pile
  up on regions shared with the host, with vectors or with other taxa (pooled across samples, `MPROF-CONS-006`).
  * *Why:* additional steps that confirm the taxonomic origin of reads removed false positive calls of Kraken2 while
    keeping sensitivity [Bradford 2024]; unique k-mer counts separate true from spurious assignments [Breitwieser 2018].
  * Recipe: `recipes/microbial/validation.py`.
* `MPROF-VAL-002` **Check the transcript classes of the taxon's reads** (rRNA, mRNA) against the protocol (§2).
* `MPROF-VAL-003` **Report the number of donors carrying the taxon and its reads per donor**; a result driven by a few
  donors is labelled as such.
  * *Why:* in blood, detected microbes were sporadic and rarely shared between individuals [Tan 2023].

## 12. Statistics

*Read when:* you compare microbial profiles between conditions or donors: analysis plans, covariates, zeros,
differential abundance, several profilers in one model, sparse taxa, beta diversity, batch-corrected tables,
classifiers, sample exclusions.

* `MPROF-STAT-001` **The unit is the donor.** Several tissues or libraries per donor are handled by a random effect or
  by aggregation (`STAT-DES-002`, `STAT-HIER-001`, `STAT-HIER-002`).
* `MPROF-STAT-002` **Fix in the analysis plan, before profiles are compared between conditions**: tier, consensus
  strategy, filters, exclusions, primary differential abundance (DA) method, covariates and primary contrast
  (`STAT-DES-009`, `STAT-DES-010`).
* `MPROF-STAT-003` **Every model of condition includes the technical variables that differ between batches**
  (extraction, library, sequencing run, center, protocol), plus sex, age, RNA quality, postmortem interval where
  relevant, and log non-host depth; or it stratifies by them (`STAT-BATCH-001`, `BULK-HF-001`). This applies to
  PERMANOVA terms, DA formulas, and machine-learning folds.
  * *Why:* see `MPROF-QC-002`.
* `MPROF-STAT-004` **Zeros are observations.** Tests of abundance include zero observations after a stated zero
  replacement (pseudocount or multiplicative replacement), with a sensitivity analysis over the replacement
  [Gardner-Lubbe 2021]; or presence and abundance are modelled separately (two-part or hurdle model). Dropping zeros
  MUST NOT be done. Log-ratios between taxa, not single-taxon abundances, are what composition data identify
  [Morton 2019].
  * *Why:* dropping zeros conditions the test on detection; in an analysis reviewed for this guide (local experience),
    t-tests with missing values omitted compared only the samples where the taxon was found.
* `MPROF-STAT-005` **One DA method is primary and named in the plan**: ANCOM-BC2 with a random effect for the donor
  where needed and its pseudocount sensitivity analysis [Lin 2023], or a linear mixed model on log-ratios such as
  LinDA [Zhou 2022b]. Other methods (ALDEx2 [Fernandes 2014], MaAsLin2 [Mallick 2021], ANCOM-BC [Lin 2020]) are
  robustness checks; the report gives, per taxon, which methods agree in sign and significance. That agreement
  describes robustness to the method; it does not add evidence, and the claim rests on the primary method
  (`STAT-DES-013`). A t-test on log counts is not a DA method.
  * *Why:* DA methods identify different numbers and sets of taxa on the same data, ALDEx2 and ANCOM-II were the most
    consistent, and a consensus across methods is recommended [Nearing 2022]. Simulations and data shuffling found an
    excess of false discoveries for many popular methods [Hawinkel 2017], and no method was best on every dataset
    [Calgaro 2020].
* `MPROF-STAT-006` **Count-based methods receive integer counts as produced by one profiler**, or reads of a consensus
  defined on reads. Values calibrated or averaged across profilers MUST NOT be rounded into counts.
  * *Why:* count models assume the sampling distribution of reads; a rounded average does not have it, and
    normalization choices change results [Weiss 2017].
* `MPROF-STAT-007` **Several profilers in one analysis: one model per profiler combined by a consistency rule fixed
  in advance** (same sign and adjusted significance in k of n), **or one model with profiler as a fixed effect and
  donor as a random effect.** Stacking profiler tables as independent samples MUST NOT be done (`STAT-HIER-001`).
  * *Why:* each donor appears once per profiler; treating the copies as samples multiplies the apparent sample size.
* `MPROF-STAT-008` **Sparse taxa (prevalence below a threshold fixed in the plan): test presence and absence** with a
  logistic model and the covariates of `MPROF-STAT-003`, rather than abundance.
  * *Why:* when most samples have zero reads, abundance models rest on the few samples where the taxon was found, and
    sporadic presence is what blood data show [Tan 2023].
* `MPROF-STAT-009` **Beta diversity: Aitchison distance (Euclidean distance of CLR values) [Gloor 2017†], PERMANOVA
  with the covariates of `MPROF-STAT-003` [Anderson 2001],** and a test of homogeneity of dispersions [Anderson 2005].
  A significant dispersion difference is reported, because PERMANOVA cannot separate a shift in location from a
  difference in spread.
* `MPROF-STAT-010` **Batch-corrected tables (e.g. ConQuR, MMUPHin) are for visualization and microbial meta-analysis
  workflows built on them, not for single-study testing** (`STAT-BATCH-002`; for transcriptomic study synthesis,
  combine per-study effect sizes instead of batch-corrected counts, `META_ANALYSIS_GUIDELINES.md` §9) [Ling 2022;
  Ma 2022; Wang 2019b].
* `MPROF-STAT-011` **Classifiers are evaluated with nested cross-validation**: early stopping, hyperparameters and
  decision thresholds tuned in inner folds; every data-dependent step (filters, consensus, calibration, zero
  replacement, feature selection) refit inside each outer training fold; folds grouped by donor and stratified or
  held out by batch; the area under the ROC curve compared with a label-permutation null (`STAT-CIRC-002`,
  `STAT-CIRC-003`).
  * *Why:* in an analysis reviewed for this guide (local experience), early stopping used the validation fold and
    upstream filters used all samples, which inflates performance. Choose models that match the study's goal and
    report a rigorous pipeline [Topçuoğlu 2020; Pasolli 2016]; in the cancer-microbiome case, a normalization step
    produced classifiable signal that was not microbial [Gihawi 2023].
* `MPROF-STAT-012` **Sample exclusions are rules of the analysis plan, applied by code that writes the reason per
  sample.** An exclusion added after results are seen is a departure (`STAT-DES-011`); the primary analysis is
  reported with and without it (`STAT-EXPL-004`, `ID-RES-001`).
* `MPROF-STAT-013` **Prediction of condition from profiles is a sensitivity or exploratory analysis**, unless an
  externally validated classifier is the aim of the study.
  * *Why:* with the low and contaminant-prone signal of host leftovers, classifier performance is easily inflated and
    hard to interpret.

## 13. What to report

*Read when:* you write the methods, results or supplementary data of a microbial profiling analysis, plot log-ratio
values, or name the output files of results.

* `MPROF-REP-001` **Methods**: protocol per library; controls and their results; host-removal steps with read counts
  (`MPROF-HOST-004`); database manifest (`MPROF-DB-006`); profilers, versions and tier; consensus strategy and
  contaminant rules with their parameters; validation of candidate taxa; statistical models with formulas and family
  size (`STAT-REP-003`, `STAT-REP-004`); every sensitivity filter run. Reporting checklists for low-biomass and
  metagenomic studies cover the same points [Fierer 2025; Bharucha 2020].
* `MPROF-REP-002` **Data**: raw profiler outputs, taxpasta tables, the three-state table (`MPROF-STD-003`), the QC
  table and the control results as supplementary data.
* `MPROF-REP-003` **Results**: per taxon, the strategies that detect it, its contaminant annotation (`MPROF-CONT-004`),
  donors carrying it (`MPROF-VAL-003`), the effect with its uncertainty (`STAT-EFF-001`) and the agreement across DA
  methods (`MPROF-STAT-005`).
* `MPROF-REP-004` **Log-ratio values (CLR, ALR) are plotted as they are**, on a diverging scale centred at 0; they
  MUST NOT be log-transformed again.
  * *Why:* the log of a log-ratio is undefined for negative values; in an analysis reviewed for this guide (local
    experience), heatmaps of the logarithm of CLR values turned every negative value into a missing value.
* `MPROF-REP-005` **Output file names are built by one function from the parameters that define the result** (tier,
  filter, profiler set, method, transformation); a run that would write a file that already exists stops
  (`CODE-PROV-005`).
  * *Why:* in an analysis reviewed for this guide (local experience), one result was written under the name of
    another and then overwritten.

## 14. Compute

*Read when:* you run database builds or profiling on a cluster, launch a Nextflow controller, size batches and scratch
space, or plan a cohort run.

* `MPROF-HPC-001` **Database builds and profiling run as scheduler jobs, including the Nextflow controller**
  (`HPC-AGENT-001`, `HPC-WF-001`).
  * *Why:* in the ALS reprocessing (local experience), a controller on a login node ran out of memory while
    collecting 32,833 genomes for a database build and was killed by the site.
* `MPROF-HPC-002` **Profile in batches with stage markers**, sized to scratch space; stage the databases once per node
  where possible (`HPC-BATCH-001`, `HPC-BATCH-003`).
* `MPROF-HPC-003` **Run a pilot on a few libraries before the cohort run** and record time and peak memory per profiler
  and library; protein databases built from RefSeq for the ALS reprocessing took 32 GB (DIAMOND) and 36 GB (Kaiju) of
  disk (local experience).

## 15. Worked example

*Read when:* you want an example of the guide applied to a real cohort, or set up a reprocessing of postmortem bulk
RNA-seq libraries.

The ALS reprocessing of 2,394 postmortem CNS bulk RNA-seq libraries (project `ALS_NYGC_bulk_RNAseq`, local experience)
illustrates how this guide evolved (predating the guide in three respects noted below):

* Host removal: nf-core/rnaseq with STAR; unaligned reads profiled with the host genome inside every database
  (pre-guide single-aligner baseline; new cohorts add a second aligner pass per `MPROF-HOST-001`).
* Databases: one frozen, dereplicated RefSeq set built with nf-core/createtaxdb 3.1.0 for Kraken2 and Bracken (100 and
  125 bp), KrakenUniq, Centrifuge, ganon, KMCP, Kaiju and DIAMOND; protein accessions collapsed to their LCA.
* Profiling: nf-core/taxprofiler 2.0.1 with strict and lenient parameter sheets (table of §6; primary tier to be
  frozen from calibration per `MPROF-PROF-003` and `MPROF-CAL-008`); taxpasta species and genus tables; KrakenUniq
  filtered on unique k-mers.
* Recorded deviations (`CODE-PIPE-004`): Centrifuge report arguments; ganon cumulative counts for taxpasta; LCA
  collapse of the protein-to-taxon map.
* Compute: controllers as Slurm jobs on a group node; a protein-profiler pilot on six libraries before the cohort.
* Calibration (planned, §6): a synthetic panel per read length (100 and 125 bp), with the host background simulated
  from an assembly other than the host-removal reference.

## 16. Implementation

*Read when:* you are about to implement a step of the guide and need its tool or recipe.

| Task | Tool or recipe |
|---|---|
| Database builds | nf-core/createtaxdb (pinned release) |
| Profiling | nf-core/taxprofiler (pinned release) |
| Standardized tables | taxpasta |
| LCA collapse of a protein accession map | `recipes/microbial/taxonomy.py` |
| KrakenUniq unique k-mer filter | `recipes/microbial/krakenuniq.py` |
| Three-state count table, host removal, reads per million non-host | `recipes/microbial/counts.py` |
| Host-removal QC table and invariants | `recipes/microbial/qc.py` |
| Knee-based detection limit, strategy-aware vote, compositional flag score | `recipes/microbial/detection.py` |
| Synthetic panel split, dilution design, truth at a rank, scoring, choice of settings | `recipes/microbial/calibration.py` |
| Read-level validation pooled across samples: competitive assignment, breadth against the expected breadth, masked share, window share | `recipes/microbial/validation.py`, on alignments and `samtools depth` (external) |
| Read simulation for the in silico controls: reads per source record, InSilicoSeq command and error model, spiking into host reads, truth read back from the FASTQ | `recipes/microbial/simulation.py` with InSilicoSeq (external); ART, Polyester (external) |
| Contaminant annotation, batch-structured screen | `recipes/microbial/contaminants.py` |
| Contaminant removal with blanks | decontam, SCRuB, microDecon (external) |
| Differential abundance | ANCOM-BC2, LinDA, ALDEx2, MaAsLin2 (external, R) |

Tests on synthetic data check the contract of each recipe (`recipes/README.md`), not the performance of the method on
real data; the thresholds of a study are calibrated on its in silico controls (`MPROF-PROF-004`).
