# To do

Work planned for the guides, recipes and tooling that is not yet in them. Each item says what is missing and where it
would go; remove an item in the change that completes it.

## Guides

- `SCRNASEQ_GUIDELINES.md` `SC-QC-017`: test the mixture filter on real bimodal captures (brain snRNA-seq), and
  calibrate the minimum weight (5%) and the spread ratio (2) that decide which components are populations. With a third
  population between the two modes the mixture can merge two of them and flag few low-quality cells (2 to 60 of 60 in
  the simulations of SCRNASEQ 6.1.0); a uniform noise component in the mixture (Banfield & Raftery 1993, Biometrics) is a
  candidate remedy.
- `SCRNASEQ_GUIDELINES.md`: pooled CRISPR screens read out by the transcriptome (guide assignment, perturbation
  effects, multiplicity of infection). The 4.1.0 draft mentioned them in the scope (§0) and pointed to §15, but no
  section exists; the mention was removed in 4.1.0 until the section is written.
- Established pipelines, next round (`CODING_GUIDELINES.md` §12, *Established pipelines*): whether the levels of
  `CODE-PIPE-002` extend to analysis libraries (statistics, enrichment) and when exploratory code is promoted to a
  pipeline step; a pipeline baseline for analyses after the processing stages and for figures; criteria for an
  unreleased pipeline beyond a pinned commit with passing tests.
- `SCRNASEQ_GUIDELINES.md` `SC-QUANT-001`: motivating case for the pinned fork of `nf-core/scrnaseq` (nuclei with
  `GeneFull_Ex50pAS`), to be written from the first project that runs it.
- `hpc_sites/DIPC_HYPERION.md`: for each observation, the command and a minimal output (or an incident reference),
  so it can be re-verified (audit item G-H06); add the `srun` note (`SLURM_EXPORT_ENV=ALL` before `srun` steps of a
  job submitted with `--export=NONE`, `HPC-JOB-001`) once tested on the cluster.
- References: separate the kind of evidence of each note (method paper, independent benchmark, review,
  documentation, local experience) and state the scope of comparative claims (datasets, criterion); trace each
  MUST/MUST NOT, threshold and superlative to the passage or figure of its source (audit §1.15).
- `OMICS_REFERENCES.md` [Hennig 2007]: the note is empty; no abstract was accessible (CrossRef, Europe PMC).
- `MICROBIAL_PROFILING_GUIDELINES.md`: long reads, non-host reads of host DNA sequencing, and virus discovery
  (assembly of unmapped reads) are out of scope in 2.0.x. The thresholds of `recipes/microbial/validation.py` are
  placeholders until calibrated on the in silico controls of a study (`recipes/microbial/simulation.py`). The
  InSilicoSeq run of `recipes/tests/test_microbial_simulation.py` is skipped in CI: install InSilicoSeq in a job
  (its own environment) to run it.
- Routing format, after `CODE-USE-009`: test the tiers on real tasks (`AGT-INSTR-004`): which sections the router
  misses, and whether the core of CODING 4.8.0 and AGENTIC 1.5.0 is the right size; domain guides have no core marks
  yet (candidates: `SC-DATA-003`, `HPC_GUIDELINES.md` §8 on clusters).
- Rules that state no requirement: the audit of 2026-12-03 covered the items flagged by the routing migration and the
  items whose headline that migration added. Items whose bold headline predates it (e.g. `SC-QC-005`) were not audited
  one by one. Headlines that name a topic rather than a requirement: the six named earlier were rewritten in
  SCRNASEQ 6.0.1 and SEX_INFERENCE 3.0.1. On 2026-12-04, 177 active rules had headlines of four words or fewer
  (registry summary). 61 label items of a report checklist (`*-REP-*`), of the `PROJECT_CONTEXT.md` structure
  (`CODE-PROJ-*`) or of an ordered list (`ID-ORDER-*`), where a label may suit. The other 116 remain to be audited;
  some already state a requirement (`AGT-CHAL-004` *Hold positions on merit*), others name a topic (`BULK-EXPL-002`
  *PCA*, `SC-TRAJ-002` *Pseudotime*, `STAT-HIER-001` *Pseudoreplication*).
- `CODING_GUIDELINES.md` *Read when* lines: shorten them to the situations that trigger a read, starting with the
  subsections of §13 and §22, and keep a shortening only when the navigation test of `CODE-USE-009` still routes its
  tasks correctly (proposed by the audit of 2026-12-25 as about 19 % off the CODING router).
- Sections above ~1,500 tokens without `###` subsections: SCRNASEQ §10 (about 4,100 tokens) takes its route to about
  8,400 tokens, above the budget of `CODE-USE-009`; the others stay within it but the router asks to narrow them first
  (AGENTIC §2 and §13, CODING §0, DECONVOLUTION §1 and §5, MANUSCRIPT §2, MICROBIAL_PROFILING §12, RNASEQ_BULK §7,
  RNASEQ_LONGREAD §1 and §6, SCRNASEQ §3, STATISTICS §1). Divide them, one PR per guide, SCRNASEQ first (found by the
  review of #54).
- Preambles of the MANUSCRIPT, SCRNASEQ, SEX_INFERENCE, RNASEQ_BULK, RNASEQ_LONGREAD, MICROBIAL_PROFILING and STATISTICS
  guides: they still call *Deviate when* "justified exceptions"; align them with the CODING, AGENTIC and HPC preambles
  (situations a rule does not cover), PATCH each (found by the review of #53).
- `AGENTIC_GUIDELINES.md` §5 (verification) and §15 (reviews), a MAJOR round (AGENTIC 2.0.0): adapt the checking route
  of co-scientist-toolkit (`guidance/CLAUDE-starter.md` at `df6784a`), approved in content in the review of #16.
  Compare each value with what is expected at the printed digits or a tolerance fixed in advance; loud failures; one
  review by another model; no check of a check; and an order for findings (a silent change blocks, a loud failure is
  fixed when met, an impossible input is noted). It narrows `AGT-VER-005` (deliberately corrupted inputs) to failures
  a real run can meet, except for inputs from outside (downloads, uploads), and touches `AGT-VER-001`; review the
  *Overrides* of projects that adapt either rule.
- `recipes/common/build_gene_groups.py`: the shipped lists predate source snapshots and cannot be rebuilt offline.
  The next networked rebuild (`python -m recipes.common.build_gene_groups --overwrite`) writes the first snapshot under
  `build/gene_groups_sources/<date and time>`; archive it outside git (the HGNC response is about 19 MB, above the pre-commit
  size limit) and record where.
