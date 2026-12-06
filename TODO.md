# To do

Work planned for the guides, recipes and tooling that is not yet in them. Each item says what is missing and where it
would go; remove an item in the change that completes it.

## Guides

- `SCRNASEQ_GUIDELINES.md` `SC-QC-017`: a recipe in `recipes/scrnaseq/qc.py` (per-capture Gaussian mixture, ICL
  selection, outer-tail Mahalanobis flags, per-capture report and figure) with tests, and the matching row of §16.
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
  (assembly of unmapped reads) are out of scope in 1.0.0. Recipes not yet written: read-level validation of candidate
  taxa pooled across samples (`MPROF-CONS-006`, `MPROF-VAL-001`) and the in silico controls (`MPROF-CTRL-003`,
  `MPROF-CTRL-004`), which wrap external simulators.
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
- `tools/check_deviations.py`: read the `pipeline_deviations` block of `PROJECT_CONTEXT.md` (`CODE-PIPE-004`), check
  each typed return condition (`schema_accepts` against the `nextflow_schema.json` of a release, `first_release`,
  `pipeline_includes`, `issue_closed`) and list the deviations whose condition is met (`CODE-PIPE-005`); `manual`
  conditions listed for review.
- `tools/check_guides.py`: citation-key checks also for `CODING_GUIDELINES.md`, which is excluded today (audit C22).
- `recipes/common/build_gene_groups.py`: the shipped lists predate source snapshots and cannot be rebuilt offline.
  The next networked rebuild (`python -m recipes.common.build_gene_groups --overwrite`) writes the first snapshot under
  `build/gene_groups_sources/<date and time>`; archive it outside git (the HGNC response is about 19 MB, above the pre-commit
  size limit) and record where.
- `recipes/bulk/deseq2.py`: set `PYDESEQ2_SHRINK_FIX` to the first `pydeseq2` release that contains commit
  `09966e1` (PyDESeq2 PR #565, shrinkage on the replaced counts), widen the `bulk` pin in `pyproject.toml`
  (now `<0.6`) after checking the changes since 0.5, and remove the correction in `shrink_lfc` once the pin
  excludes releases without the fix (`RNASEQ_BULK_GUIDELINES.md` `BULK-DE-003`). Keep `shrinkage_problems`.
