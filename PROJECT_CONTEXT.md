# Project context: agent-coding-guidelines

## 1. Purpose

Project-agnostic coding, statistical, domain and agentic guidelines for AI coding agents and human reviewers in
bioinformatics and computational biology, paired with tested reference implementations (`recipes/`) and
documentation/routing maintenance tools (`tools/`). See [`README.md`](README.md) and [`CODE_MAP.md`](CODE_MAP.md).

## 2. Stack

- Python 3.12+ (CI tests 3.12, 3.13, 3.14); guide-maintenance scripts in `tools/` use the Python standard library only.
- Recipe dependencies declared in [`pyproject.toml`](pyproject.toml) (`numpy`, `pandas`, `scipy`, `polars`,
  `statsmodels`, `anndata`, `pyarrow`; optional `[scrnaseq]`, `[bulk]`, `[dev]`).
- Optional R scripts (`recipes/**/*.R`): R with `scran`, `scDblFinder`, `SingleCellExperiment`, `tximport`, `Matrix`,
  `optparse` (and `DESeq2` for concordance tests).
- Static checks: `pre-commit`, `ruff` (line length 99, numpy docstrings), `shellcheck`.

## 3. Layout

- `guidelines/`: canonical normative guides (`*_GUIDELINES.md`) and cluster site profiles (`hpc_sites/`), copied
  verbatim by downstream projects (`CODE-USE-001`).
- `guidelines/routing/`: gitignored in this upstream repo; generated in adopting projects by `tools/build_core.py`.
- `recipes/`: tested Python/R/shell reference implementations (`recipes/README.md` indexes coverage).
- `recipes/notebook_project/`: standalone DVC example with its own environment, excluded from the recipes wheel.
- `tools/`: stdlib validation, registry, CI-scoping, lookup and routing-tier generators (`tools/tests/`).
- `references/`: literature notes (`*_REFERENCES.md` / `.bib`), maintainability notes and `SOURCE_REPOS.toml`.
- `templates/`: adaptable project templates (`CODE_MAP.template.md`).
- Exempt from default agent grep (`.rgignore`): `references/*.bib`, `CHANGELOG.md`, `RULE_IDS.tsv`.

## 4. Domain vocabulary

- Rule identifiers: `PREFIX-TOPIC-NNN` registered in `RULE_IDS.tsv` (active / retired; never reused, `CODE-USE-008`).
- Routing format: every numbered section (`## N.`) opens with `*Read when:* ...`; every rule opens with a bold
  headline of at most 25 words (`tools/check_guides.py`).

## 5. Data model and invariants

- `RULE_IDS.tsv` is generated from `guidelines/*_GUIDELINES.md` by `tools/rule_ids.py assign` and verified by `check`.
- Every DOI in `references/*_REFERENCES.md` matches exactly one entry in its sibling `.bib` file (`tools/check_guides.py`).
- Every modified `guidelines/*_GUIDELINES.md` bumps its header `Version MAJOR.MINOR.PATCH` (`CODE-USE-007`) and adds a
  matching `### <FILE> [<VERSION>]` heading in `CHANGELOG.md` (`tools/check_versions.py`).

## 6. Conventions

- Line endings: LF (`eol=lf` in `.gitattributes`); explicit `encoding="utf-8"` and `newline="\n"` on file writes.
- Guide versioning follows `CODE-USE-007` (MAJOR only when existing overrides may break; MINOR for new/refined rules;
  PATCH for clarifications).
- Code style: `ruff` (`E, F, I, B, UP, N, D`, `line-length = 99`, NumPy docstring convention).

## 7. Interfaces

- Downstream projects copy `guidelines/*_GUIDELINES.md`, `guidelines/hpc_sites/*.md`, `references/*_REFERENCES.md`
  (and `.bib` for manuscripts), and `tools/build_core.py` verbatim, and install `recipes/` at a pinned commit.
- External consumers rely on stable rule IDs (`RULE_IDS.tsv`), `recipes/` public signatures, and `tools/build_core.py`
  CLI flags (`--guides`, `--context`, `--out`, `--check`).

## 8. Overrides

- Adopted guides: this repository is the upstream source of all guides in `guidelines/`.
- `CODE-DATA-001` (`recipes/microbial/`): `recipes/microbial/*.py` uses `pandas.DataFrame` (including MultiIndex
  `(sample, profiler)` tables) instead of `polars` because downstream microbiome/taxpasta tables and multi-index
  pivots rely on `pandas` indexing; `recipes/scrnaseq/` and `recipes/bulk/` keep `polars` as default.
- `CODE-USE-009` (upstream repository): `guidelines/routing/` is gitignored here so upstream commits never carry
  stale generated tiers; run `python tools/build_core.py` locally whenever inspecting generated tiers.
- `CODE-LANG-004` (`recipes/hpc/stage.sh`): kept in Bash slightly above 100 lines (123 lines) because it wraps
  `rsync`, `sha256sum` and `realpath` directly on cluster login nodes without requiring a Python environment.

## 9. Decisions log

- 2026-12-24: Exploratory work lives in `_research/` and `_sandbox/` with dated folders, outside Git; maintained
  notebooks use three-digit reading positions independent of dependencies; outputs go to dated run directories
  sealed when used and tracked in `RUNS.tsv`; one tool, `recipes/common/workspace.py`, implements the checks and the
  run workflow. Merged from two external proposals after a step-by-step review; DVC stays optional.

- 2026-12-06: Added root `AGENTS.md` (plus `CLAUDE.md`/`GEMINI.md` pointers), `PROJECT_CONTEXT.md`, `.rgignore` and
  `tools/lookup_rule.py`; upgraded `tools/build_core.py` to 2-level routing (`ROUTER.md` → `<GUIDE>.router.md`) with
  line ranges, token estimates, `###` subsection expansion and rationale-stripped `CORE.md`.
