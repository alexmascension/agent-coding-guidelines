# agent-coding-guidelines

Project-agnostic guidelines for AI coding agents (and the people who review their work) in bioinformatics and
computational biology, with tested reference implementations of the non-obvious procedures.

The guides are written for agents but are meant to be readable by a person with intermediate statistics. Each rule
states what to do and why, its cost and when to deviate; claims cite the literature (`OMICS_REFERENCES.md`,
`STATISTICS_REFERENCES.md`).

For a reading route and common edit locations, see [CODE_MAP.md](CODE_MAP.md).

## Contents

| File | Scope | Status |
|---|---|---|
| `guidelines/CODING_GUIDELINES.md` | Code, data, provenance, deposits in public archives, licensing, reproducibility, testing, project documentation and human reading routes (`AGENTS.md`, `PROJECT_CONTEXT.md`, `CODE_MAP.md`) | stable |
| `guidelines/AGENTIC_GUIDELINES.md` | Agent working discipline: scope, evidence, verification, claims, decisions, unattended batches, delegation, confidential material, handoffs, iteration | stable |
| `guidelines/MANUSCRIPT_GUIDELINES.md` | Manuscripts built on the analyses: traceability of figures, tables and numbers, claims, citations, pre-submission review, revisions, writing | stable |
| `guidelines/STATISTICS_GUIDELINES.md` | Design, test choice, multiple testing, resampling, reporting | stable |
| `guidelines/RNASEQ_BULK_GUIDELINES.md` | Bulk RNA-seq from reads to differential expression and enrichment | stable |
| `guidelines/SCRNASEQ_GUIDELINES.md` | Single-cell and single-nucleus RNA-seq (10x, STARsolo, scverse) | stable |
| `guidelines/SPATIAL_GUIDELINES.md` | Visium, Xenium, MERFISH | stable |
| `guidelines/META_ANALYSIS_GUIDELINES.md` | Combining studies, general and omics | stable |
| `guidelines/SEX_INFERENCE_GUIDELINES.md` | Sex-chromosome complement from expression; reference routing | stable |
| `guidelines/SAMPLE_IDENTITY_GUIDELINES.md` | Duplicates, swaps, mixtures, genotype fingerprints | stable |
| `guidelines/DECONVOLUTION_GUIDELINES.md` | Cell-type composition of bulk samples | stable |
| `guidelines/HPC_GUIDELINES.md` | Shared clusters with Slurm: storage roles, staging and promotion, containers, jobs, agents on clusters | stable |
| `guidelines/MICROBIAL_PROFILING_GUIDELINES.md` | Taxonomic profiling of the non-host reads left over from host RNA-seq: protocols, controls, host removal, databases, profilers and parameter tiers, consensus, contaminants, statistics | stable |
| `guidelines/RNASEQ_LONGREAD_GUIDELINES.md` | Long-read RNA-seq (ONT cDNA and direct RNA, PacBio Iso-Seq and Kinnex): design, basecalling, alignment, discovery and catalogue merging, curation, novelty and population context, quantification, DTE/DTU, targeted clinical splicing, single cell | draft |
| `guidelines/hpc_sites/` | Site profiles (facts of one cluster, dated): `DIPC_HYPERION.md` | — |
| `guidelines/GLOSSARY.md` | Plain definitions of the technical terms of the guides (handoff, pull request, provenance, run, …), each with the rules that govern it | 1.1.0 |
| `guidelines/FIGURE_GUIDELINES.md` | Figures | planned |
| `references/` | `OMICS_REFERENCES.md` / `.bib`, `STATISTICS_REFERENCES.md` / `.bib`, `MAINTAINABILITY_REFERENCES.md`, `SOURCE_REPOS.toml` (maintenance only) | — |
| `recipes/` | Reference implementations and tests; coverage in `recipes/README.md` | 0.23.0 |
| `templates/CODE_MAP.template.md` | Adaptable human reading guide: dependencies, walkthrough and common edits | stable |
| `CHANGELOG.md` | Changes per guide (semantic versioning per file) | — |
| `TODO.md` | Planned work not yet in the guides, recipes or tooling | — |
| `RULE_IDS.tsv` | Registry of rule identifiers (active and retired) | — |

Scope: human and mouse; bulk RNA-seq, sc/snRNA-seq, spatial transcriptomics; microbial reads left over from host
RNA-seq (not metagenomics). Python first (scverse); R through
scripts with a file interface when no validated Python implementation exists. Not covered: CITE-seq, multiome,
TCR/BCR.

See the [Git and DVC notebook example](recipes/notebook_project/README.md) for a runnable reading route,
a clean rebuild and a README index generated from declared dependencies.

## Use in a project

1. Copy `guidelines/CODING_GUIDELINES.md`, `guidelines/AGENTIC_GUIDELINES.md`, `guidelines/GLOSSARY.md` and the
   domain guides the project needs (plus any companion guides they cite), **verbatim**, into `guidelines/` at the project root; for clusters,
   the site profile into `guidelines/hpc_sites/`; and the `*_REFERENCES.md` files from `references/` into
   `guidelines/references/` (copy `*_REFERENCES.bib` only if writing a manuscript; `CODING_GUIDELINES.md` §0,
   `CODE-USE-001`):

   ```bash
   UPSTREAM=/path/to/agent-coding-guidelines   # a clone at a pinned commit
   mkdir -p guidelines/references
   cp "$UPSTREAM"/guidelines/{CODING,AGENTIC,STATISTICS,SCRNASEQ}_GUIDELINES.md "$UPSTREAM"/guidelines/GLOSSARY.md guidelines/
   cp "$UPSTREAM"/references/*_REFERENCES.md guidelines/references/
   mkdir -p guidelines/hpc_sites && cp "$UPSTREAM"/guidelines/hpc_sites/DIPC_HYPERION.md guidelines/hpc_sites/  # clusters only
   cp "$UPSTREAM"/tools/build_core.py guidelines/
   ```
2. Create `AGENTS.md` (entry point for agents; add one-line pointers such as `CLAUDE.md` with `@AGENTS.md` or
   `GEMINI.md` with `@./AGENTS.md`) and `PROJECT_CONTEXT.md` with
   the structure of `CODING_GUIDELINES.md` §2. Adaptations go to *Overrides* in `PROJECT_CONTEXT.md`, never into the
   copied guides; *Overrides* starts with the line `Adopted guides:` (each copied guide and its version), and refers
   to rules by their stable identifier (e.g. `SC-QC-003`; registry in `RULE_IDS.tsv`).
   Add a human reading route following `CODING_GUIDELINES.md` §2 (`CODE-PROJ-010` to `012`): adapt
   [`templates/CODE_MAP.template.md`](templates/CODE_MAP.template.md) into `CODE_MAP.md`, or put a short route in
   the README for a small project. Link it from the README and `PROJECT_CONTEXT.md`; verify its paths and examples.
   The template is adapted to the project, unlike the verbatim guidelines.
3. Generate the reading tiers that `AGENTS.md` points to (`CODING_GUIDELINES.md` `CODE-USE-009`): the rationale-stripped
   core read before any work, the level-1 guide router (`ROUTER.md`), per-guide level-2 routers (`<GUIDE>.router.md`
   with line ranges, token estimates and `###` subsections for large sections), and a compact view per guide.

   ```bash
   python guidelines/build_core.py            # writes guidelines/routing/ from guidelines/ and PROJECT_CONTEXT.md
   python guidelines/build_core.py --check    # fails when guidelines/routing/ is stale
   ```

   Run the check in the project's pre-commit, e.g. as a local hook with
   `entry: python guidelines/build_core.py --check`, `language: system`, `pass_filenames: false` and
   `files: ^(guidelines/|PROJECT_CONTEXT\.md)`.
4. For recipes, install this repository at a pinned commit (see `recipes/README.md`) or vendor the modules as
   described in `CODING_GUIDELINES.md` §26 (recipes). With the recipes installed, run
   `python -m recipes.common.workspace project check` in CI: it checks the documents above, `PROJECT_CONTEXT.md`,
   the `Adopted guides:` line against the copies and the repository's hygiene.
5. To update, compare the project's copies with upstream using `CHANGELOG.md`; MAJOR versions may retire rules or
   change their meaning; identifiers are never reassigned (`CODE-USE-008`), so review the overrides that point to
   retired or changed rules. Copy `tools/build_core.py` again and regenerate `guidelines/routing/`; it reports
   identifiers cited in *Overrides* that no adopted guide holds any more, and `workspace project check` reports
   copies whose version no longer matches `Adopted guides:`.

## Development

Recipes require Python 3.12 or newer; the `scrnaseq` extra requires Scanpy 1.12 or newer
for precomputed neighbour distances. CI tests Python 3.12, 3.13 and 3.14.

```bash
pip install -e ".[scrnaseq,bulk,dev]" pre-commit
pre-commit install              # once per clone: the checks below run on every commit
pre-commit run --all-files      # line endings, YAML/TOML, large files, ruff, shellcheck, rule IDs, guides, versions
pytest -m "not r"               # Python recipe tests
pytest -m r                     # R-backed tests: need RECIPES_RSCRIPT (or Rscript on PATH) with the R packages
```

The pre-commit hooks run `tools/rule_ids.py assign` and `check` (identifiers and `RULE_IDS.tsv`),
`tools/check_guides.py` (citation keys, cross-references, recipe paths, versions) and `tools/check_versions.py`
(a changed guide bumps its version and has a `CHANGELOG.md` entry, `CODE-USE-007`).

`tools/build_core.py` (copied into projects, *Use in a project*, step 3) generates the reading tiers of a set of guides:
`CORE.md` (normative text of sections whose *Read when* line starts with `always` and rules whose first sub-item is
`*Read when:* always.`, stripped of rationale with source line ranges), `ROUTER.md` (level 1: one line per adopted
guide), `<GUIDE>.router.md` (level 2: one line per non-core section with line ranges, token counts and `###` subsection
ranges for sections above ~1,500 tokens), and `<GUIDE>.compact.md` (identifier, headline, *Deviate when* / *Scope*),
marking rules cited in the *Overrides* of `PROJECT_CONTEXT.md`. `tools/lookup_rule.py <ID | GUIDE §N>` fetches a single
rule or section with its exact line range without reading a whole guide. `guidelines/routing/` is ignored by git here;
in an adopting project, `--check` fails when `guidelines/routing/` is stale.

CI (`.github/workflows/ci.yml`) runs on pushes to `main`, pull requests, weekly and on demand:

| Job | Runs when | What |
|---|---|---|
| Guides and lint | always | the pre-commit hooks on all files; version and changelog check against the previous commit |
| Recipes (Python 3.12, 3.13, 3.14) | a file under `recipes/` or `tools/`, `pyproject.toml` or the CI changed | `pytest -m "not r"` (recipe and tool tests) |
| Install from the built wheel | as above | install in a clean environment; import and package data (R scripts and `.tsv` data) |
| Recipes backed by R | an `*.R` file changed, or a file that depends on R (`tools/ci_scope.py`) | R with scran, scDblFinder, tximport, DESeq2; `pytest -m r`, where a skip is a failure |

`tools/ci_scope.py` decides the last three jobs (`python` gates the Python test matrix and the wheel check; `r` gates
the R-backed job): a file depends on R when it calls R or names an R script or `RECIPES_REQUIRE_R`, when a test
marked `r` uses it, or when such a file imports it; it checks the files before and after the change, so adding or
removing a call to R also triggers the R job. Scheduled and manual runs run every job.

## Maintenance: upstream sources

Some guides adapt the content of other repositories (§0 of each guide lists its sources). `references/SOURCE_REPOS.toml`
records, for each such repository, the commit last reviewed and the files followed in it, each with a status
(`integrated`, `deferred`, `watch`, `not-integrated`) and where it was adapted.

- On the first day of each month, `.github/workflows/sources.yml` runs `tools/check_sources.py`, which compares each
  repository with its reviewed commit through the GitHub API. When a followed file with status `integrated`,
  `deferred` or `watch` changed, it opens an issue labelled `source-review` with the list (or comments on the open
  one). Run it by hand from the Actions tab (*Run workflow*), or locally with `python tools/check_sources.py`.
- The review adapts what is worth adapting in a pull request that also records the commit it covered:
  `python tools/check_sources.py mark-reviewed <name> <commit>`. A review that adapts nothing still records the
  commit, and says why in the pull request. A scheduled agent drafts that pull request from the issue; it never merges
  it.
- To follow a new repository, add its `[[repo]]` block with the commit reviewed and the globs of the files adapted.

## License

MIT (`LICENSE`), for the guidelines, references and code.

`guidelines/AGENTIC_GUIDELINES.md` adapts text from the Co-Scientist toolkit by the Shocklab, University of Cape
Town (<https://github.com/shocklab/co-scientist-toolkit>), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): its working rules (`guidance/CLAUDE-starter.md`,
`guidance/paper-CLAUDE.md`, `guidance/handoff-CURRENT.md`) and the skills `fable-mode`, `pre-register`,
`convergence-check`, `decision-page` and `claim-fact-checker`. The text was rewritten as rules, generalised and
extended; §0 of the guide lists the sources.

`guidelines/MANUSCRIPT_GUIDELINES.md` adapts text from the same toolkit (CC BY 4.0): `guidance/paper-CLAUDE.md`
(itself adapted from Dominik Lukeš's agents-for-reproducibility course), the *Writing* and *Research papers*
sections of `guidance/CLAUDE-starter.md`, and the skills `paper-review` (review templates adapted from Dominik
Lukeš's paper-reviewer skill, MIT), `claim-fact-checker` (adapted from Dominik Lukeš's agent skills, MIT),
`reference-verifier` and `convergence-check`. §0 of the guide lists the sources.

The rules added to `guidelines/CODING_GUIDELINES.md` in 3.7.0 (`CODE-LANG-004` shell traps, `CODE-DOC-005`,
`CODE-NUM-013`, `CODE-PROV-006`, `CODE-TEST-009`, `CODE-TEST-010`, `CODE-VAL-004`) adapt the *Shell commands*,
*Verifying work* and *Writing* sections of `guidance/CLAUDE-starter.md` and the results archive of
`guidance/paper-CLAUDE.md` from the same toolkit (CC BY 4.0).

`STAT-DES-010` to `STAT-DES-012` in `guidelines/STATISTICS_GUIDELINES.md` 2.1.0 adapt the forking-paths guard, the
append-only deviations and the pilot decision rule of the toolkit's `pre-register` skill (CC BY 4.0).

`guidelines/AGENTIC_GUIDELINES.md` 1.1.0 also adapts text from superpowers by Jesse Vincent and Prime Radiant
(<https://github.com/obra/superpowers>, MIT licence, Copyright (c) 2025 Jesse Vincent): the skills `brainstorming`,
`writing-plans`, `executing-plans`, `requesting-code-review`, `receiving-code-review`,
`verification-before-completion`, `subagent-driven-development`, `dispatching-parallel-agents`,
`systematic-debugging` and `writing-skills`, and two of its design notes. §0 of the guide lists the sources.
