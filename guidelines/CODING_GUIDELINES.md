# Coding guidelines

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 4.21.0 (2026-12-25)
>
> The key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT** and **MAY** are used as in
> RFC 2119. Bracketed keys such as `[Ewels 2020]` point to `OMICS_REFERENCES.md` (`references/` upstream,
> `guidelines/references/` in a project). MUST rules are hard constraints, reserved for conditions of validity that can be checked. SHOULD rules
> are strong defaults (methods, thresholds, tools); deviating from them requires a reason stated in the change or in
> `PROJECT_CONTEXT.md`. When a MUST rule is followed by *Deviate when*, the situation described there is outside the
> scope of the rule, not an exception to it. A rule stated without a key word (e.g. "**Default: Harmony**") is a
> default with the force of SHOULD.
>
> Every rule has a stable identifier (e.g. `SC-QC-004`) written after its list marker; overrides and
> discussions refer to rules by identifier (§0, rule identifiers).

## 0. How to use this document

*Read when:* you copy these guidelines into a project, adapt or override a rule, decide which guide applies when two
conflict, cite a rule by its identifier, edit, version or add a rule of a guideline file, mark a rule or section as
core, or generate the reading tiers (`guidelines/routing/`).

* `CODE-USE-001` **This file is project-agnostic. Copy it *verbatim* into the folder `guidelines/` at the root of every
  project**, together with `AGENTIC_GUIDELINES.md`, `GLOSSARY.md`, the domain guidelines (and any companion guides their
  rules require) and, for clusters, the site profile (`guidelines/hpc_sites/`); copy the `*_REFERENCES.md` files the
  guides cite to `guidelines/references/` (copy `*_REFERENCES.bib` only when the project writes a manuscript,
  `MANUSCRIPT_GUIDELINES.md`). In the upstream repository, guides and site profiles are under `guidelines/` and
  reference files under `references/`. `AGENTS.md`, `PROJECT_CONTEXT.md` and `README.md` stay in the project root.
* `CODE-USE-002` **Everything specific to a project (stack details, layout, vocabulary, data invariants,
  conventions, interfaces, decisions) goes into `PROJECT_CONTEXT.md`** (see §2, documentation
  set). A human reading route lives in `CODE_MAP.md` or the README and links to those facts rather than duplicating them.
* `CODE-USE-003` **Do not edit the copy of this file to adapt it to a project; record adaptations in the
  *Overrides* section of `PROJECT_CONTEXT.md`.**
  * *Read when:* always.
  * *Why:* the copy stays comparable with upstream and can be updated without losing project decisions.
* `CODE-USE-004` **`PROJECT_CONTEXT.md` takes precedence over this guide only for rules explicitly listed under
  *Overrides*.**
  * *Read when:* always.
* `CODE-USE-005` **Domain guidelines from the same repository (statistics, single-cell, RNA-seq, …) are copied
  alongside this file when relevant to the project** and follow the same override mechanism.
* `CODE-USE-006` **Resolve conflicts between guidelines in a fixed order**: `PROJECT_CONTEXT.md` *Overrides*, then the
  most specific domain guideline for the question at hand (e.g. `SEX_INFERENCE_GUIDELINES.md` on reference routing over
  `RNASEQ_BULK_GUIDELINES.md`), then the more general one, then this file. A conflict between domain guidelines that
  this order does not resolve is decided in *Overrides* and reported upstream. The adopted guidelines and their versions
  are listed at the start of *Overrides* (§2, required structure).
* `CODE-USE-007` **Version each guideline file by whether overrides written against the previous version still
  apply, and record every change in `CHANGELOG.md`.** Every guideline file carries a semantic version:
  * MAJOR: an override may no longer apply. A rule is removed (its identifier retired), or what it requires is
    reversed or replaced, so that an override written against the previous text no longer describes a deviation from
    it.
  * MINOR: overrides still apply. New rules; a requirement added to a rule; the scope of a rule narrowed or widened;
    sections reorganized or renumbered without changing rules (identifiers are kept).
  * PATCH: wording or clarifications that do not change what a rule requires.
  * When the level does not follow plainly from the list, the changelog entry says why (e.g. "MINOR: the rule keeps
    its scope and refines the counting option").
  * *Why:* the version tells a project whether its *Overrides* need review. A requirement added to a rule, or a scope
    narrowed or widened, changes what a project must do, so it is more than a PATCH; it leaves each override pointing
    to the same rule and the same requirement it replaced, so it is less than a MAJOR.
* `CODE-USE-008` **Every rule carries a stable identifier**, `PREFIX-TOPIC-NNN`, written as inline code after its list
  marker (a rule is a top-level list item of a section with rules), e.g. `SC-QC-004`: the prefix names the guide (one
  per guide, as listed in `RULE_IDS.tsv`), the topic names the section where the rule was created, and the number is
  sequential within the topic.
  * Identifiers are never renumbered or reused. A rule moved to another section keeps its identifier; a removed
    rule's identifier is marked `retired` in `RULE_IDS.tsv`; a new rule takes the next free number of its topic
    (`tools/rule_ids.py assign`).
  * Overrides, decisions and discussions refer to rules by identifier (the section number MAY be added for
    readability: `SC-QC-003` (§4.2)).
  * *Why:* section numbers change when text is added or reorganized; an override that points to "§4.2, second
    bullet" silently points to another rule after an edit, while an identifier does not move.
* `CODE-USE-009` **Write every guide in the routing format, and have agents read the tiers generated from it rather
  than whole guides.**
  * Routing format: every numbered section opens with a `*Read when:*` line that lists the situations calling for
    it (tasks, tools, symptoms), and every rule opens with a bold headline of at most 25 words that states what it
    requires (`tools/check_guides.py`). *Read when* lines and headlines decide what to read; the full text of the
    section governs (`AGT-EVID-007`).
  * Core: a section whose *Read when* line starts with `always`, or a rule whose first sub-item is
    `*Read when:* always.`, applies to every task and is read before any work. Mark as core only what applies to
    every task of every project that adopts the guide; keep the core short.
  * Tiers: the project copies the upstream `tools/build_core.py` verbatim to `guidelines/build_core.py` and
    generates with it `guidelines/routing/` from its copied guides and its *Overrides*: `CORE.md` (normative text
    of the core rules, stripped of *Why*/*Trade-off*/*Example* prose with line ranges back to the source guide),
    `ROUTER.md` (level 1: one line per adopted guide), `<GUIDE>.router.md` (level 2: one line per section with line
    ranges, token estimates, and `###` subsection indices for sections above ~1,500 tokens) and `<GUIDE>.compact.md`
    (identifier, headline, *Deviate when* / *Scope*, used to narrow large sections before reading in full).
    It regenerates them in the change that copies or updates a guide or edits *Overrides*, checks that they are
    current (`python guidelines/build_core.py --check`, e.g. as a pre-commit hook), and never edits them by hand.
  * Cold walk test: validate changes to routing or project navigation with an agent that has no prior memory of the
    repo (`AGT-INSTR-004`): it MUST (a) reach the governing section with at most two index lookups (`ROUTER.md`,
    then `<GUIDE>.router.md`; a compact view used to narrow counts as a third) and one read of the source, (b) load
    at most ~8,000 tokens for `CORE.md`, `ROUTER.md`, the guide's router and the routed section or subsection, (c)
    see every override without reading whole guides, and (d) follow no broken relative link. A section that cannot
    meet (a) and (b) is divided into `###` subsections.
  * Backstops: the `AGENTS.md` template (§2) names the sections read at fixed stages whatever the router selects,
    and results others will build on pass a fresh-context review (`AGT-REV-001`). When an agent missed a section
    that applied, correct its *Read when* line upstream (`AGT-INSTR-001`).
  * *Why:* reading the coding and agentic guides whole, plus the domain guides, costs about 50,000 to 72,000 tokens
    before any work. Repository context files did not generally improve task success and raised inference cost by
    over 20% (Gloaguen et al., arXiv:2602.11988 v3); adherence to instructions falls, and favours the earlier ones,
    as their number grows (IFScale, arXiv:2507.11538); selecting by when-to-use descriptions in one step is enough
    (arXiv:2607.17598), and the two indices apply that step twice, to guides and then to sections, so that neither
    index grows long. The core keeps the rules that every task needs in front of the agent; the router brings in
    the rest when it applies.
  * *Trade-off:* a section whose *Read when* line does not name the situation at hand is not read; the backstops and
    the corrections to *Read when* lines reduce that risk, and a generated file can go stale (hence `--check`).
  * *Deviate when:* the agent cannot read files before work, or the project adopts few and short guides; read the
    guides whole and say so in `PROJECT_CONTEXT.md`.

The maintainability additions in 4.2.0 draw on the resources and adaptation notes in
`references/MAINTAINABILITY_REFERENCES.md` (upstream: `references/`; copied projects: `guidelines/references/`).

## 1. Priority order

*Read when:* always; it decides which goal yields when two rules or goals pull in different directions (correctness,
readability, compatibility, consistency with the existing code, brevity, performance).

When rules or goals conflict, prioritize:

**correctness > readability > backward compatibility > consistency with the existing codebase >
brevity > performance**

## 2. Project documentation set

*Read when:* you set up a project for agents; write or update `AGENTS.md`, `CLAUDE.md`, `PROJECT_CONTEXT.md`,
`README.md` or `CODE_MAP.md`; add a project document; or change a convention, interface, threshold, invariant or entry
point those files describe.

* `CODE-PROJ-013` **Every project developed with agents MUST contain the required documentation set.** Include at least:

  | File | Content |
  |---|---|
  | `AGENTS.md` | Entry point read automatically by coding agents. Pointers only (template below). |
  | `PROJECT_CONTEXT.md` | Project-specific decisions and constraints for development (structure below). |
  | `guidelines/CODING_GUIDELINES.md` | This file, unmodified (with copied domain guidelines, `*_REFERENCES.md` and `GLOSSARY.md`, §0). |
  | `guidelines/AGENTIC_GUIDELINES.md` | Agent working discipline, unmodified (referenced by the `AGENTS.md` backstops). |
  | `guidelines/routing/` | Reading tiers generated from the copied guides and *Overrides* (`CODE-USE-009`); never edited by hand. |
  | `README.md` | What the project does, how to install it, how to run it, where outputs go. |

  Add further documents only when they carry information that does not fit the above, e.g.
  `PROJECT_SCOPE.md` (scientific scope and design rationale), `DECISIONS.md` (if the decisions log
  outgrows `PROJECT_CONTEXT.md`), copied domain guidelines in `guidelines/` (`STATISTICS_GUIDELINES.md`,
  `SCRNASEQ_GUIDELINES.md`, `RNASEQ_BULK_GUIDELINES.md`, …), handoff files in `handoffs/` (`AGENTIC_GUIDELINES.md`
  §11, sessions and handoffs), the manuscript and its claims table in `paper/` (`MANUSCRIPT_GUIDELINES.md` §1,
  layout and inputs), and, for repositories that are published, `LICENSE`, `CITATION.cff` and
  `CHANGELOG.md`. A repository shared with collaborators or the public also has `CONTRIBUTING.md` (setting up the
  environment, checking the installation, the checks that must pass, how to propose changes, what must not be
  shared) and a contact in `README.md`.
  * Pending work lives in one inventory, declared in `PROJECT_CONTEXT.md` §3: `TODO.md` or the issues of the same
    repository by default, or an external tracker or logbook when the user keeps one. Handoffs, notes and code
    comments link to it instead of copying it (`CODE-DOC-009`).

* `CODE-PROJ-014` **Multi-stage analyses with checkpoints MAY isolate each stage in a numbered folder with a `CONTEXT.md` contract.**
  For repeatable multi-stage pipelines (e.g. `stages/01_qc/`, `stages/02_integration/`), each stage folder MAY hold
  a short `CONTEXT.md` naming exact working inputs, reference inputs, what NOT to load, outputs (`output/`) and one
  explicit check (human review, script or verdict file) that gates the next stage.
  * *Why:* scoping each stage on disk keeps step context small (<8,000 tokens) and makes pipeline state inspectable
    without orchestration code (ICM pattern).
  * *Deviate when:* the project is a single script, exploratory notebook or library without repeating checked stages;
    do not add stage folders where `PROJECT_CONTEXT.md` and `CODE_MAP.md` already suffice.

### `AGENTS.md` template

* `CODE-PROJ-015` **`AGENTS.md` MUST NOT duplicate rules or project facts.** It only points to the files that hold them, so there is
  a single source of truth; project-specific facts (including external logbooks, `AGT-REP-006`) live in
  `PROJECT_CONTEXT.md`.

```markdown
# Agent instructions

Before any work in this repository, read and follow, in this order:

1. `PROJECT_CONTEXT.md` — project-specific decisions; its *Overrides* section takes
   precedence over the guidelines for the rules it lists.
2. `guidelines/routing/CORE.md` — normative rules that apply to every task.
3. `guidelines/routing/ROUTER.md` — level-1 router (one line per adopted guide); open only the
   `guidelines/routing/<GUIDE>.router.md` matching the task, then read the exact line ranges listed there. For
   sections above ~1,500 tokens, use the subsection line ranges or `guidelines/routing/<GUIDE>.compact.md` to narrow
   first. Look again when the task moves to another stage (analysis, code, cluster job, report). Site profiles are
   in `guidelines/hpc_sites/`.

Look up a technical term in `guidelines/GLOSSARY.md` when its meaning in the guides is not certain.

Do NOT load by default:
- whole `guidelines/*_GUIDELINES.md` files (read only the routed line ranges);
- `guidelines/references/*` unless verifying a specific citation or writing a manuscript;
- `CHANGELOG.md` beyond recent entries when updating an adopted guide.

Whatever the router selects, read in full:

- before reporting a result or claiming that work is done: `guidelines/AGENTIC_GUIDELINES.md` §5 (verification) and
  §6 (claims and reports);
- before integrating delegated work or a result others will build on: `guidelines/AGENTIC_GUIDELINES.md` §15
  (reviews), and have it reviewed with a fresh context.

If `guidelines/routing/` is missing or stale, read `guidelines/CODING_GUIDELINES.md`,
`guidelines/AGENTIC_GUIDELINES.md` and the domain guides the task touches whole, and say so.
```

The stage list is a backstop for sections the router misses (`CODE-USE-009`); keep it to stages that every project
has, and add a project's own stages under *Conventions* of `PROJECT_CONTEXT.md`, not here.

For agents that read another entry filename, add a one-line pointer to `AGENTS.md`, never a second copy:
`CLAUDE.md` holds `@AGENTS.md`, `GEMINI.md` holds `@./AGENTS.md`, and any other tool gets `Read AGENTS.md first.`.

### Required structure of `PROJECT_CONTEXT.md`

* `CODE-PROJ-016` **`PROJECT_CONTEXT.md` MUST keep all nine sections in order and mark inapplicable ones `None.`** Keeping an
  inapplicable section with the text `None.` makes its absence an explicit decision rather than an omission.
  * `workspace project check` (`recipes/common/workspace/`, in CI) checks this rule with the documentation set
    (`CODE-PROJ-013`), the `Adopted guides:` line against the copies (`CODE-PROJ-008`, `CODE-USE-007`), the
    paths in `CODE_MAP.md` and `README.md` (`CODE-PROJ-012`), `.gitignore` (`CODE-VCS-005`), the lockfile and
    licence inventory (`CODE-REPRO-004`, `CODE-LIC-002`), absolute paths in code (`CODE-CONF-002`), files tracked
    under `data/` or `results/` (`CODE-PROV-002`) and the `pipeline_deviations` block (`CODE-PIPE-004`).

1. `CODE-PROJ-001` **Purpose** — one paragraph; link to `README.md` / `PROJECT_SCOPE.md` for detail.
2. `CODE-PROJ-002` **Stack** — languages, key libraries, external tools **with versions**, environment name and
   how to create it.
3. `CODE-PROJ-003` **Layout** — directories, what goes in each, where inputs and outputs live, which paths
   these guidelines apply to and which are exempt, including exploratory roots by storage role, the project
   type in free text (`AGT-EXP-003`) and, when needed, the credentials folder (`CODE-CONF-007`).
4. `CODE-PROJ-004` **Domain vocabulary** — controlled labels, categorical values and column names, and the
   module where they are declared (see §6, controlled vocabulary).
5. `CODE-PROJ-005` **Data model and invariants** — atomic tables, entity keys, derivation rules, filters that
   define each table (see §7, tables and schemas).
6. `CODE-PROJ-006` **Conventions** — coordinate systems, genome build and annotation release, units,
   normalization, thresholds and their rationale (see §11, numerical code).
7. `CODE-PROJ-007` **Interfaces** — outputs consumed by notebooks, other repositories or people; sibling
   libraries that MUST be reused rather than copied (see §21, interfaces).
8. `CODE-PROJ-008` **Overrides** — first, the version of each adopted guideline file, as one line
   `Adopted guides: CODING_GUIDELINES.md 4.13.0, AGENTIC_GUIDELINES.md 1.8.0, …`; then every deviation
   from them, one list item each that starts with the identifier of the rule it replaces (e.g. `- SC-QC-003: …`,
   or several listed before the colon), then the replacement rule and the reason; identifiers cited later in the
   item are references, not overrides. Deviations from a pipeline or recipe go in the `pipeline_deviations` block
   (`CODE-PIPE-004`); its `rule:` field marks the rule as overridden too.
9. `CODE-PROJ-009` **Decisions log** — dated entries: decision, rationale, affected outputs. MAY instead link to
   `DECISIONS.md`. A decision that comes from an exploration (`AGT-EXP-002`) adds its verdict. `clarification` and
   `discarded` get a short entry: question, verdict with one line of reason, and the `_research/` folder. `promoted`,
   and any finding that changes the maintained analysis without promoted code, get the full entry: question; inputs
   and environment; procedure and parameters; observed outcome, labelled provisional; whether the criterion was
   chosen after seeing the data (`AGT-CLAIM-005`); verdict; reproducibility (`reproducible_from_src`,
   `promoted_minimal_code` or `findings_only`). The commit of `src/` is recorded only with `reproducible_from_src`.
   `workspace research decision` writes the entry (`recipes/common/workspace/`).

* `CODE-PROJ-017` **Keep `PROJECT_CONTEXT.md` synchronized with the code.** A change that alters a convention, an interface, a
  threshold or a data invariant MUST update `PROJECT_CONTEXT.md` in the same change.

### Human reading guide

* `CODE-PROJ-010` **Provide a reading route for the person maintaining the code.** Projects with several interacting
  modules or notebooks SHOULD have a root `CODE_MAP.md`, linked from `README.md` and the *Layout* section of
  `PROJECT_CONTEXT.md`. For a single script or small notebook, a README section or opening Markdown cell is enough.
  Reuse an existing architecture guide when it answers the same questions. The upstream
  `templates/CODE_MAP.template.md` is a starting point to adapt, not a guideline to copy verbatim.
  * Include the purpose and intended reader; an ordered route through real entry points and key functions;
    a module responsibility table; a dependency diagram with a legend; one input-to-output walkthrough;
    and a table of common changes with the edit location, checks to run and outputs to regenerate.
  * Cover the important external libraries and tools: why each is needed, where the project calls it and where
    its versions are recorded. Link to the environment and API documentation; do not copy the dependency inventory.
  * For notebooks, identify their question, reading/execution order, input artefacts, imported functions and outputs.
    Use section headings to locate cells, not execution counts or fragile cell numbers.
  * *Why:* knowing how to run a project does not tell a returning reader where to change its behaviour.
    *Trade-off:* another document can drift; keep it at module level and link to contracts and decisions.
    *Deviate when:* the route fits clearly in the README or an existing guide; link to that location instead.
* `CODE-PROJ-011` **Map the implementation that exists.** Diagrams MUST define arrow direction and distinguish
  imports/calls from data flow. Mark external tools and generated files. Planned connections MUST be labelled as
  planned. An import graph alone does not establish runtime order or file dependencies.
  * Use Mermaid or a plain-text diagram plus a short explanation. Include the main boundaries, not every helper
    or transitive dependency. For a large project, link to a few focused maps.
  * *Why:* an unexplained arrow can mean either "uses" or "produces", suggesting the wrong change impact.
    *Trade-off:* a selective map omits detail; say what it covers and point to the source for the rest.
* `CODE-PROJ-012` **Maintain the map with the change.** When an entry point, dependency boundary or documented
  change route changes, update the affected map in the same change and verify its paths, symbols and commands.
  Document current relationships; keep their rationale and history in `PROJECT_CONTEXT.md` or its decisions log.
  * *Why:* stale navigation sends the maintainer to the wrong code. *Trade-off:* checking links costs time;
    stable file paths and symbol names need less upkeep than line numbers or copied implementations.

## 3. Languages and tooling

*Read when:* you choose a language or port a method from R; write or run a bash, R or other non-Python script; choose
Python libraries; create or export the conda environment; or decide where files go in the repository.

* `CODE-LANG-001` **Python 3.12+ is the default language.**
* `CODE-LANG-002` **Prefer a maintained Python implementation of an established method over calling R or another
  language.** Use it only if it is validated against the reference implementation; when results
  must match the reference (published method, comparison with prior work), state which
  implementation and version was used, and document known differences.
  * *Why:* one language keeps the environment, the data structures and the tests in one place, and Python code is
    easier for the project's readers to inspect. *Trade-off:* ports can differ numerically from the reference;
    hence the validation requirement.
  * *Deviate when:* no port exists, or the port is not validated for the analysis at hand.
* `CODE-LANG-003` **Use R, bash or other languages only when no adequate Python option exists or when the user
  requests it.** Isolate such code in standalone scripts with a file-based interface (inputs and
  outputs on disk, parameters on the command line) called from Python. Avoid in-process bridges
  such as `rpy2` unless there is a concrete reason.
  * *Why:* a file interface makes every intermediate result inspectable and lets each language run in its own
    environment; in-process bridges tie the versions of two runtimes together and fail in ways that are hard to
    reproduce.
* `CODE-LANG-004` **Bash is for glue only (calling tools, moving files, little data manipulation)**:
  * Rewrite a script in Python once it exceeds about 100 lines or needs non-trivial control
    flow.
  * Start every script with `set -euo pipefail`; quote all variable expansions.
  * Use `$(…)` rather than backticks and `[[ … ]]` rather than `[ … ]`; send errors to STDERR;
    put the logic in a `main` function called at the end of the file.
  * Scripts SHOULD pass `shellcheck`.
  * Add `set -E` and an `ERR` trap that reports the line, the command and the exit code to STDERR:
    `trap 'echo "ERROR line ${LINENO}: ${BASH_COMMAND} (exit $?)" >&2' ERR`. Do not discard STDERR (`2>/dev/null`)
    of a command whose failure aborts the script; tolerate expected failures explicitly (`|| true`).
    * *Why:* under `set -e`, a failing command whose STDERR is discarded ends the script with a non-zero code and an
      empty log. The trap does not fire in `if`/`while` conditions or `&&`/`||` lists; for a failing pipeline it
      names the last command of the pipeline, not necessarily the one that failed.
  * Write files from the shell with a quoted heredoc (`cat > file <<'EOF'`).
    * *Why:* in an unquoted heredoc the shell expands `$name`, `$(…)` and backticks, so code or configuration
      written through it can arrive with empty values and no error.
  * Wait for a background job by its PID (`job & pid=$!; wait "$pid"`), not by matching its command line with
    `pgrep -f` or `pkill -f`.
    * *Why:* when the waiting loop runs as `bash -c '…'` (as agents' tools run commands), its own command line
      contains the pattern, so `pgrep -f` matches the loop itself and it never ends, and `pkill -f` kills it.
  * Bound a command that can hang with `timeout <seconds> <command>` after checking that `timeout` exists
    (`CODE-EXT-002`, required executables).
    * *Why:* `timeout=120 command` is an environment assignment, not a limit: the shell runs the command with no
      time limit and no error.
  * A script that starts background processes (`tail -f`, a server, a monitor) stops them by PID when it exits
    (`trap 'kill "$pid"' EXIT`), and an agent checks for leftover processes at the end of a task.
    * *Why:* background processes started by a script are not stopped when the script ends; they keep running
      and holding files, ports or CPU.
* `CODE-LANG-005` **R code, when needed, follows the tidyverse style guide, is formatted with `styler` and linted
  with `lintr`.**
* `CODE-LANG-006` **Use the default Python stack unless the project overrides it.** Default Python stack (a project MAY
  override it in `PROJECT_CONTEXT.md`): polars for tables, NumPy/SciPy for numerics, `statsmodels` for statistical
  models, matplotlib/seaborn for figures, pytest for tests, ruff for linting and formatting.
* `CODE-LANG-007` **Environment: a conda environment plus `pip install -e .` of the project package.** Export the
  resolved environment (`conda env export --no-builds > environment.export.yml` or `conda-lock`)
  whenever dependencies change. The reproducible record is the `conda-lock` lock file; an export with `--no-builds`
  records package versions, not builds.
  * *Why:* an environment file with version ranges resolves to different packages months later; the lockfile
    records what actually ran. `conda-lock` solves the environment for each platform, and installing from its lock
    file does not run the solver again. `--no-builds` removes the build specification, so the same versions can be
    installed with other builds; the export still lists platform-specific dependencies (conda documents
    `--from-history` for a file meant for other platforms).
  * *Deviate when:* on a cluster, environments are images built from tracked definitions (`HPC-ENV-001`), and the
    definition and its lock file are the record; a project with Python dependencies only MAY use `venv` or `uv` with a
    lock file instead of conda.
* `CODE-LANG-008` **Default layout (a project MAY override it):
  `src/<package>/` library code, `src/scripts/` command-line drivers, `src/notebooks/`
  analysis notebooks, `tests/`, `data/` inputs, `results/` outputs.**
  These guidelines apply to library code, scripts and tests; notebooks follow §22 (notebooks).

## 4. General principles

*Read when:* you write or restructure a function, decide whether to split it or extract a helper, class or module, or
choose how much to compress logic into one expression.

* `CODE-PRIN-001` **Write clean, readable and maintainable code.**
* `CODE-PRIN-002` **Prefer simple, explicit solutions over clever or unnecessarily complex ones.**
* `CODE-PRIN-003` **Give each function one clear responsibility; split large or deeply nested logic into focused
  helpers when this improves clarity.** A function longer than about 40 lines is a signal to
  consider splitting it, not a hard limit.
* `CODE-PRIN-004` **Extract repeated logic into reusable helpers; do not introduce abstractions unless they
  genuinely simplify the code.**
* `CODE-PRIN-005` **Use descriptive names and intermediate variables when they make logic easier to follow.**
  Avoid compact one-liners that reduce readability; a comprehension SHOULD have at most one
  `for` clause and one condition.

* `CODE-PRIN-006` **Make the reading path explicit.** A coordinating function SHOULD read as a sequence
  of named domain steps at a similar level of detail. Keep helpers close to their use unless they belong to an
  existing cohesive module. Prefer explicit arguments and returned values over an opaque shared context object.
  * *Why:* readers need to follow inputs, decisions and outputs without reconstructing hidden state across files.
    *Trade-off:* explicit steps can take more lines; line count is not a measure of readability.
    *Deviate when:* a framework requires context objects; keep that boundary narrow and document what it carries.
* `CODE-PRIN-007` **Extract cohesive concepts.** Before introducing a helper, class or new
  module, identify its responsibility and the concrete duplication, independent testing need or complexity it
  removes. Avoid pass-through layers, generic managers and one-function files that only add navigation.
  * *Why:* excessive fragmentation can make simple code harder to understand than a cohesive longer function.
    *Trade-off:* some local repetition is cheaper than coupling unrelated operations; extract when the shared
    meaning is stable. *Deviate when:* an external API or a documented architectural boundary requires a wrapper.
* `CODE-PRIN-008` **Keep the normal path visible.** Prefer early validation and named intermediate results to
  deeply nested branches and dense expression chains. Name scientifically meaningful stages and keep units or
  representations visible (`raw_counts`, `log_expression`) when a value changes meaning.
  * *Why:* explicit stages let a reader inspect where a result changes. *Trade-off:* intermediates can allocate
    memory; use views or a documented fused operation when measurements justify it.

## 5. Changes to existing code

*Read when:* you modify existing code to fix a bug or add a feature, are tempted to refactor beyond the request, or
notice an unrelated bug while working.

* `CODE-CHG-001` **Preserve existing behaviour and interfaces unless the requested change requires otherwise.**
* `CODE-CHG-002` **Make the smallest coherent change that fully solves the requested problem.**
  * *Why:* small diffs can be reviewed; unrelated changes mixed into a fix hide regressions and make reverting one
    change impossible without reverting the other.
* `CODE-CHG-003` **MUST NOT refactor or rewrite unrelated code while implementing a feature or bug fix.**
* `CODE-CHG-004` **Reuse existing project utilities and conventions instead of creating parallel implementations.**
* `CODE-CHG-005` **If a broader refactor would materially improve the solution, propose it separately.**
* `CODE-CHG-006` **If you notice an unrelated bug, report it; do not fix it in the same change.**

## 6. Naming and controlled vocabulary

*Read when:* you name a constant, function, variable, column or loop variable, use an abbreviation or a short
mathematical name, or add or spell a categorical label, region name or classification value.

* `CODE-NAME-001` **`UPPER_SNAKE_CASE` for module-level and configuration constants; `lowercase_with_underscores`
  for functions, parameters, variables and other non-constant names.**
* `CODE-NAME-002` **Prefer descriptive, self-contained names over abbreviations, unless the abbreviation is
  standard in the domain (`tpm`, `fdr`, `cds`).**
* `CODE-NAME-003` **Loop and comprehension variables stay descriptive when their meaning is not obvious; avoid
  `x`, `a`, `tmp`.**
* `CODE-NAME-004` **Use short names only for standard notation, notation from a cited reference, or labels defined in
  `PROJECT_CONTEXT.md`.** Short names are allowed only for standard mathematical notation (`n`, `k`, `p`, `X`), for
  notation that follows a reference paper or algorithm (cite the source in the docstring), or for labels defined as such
  in `PROJECT_CONTEXT.md`. Public APIs keep descriptive names.
* `CODE-NAME-005` **For hierarchical information, order name components from broader to more specific
  (`gene_copy_count`, not `count_copy_gene`).**
* `CODE-NAME-006` **Controlled vocabulary has a single source of truth.** Categorical labels, region names,
  classification values and column names MUST be declared once (a `config.py` or `schema.py`
  module, as listed in `PROJECT_CONTEXT.md` §4, domain vocabulary) and imported everywhere
  else. MUST NOT invent synonyms, aliases or alternative spellings in modules or notebooks.
  * *Why:* two spellings of one label (`XAR` and `X_added`) silently split one group into two, and every downstream
    count is wrong without any error being raised.

## 7. Data, tables and schemas

*Read when:* you build, join, filter, aggregate or save tables; read raw inputs into tables; choose between polars and
pandas; define schemas, data dictionaries or entity keys; summarize counts; or choose the file format of intermediate
or output tables.

* `CODE-DATA-001` **polars is the default for every table.** pandas appears only at boundaries that require it
  (plotting libraries, `statsmodels`, third-party APIs): convert once, as late as possible, and
  never round-trip.
* `CODE-DATA-002` **MUST NOT migrate existing code between pandas and polars solely for stylistic reasons.**
* `CODE-DATA-003` **Schemas are part of the function contract: document required columns and important dtypes
  (see §9, documentation), and validate them at public entry points.**
* `CODE-DATA-004` **Preserve row order, schemas and dtypes unless the operation explicitly changes them.** In
  polars, `group_by` does not preserve group order; use `maintain_order=True` or sort explicitly
  when order matters downstream.
* `CODE-DATA-005` **Joins MUST state their expected cardinality (polars `validate="1:1"` / `"m:1"`) when a
  violation would silently duplicate or drop rows**, and SHOULD check row counts before and after.
  * *Why:* a many-to-many join on a key that was assumed unique duplicates rows without error, inflating every
    count computed afterwards.
* `CODE-DATA-006` **Prefer columnar or vectorized operations for bulk transformations; do not force
  vectorization when row-oriented logic is clearer or required by an external API.**
* `CODE-DATA-007` **Aggregates are derived, never accumulated.** Keep the most granular (atomic) table as the
  source of truth. Re-derive summaries from it after any filter. Combine previously aggregated rows only when the
  groups are disjoint and the statistic is decomposable (counts, sums; means only together with their
  denominators), and state the cardinality of each group.
  * *Why:* summing pre-aggregated rows double counts entities that appear in several groups and keeps results
    computed under old filters; re-deriving from the atomic table guarantees that every summary reflects the
    current filters.
* `CODE-DATA-008` **Entity keys are stable.** Each entity has a documented key (`PROJECT_CONTEXT.md` §5, data
  model) that is identical across modules. Any rule that merges or splits entities is a named
  constant and is applied in one place.
* `CODE-DATA-009` **Use Parquet for intermediate and output tables (it preserves dtypes).** Use TSV/CSV only for
  human-facing exports or tool interoperability.
  * *Why:* CSV loses dtypes: identifiers with leading zeros become numbers, nulls become empty strings, and
    categorical columns are re-parsed on every load.
* `CODE-DATA-010` **Keep non-destructive preparation apart from analytical filtering.** Raw inputs stay untouched
  (`CODE-PROV-001`); the code that reads them produces the data as they should have arrived. It converts closed or
  proprietary formats (`.xlsx`, `.sav`, instrument exports) to open ones (`CODE-DATA-009`), replaces sentinel codes
  for missing values (`-99`, `999`, `"."`, `"N/A"`) with null (`STAT-EXPL-002`), and recodes opaque codes (`1`/`2`)
  to the labels of the controlled vocabulary (`CODE-NAME-006`). Analytical decisions (thresholds, exclusions,
  model-dependent transformations) come after, as flags, masks or an exclusion table with the reason, and leave the
  prepared representation available.
  * A large object needs no second full copy: a boolean column, an `obs` mask or a layer keeps the state before the
    filter.
  * *Why:* a filter applied while cleaning cannot be undone or varied in a sensitivity analysis, and a sentinel left
    as a number enters every mean.
* `CODE-DATA-011` **A table that other code or other people reuse carries a dictionary of its variables, in
  `<table>_schema.yaml` next to it.** It states the observational unit and the key of the table and, for each column,
  its meaning, type, unit, allowed values or range, and how missing values are coded and what they mean (not
  measured, below detection, not applicable; `STAT-EXPL-002`). The file lives in the table's directory and shares
  its name (`samples.parquet`, `samples_schema.yaml`), so the two travel together.

  ```yaml
  table: samples
  unit: one row per biological sample
  key: [sample_id]
  columns:
    sample_id: {type: string, meaning: biological sample identifier, missing: forbidden}
    age: {type: float, unit: years, range: [0, 120], meaning: age at collection, missing: "null = not recorded"}
    condition: {type: category, values: [WT, mutant], missing: forbidden}
  ```

  * Schema validation (`CODE-DATA-003`) reads the same file; a script that generates a reusable table writes its
    dictionary with it; deposits include it (`CODE-DEPO-004`).
  * *Why:* columns and dtypes say how to load a table, not what a value means; the difference between a zero, a
    value below detection and a value never measured is lost without it.
  * *Deviate when:* a scratch table read only by the script that wrote it.
* `CODE-DATA-012` **Prefer tidy tables: one variable per column, one observation per row, units outside the
  values.** Do not pack two variables into one column (`WT_Male_D7` becomes `genotype`, `sex` and `day`); keep `3.4`
  with the unit in the column name or the dictionary, not `"3.4kg"`. A derived grouping column may sit next to its
  components.
  * *Why:* a packed column has to be parsed again by every reader, and a value with its unit is text, not a number.
  * *Deviate when:* matrices (genes × samples, cells × genes, AnnData, distances, sparse) keep their shape, and a
    table with many independent variables, such as a wide metadata table, keeps one column per variable instead of
    being gathered into a long format.

## 8. Type hints

*Read when:* you add, change or review type annotations on Python functions.

* `CODE-TYPE-001` **Add type hints to public functions and non-trivial internal functions.**
* `CODE-TYPE-002` **Use built-in generics (`list[str]`, `dict[str, int]`) and `X | None`, not `typing.List` or
  `Optional[X]`.**
* `CODE-TYPE-003` **Do not add annotations that reduce readability or that cannot express the type meaningfully.**

## 9. Documentation

*Read when:* you write docstrings, code comments, `TODO`s, module introductions, Markdown documents, equations or
cross-references; write rules with their rationale; or change code that existing documentation describes.

### Language and docstrings

* `CODE-DOC-001` **Write repository documentation, notebook prose, code comments, docstrings, log and error
  messages, and figure/table labels in *English*, regardless of the conversation language.**
* `CODE-DOC-002` **Write NumPy-style docstrings for public functions and non-trivial internal functions**:

  ```text
  Parameters
  ----------
  counts : pl.DataFrame
      One row per gene and sample. Required columns: ``gene_id`` (Utf8),
      ``sample_id`` (Utf8), ``count`` (UInt32).

  Returns
  -------
  pl.DataFrame
      Description, including columns added or removed.

  Raises
  ------
  ValueError
      If a required column is missing.
  ```

* `CODE-DOC-003` **For functions that take or return tables, the docstring MUST list the required columns and
  their dtypes, and state any ordering or uniqueness assumptions.**
* `CODE-DOC-004` **Document assumptions, invariants, edge cases and non-obvious behaviour.**

### Self-contained comments and documents

* `CODE-DOC-005` **Every comment and document MUST be understandable by a reader who knows the project scope but
  has no knowledge of how the code was developed.** Labels coined during development (`the v2 filter`, `case B`)
  are replaced by what they name or by the term defined in `PROJECT_CONTEXT.md` §4 (domain vocabulary).
* `CODE-DOC-006` **Comments explain *why*, not *what*.** Use them for non-obvious decisions, assumptions,
  performance considerations and tricky logic; do not comment self-explanatory code.
* `CODE-DOC-007` **State the *reason*, not the *history*.** MUST NOT refer to the conversation, request,
  meeting, previous version or decision that led to the code (`as discussed`, `per user
  request`, `changed after review`, `previously we used X`). Write the reason itself
  (`# Merge hits closer than MERGE_HITS_BP: aligners split one copy at short indels`).
  Decision history belongs only in the decisions log.
* `CODE-DOC-008` **MUST NOT leave commented-out code; version control keeps old code.** To switch behaviour, use a
  parameter or a branch, never lines commented in and out.
* `CODE-DOC-009` **`TODO` comments use the format `# TODO: <issue or link> - <description>` and are reported to
  the user when created.**
* `CODE-DOC-010` **Documents that define rules (guidelines, `PROJECT_CONTEXT.md`) give each non-obvious rule its
  rationale**: the mechanism (*Why*), its cost (*Trade-off*) and the situations it does not cover (*Deviate when*).
  * *Why:* a rule whose reason is visible can be checked and applied to cases it does not mention; a bare rule
    can only be obeyed or broken.
* `CODE-DOC-011` **Keep documentation minimal and current: delete or update documents that no longer describe
  the code.** Outdated documentation is worse than missing documentation.
* `CODE-DOC-012` **Keep documentation synchronized with the implementation, including `README.md` and
  `PROJECT_CONTEXT.md` when an interface or design decision changes.**

* `CODE-DOC-017` **Introduce non-trivial modules.** A module docstring SHOULD state its purpose, main public
  entry points and important side effects or boundaries. Public scientific functions SHOULD include a small
  input/output example when their shape, units or interpretation are not obvious from the contract.
  * Explain domain assumptions; do not narrate Python syntax or duplicate the code map in every file.
  * *Why:* a reader opening a `.py` file directly needs to know its role and how to use it.
    *Trade-off:* examples need maintenance; use tiny deterministic inputs and reuse a tested example when possible.
    *Deviate when:* a trivial module or self-explanatory function needs only a short description.

### Markdown

* `CODE-DOC-013` **One H1 per file; ATX headings (`#`), each heading unique within the file.**
* `CODE-DOC-014` **Fenced code blocks always declare their language (`python`, `bash`, `text`).**
* `CODE-DOC-015` **Inline equations use `$...$`; display equations use `$$...$$` on their own lines.**
  MUST NOT use `\(...\)` or `\[...\]`. This also applies to notebook Markdown cells.
* `CODE-DOC-016` **Cross-references state what they point to.** A reference to a section, figure, table or numbered
  item MUST be followed by a short description, e.g. `§13 (data provenance)`, `Fig. 2 (copy-age distribution)`,
  `step 4 (normalization)`. A rule identifier needs one only when the sentence around it does not already say what
  the rule is about. The description need not be the exact title, only enough to identify the target without
  opening it.

## 10. Robustness

*Read when:* you validate inputs, raise or catch exceptions, use `assert`, handle edge cases such as empty inputs, set
default arguments, modify arguments, open files, or consider metaclasses, monkeypatching or dynamic attributes.

* `CODE-ROB-001` **Validate important inputs and fail early with error messages that precisely match the failing
  condition**, show interpolated values unambiguously (`f"Not a probability: {p=}"`) and are easy
  to grep.
* `CODE-ROB-002` **MUST NOT use `assert` to validate inputs or enforce program logic**: assertions are removed
  under `python -O`. Use `assert` only in tests and for internal invariants whose removal would
  not change behaviour.
* `CODE-ROB-003` **Handle expected edge cases explicitly (empty inputs, missing groups, single-sample designs).**
* `CODE-ROB-004` **MUST NOT silently swallow errors.** Avoid broad `except Exception` unless there is a specific,
  documented reason, and re-raise or log with context.
* `CODE-ROB-005` **MUST NOT use mutable objects (`[]`, `{}`, a DataFrame) as default argument values; use `None`
  and create the object inside the function.**
  * *Why:* Python evaluates default values once, at function definition, so a mutable default is shared by all
    calls and accumulates state between them.
* `CODE-ROB-006` **MUST NOT mutate input arguments (DataFrames, arrays, lists, dicts) in place unless this is
  intentional and documented.**
* `CODE-ROB-007` **Open files and other resources with `with` statements.**
* `CODE-ROB-008` **Avoid "power features" (metaclasses, monkeypatching, dynamic attribute access via
  `getattr`/`setattr` on computed names, import-time side effects) unless there is no simpler
  alternative**; document why when used.

## 11. Numerical and scientific code

*Read when:* you write code with units, coordinates, genome builds, floats, NaN or null values, thresholds or analysis
parameters; compare or round numbers; report a count; or produce a classification column.

* `CODE-NUM-001` **Make units, coordinate systems, normalization conventions and statistical assumptions explicit
  when they are not obvious.**
* `CODE-NUM-002` **Avoid exact floating-point equality unless mathematically guaranteed; use tolerances.**
* `CODE-NUM-003` **Handle NaN, null, infinity and empty inputs deliberately.** In polars, `null` and `NaN` are
  distinct; decide which one each column uses.
* `CODE-NUM-004` **Check for `None` with `is None` / `is not None`, never by truthiness**: `0`, `0.0` and empty
  containers are falsy, and the truth value of an array or DataFrame is ambiguous or raises.
* `CODE-NUM-005` **MUST NOT silently change numerical precision or relevant dtypes.**
* `CODE-NUM-006` **Prefer established numerical, statistical and domain implementations over custom ones.**
* `CODE-NUM-007` **One internal coordinate convention.** Use a single internal convention (default: 0-based,
  half-open). Convert every external format at the parser, at load time, never later. Record the
  convention of each input format in `PROJECT_CONTEXT.md` §6 (conventions).
  * *Why:* off-by-one errors arise at every conversion between 0- and 1-based systems; converting once, at the
    parser, confines the risk to one tested function.
* `CODE-NUM-008` **Genome build and annotation release are part of every coordinate-bearing table and are
  checked when tables are combined.**
* `CODE-NUM-009` **Every reported number states its universe**: which input set, which method or branch, and
  which filters it was computed on. A count without its universe is not a result.
* `CODE-NUM-010` **Classifications carry their rule.** A column produced by a documented classification rule
  (as opposed to a direct observation) MUST be reported together with the identifier or version
  of the rule that produced it.
  * *Why:* the same column name produced by two versions of a rule looks comparable but is not; without the rule
    version, results from different runs cannot be reconciled.
* `CODE-NUM-011` **Thresholds and analysis parameters are named constants in one configuration module, each with
  a short comment giving its rationale or source.** MUST NOT hard-code them inline.
  * *Why:* inline values get copied and then diverge between modules; a named constant with its rationale is
    changed in one place and is visible in review.
* `CODE-NUM-012` **Statistical practice (test choice, multiple testing, effect sizes, reporting) follows
  `STATISTICS_GUIDELINES.md` when present.**
* `CODE-NUM-013` **Round only when presenting.** Computations, comparisons, bounds and stored tables use values at
  full precision; rounding happens once, when a value is formatted for a report, table or label, and a rounded
  value is never read back as an input.
  * *Why:* a bound or an agreement computed from rounded output can be wrong by the rounding step, and a value
    rounded twice (stored rounded, rounded again for display) can differ from the value rounded once.
  * *Deviate when:* (a) inputs are rounded to a stated precision before comparisons or ranking to guarantee
    reproducibility across thread counts (`CODE-REPRO-005`, `SC-CLUST-004`), or (b) full-precision storage
    would cause an excessive disk-space increase (e.g. storing large matrices in float32 or quantized precision),
    provided the precision loss is recorded and checked not to alter downstream decisions.

## 12. External tools and subprocesses

*Read when:* you call an external tool from Python, check for or log an executable, parse a tool's output, or run,
configure, patch or replace a step of an established pipeline (nf-core, panpipes) or a recipe, or change its pinned
release.

* `CODE-EXT-001` **Call external tools with `subprocess.run([...], check=True)` using an argument list.
  MUST NOT use `shell=True` with interpolated values.**
  * *Why:* with `shell=True`, file names with spaces or special characters are split or interpreted by the shell,
    and interpolated values can execute arbitrary commands.
* `CODE-EXT-002` **Check that required executables exist (`shutil.which`) before starting long work, and fail
  with a message naming the missing tool.**
* `CODE-EXT-003` **Log the exact command line and the tool version for every external call that produces a
  result**; store the version with the outputs (see §13, provenance).
  * Inside an analysis run, `run.call([...])` of `recipes/common/workspace/` applies `CODE-EXT-001` to
    `CODE-EXT-004` and records each call, with the tool's version, in the run's provenance file.
* `CODE-EXT-004` **Capture stderr and include its tail in the error message when a tool fails.**
* `CODE-EXT-005` **Parse tool outputs in dedicated parser functions that convert to internal conventions (see
  §11, coordinate convention) and return typed tables.**

### Established pipelines

* `CODE-PIPE-001` **Run a processing stage with an established pipeline when the domain guide names one for it.**
  Processing stages are reads to matrix, matrix to a filtered and integrated object, segmentation and demultiplexing;
  exploratory analysis, statistics and figures are not. Established means a tagged release (not `dev`), a release or
  commit in the last 12 months, tests and containers; the domain guides list the pipelines in their *Implementation*
  tables. Pin the release (`HPC-WF-003`) and keep its parameters in a tracked file (`HPC-WF-005`). A domain guide MAY
  name a pipeline without a release; pin it to a commit whose tests pass, with "first release" as its return condition
  (`CODE-PIPE-004`). Running a pipeline and writing its configuration is not code in another language
  (`CODE-LANG-003`).
  * *Why:* a community pipeline has been run on many datasets and its failure modes are fixed upstream; a hand-built
    equivalent repeats them and is tested only on the project's data [Ewels 2020]. Its outputs match those of
    studies that used the pipeline only if every tool, version, parameter and reference matches, which the project
    would then have to show; a pinned release with its tracked parameters fixes all of them.
  * *Trade-off:* pipeline defaults may differ from the domain guides (`CODE-PIPE-002`); engine and container setup
    cost time (`hpc_sites/`).
* `CODE-PIPE-002` **Domain rules fix what is computed; implement each at the lowest level that can express it.** The
  levels apply to the pipelines of `CODE-PIPE-001` and to the recipes of this repository (§26):
  1. parameters and profiles; for a recipe, its parameters and named constants;
  2. configuration without changing code: `ext.args`, `withName` selectors and container pins in a tracked `-c` file
     (Nextflow), `pipeline.yml` (panpipes);
  3. split run: the pipeline up to the step before, the external step, and the pipeline again from the next step that
     accepts its output;
  4. patch: a fork of the pipeline at a pinned commit with the smallest diff, proposed upstream; for a recipe, a change
     to its logic, with its tests kept passing or replaced by tests of the new behaviour;
  5. external implementation of the step, in this order: the reference implementation or container of the method's
     authors, a recipe of this repository, own code.

  Move to the next level only when the current one cannot express the rule, and record the fact that shows it (the
  value is absent from the pipeline schema; the module writes the argument itself). Disabling the pipeline's parameter
  validation is not level 1. Levels 4 and 5 need the user's confirmation (`CODE-AGENT-001`) unless *Overrides* already
  decide them.
  * *Why:* each level leaves more of the run outside the tests of the pipeline or recipe and adds a step to re-check
    at every update; leaving late and re-entering early keeps the untested part to the step that needed the change.
    Rebuilding a whole stage because one option is missing turns one deviation into many.
* `CODE-PIPE-003` **A modified or replaced step mirrors the original step**: same tool version and container, same
  arguments except the deviation, same output names and layout, so that the next step and the project's parsers
  (`CODE-EXT-005`) read it unchanged. At level 2, start from the pipeline's own value: a `withName` block that sets
  `ext.args` replaces the pipeline's string, it does not extend it. Test on a small fixture against the unmodified
  pipeline or recipe (`CODE-TEST-008`): the outputs differ by the deviation and nothing else.
  * *Why:* an aligned step can be dropped when the pipeline gains the feature; a rewritten one cannot.
* `CODE-PIPE-004` **Record every deviation in the `pipeline_deviations` YAML block of *Overrides***: pipeline or recipe
  and its release or commit; step; level (`CODE-PIPE-002`); the fact that forced it; re-entry point; equivalence test
  (`CODE-PIPE-003`); for levels 4 and 5, who confirmed it and when; upstream issue or pull request; return condition,
  typed when it can be checked (`schema_accepts`, `first_release`, `pipeline_includes`, `issue_closed`) and `manual`
  otherwise. One entry, for example:

  ```yaml
  pipeline_deviations:
    - id: DEV-001
      rule: SC-QUANT-001
      pipeline: nf-core/scrnaseq
      pinned: 4.2.0
      step: STAR_ALIGN
      level: 4
      fact: "nextflow_schema.json: star_feature does not accept GeneFull_Ex50pAS"
      reentry: "Solo.out unchanged; the pipeline's h5ad conversion reads it"
      equivalence_test: tests/test_starsolo_fork.py
      fork: https://github.com/<org>/scrnaseq/tree/<commit>
      confirmed: {by: user, on: 2026-11-03}
      upstream: https://github.com/nf-core/scrnaseq/pull/<n>
      return_condition:
        schema_accepts: {param: star_feature, value: "GeneFull_Ex50pAS Velocyto"}
  ```

  * *Why:* a typed return condition can be checked by a script at each release; a deviation recorded in prose is
    found again only when someone rereads it.
* `CODE-PIPE-005` **When the release or pinned commit changes, check every recorded deviation against its return
  condition** and return to the pipeline where it is met. The change makes previous outputs stale (`CODE-IFACE-003`).
  * `workspace project check --online` evaluates the typed conditions against the latest release on GitHub and
    lists the `manual` ones for review; without `--online` it only validates the block.

## 13. Data management and provenance

*Read when:* you adopt exploratory work, version data with DVC, handle raw inputs, decide what goes into git or what
needs a backup, name, write, seal, re-run or supersede run outputs, write provenance files, record a manual step,
download files from public archives (ENA, SRA, Synapse, EGA, GEO), or deposit data, code or containers in an
archive.

### Exploratory work and DVC

* `CODE-EXP-001` **The maintained analysis MUST run from documented inputs to declared outputs with every exploratory root absent.**
  * *Read when:* always.
  * Exploratory roots are `_research/`, `_sandbox/` and their `WORK` links (`HPC-EXP-001`); ignore them in Git and in
    automatic discovery. Exploration may read maintained artefacts. Block reverse dependencies through imports, globs,
    shared state, symlinks, environment variables, caches, trial environments and manual steps.
  * CI runs `workspace research check` (`recipes/common/workspace/`) for references from maintained code, links
    into exploratory roots and missing `.gitignore` entries; the clean-checkout run of `CODE-EXP-002` remains the
    real test.
* `CODE-EXP-002` **Adopt the steps needed to reproduce a result.**
  Ask first (`AGT-INTENT-009`). Integrate the required transformations, configuration and validation into the
  package, notebooks or scripts to their full standards; never move a draft as it is, and never import it from
  `_research/`. Regenerate derived files into a new run. Record irreducible human decisions as documented inputs
  with rationale and provenance. Test from a clean checkout with declared inputs only and without the exploratory
  roots. Compare outputs with expectations. State the scope of any small test or incomplete run.
  * Close the adoption in the same change: update `README.md`, `PROJECT_CONTEXT.md` and `CODE_MAP.md`, mark the
    draft `promoted to <path>` in its `notes.md`, and remove the draft only after the user confirms.
  * A tool tried in `_sandbox/` is adopted by moving its specification into the maintained environment, with pinned
    versions and a lockfile, and rebuilding that environment; the pipeline never points at the trial environment.
  * Worked example of a hidden dependency (an exclusion table built in a draft): `recipes/README.md`.
* `CODE-EXP-003` **Use DVC selectively where versioned inputs or checkpoints justify the storage cost.**
  By default a project does not use DVC; adopt it per project when a persistent remote authorized for the data
  exists. Keep code, parameters, `.dvc` pointers, `dvc.yaml` and `dvc.lock` in Git as applicable, and the data in
  approved storage. Configure site paths and credentials locally (`CODE-CONF-007`). Push data before publishing the
  Git commit. Verify recovery from another checkout. For reproduction, fetch inputs only and rebuild without a
  populated cache.
  * A project that versions results with DVC uses stable output paths that `dvc repro` overwrites, instead of the
    dated run directories of `CODE-PROV-007`; do not mix both in one project. A project whose DVC versions only
    inputs keeps the dated runs.
  * There the run rules map as follows. A result is identified by the commit and `dvc.lock`, not by a run ID
    (`CODE-PROV-003`). Each stage that runs a notebook also writes its executed copy and HTML to a stable path as
    declared outputs (`CODE-NB-014`); figures go to stable paths under `results/` (`CODE-NB-003`). Git history
    replaces superseded runs, and a Git tag whose data are pushed to the remote replaces a key run (`CODE-PROV-006`,
    `CODE-PROV-007`). Manuscript scripts cite that tag (`MS-TRACE-001`, `MS-TRACE-004`).
  * A large file that changes frequently can consume substantial storage: each version is stored whole. Prefer
    existing workflow managers for the stages they already own. The standalone example in
    `recipes/notebook_project/` uses synthetic data.

### Raw inputs and files in Git

* `CODE-PROV-001` **Raw inputs of record are read-only.** The copy of record of each raw input (`data/raw/` or
  equivalent; `ARCHIVE/data/raw` on clusters, `HPC-FLOW-001`) MUST NOT be modified, overwritten or deleted. A
  replica of it (a copy staged on `WORK` or `NODE`, a cache) MAY be deleted once the copy of record has been
  verified to exist and to match its recorded checksum (`HPC_GUIDELINES.md` §2, data flow, staging and backups).
  * *Why:* only the copy of record cannot be regenerated; a replica can be copied again from it while that copy
    exists and is intact, which is what is checked before the replica is deleted.
  * `workspace data verify` (`recipes/common/workspace/`) checks the copy of record against a tracked
    `sha256sum` manifest (`config/raw_data.sha256`, or `Raw data manifest:` in `PROJECT_CONTEXT.md`) and that its
    files are read-only; `--write` records new files and never replaces a recorded checksum. On a cluster site,
    run it with `--dir archive/data/raw` before deleting a replica.
* `CODE-PROV-002` **MUST NOT commit data, results or large binaries to git.** Record how to obtain each input
  (URL, accession, release, checksum) in `README.md` or a download script.
  * *Deviate when:* small derived tables (about 5 MB per file or less) needed to reproduce key results without
    re-running expensive upstream steps (validated run tables, sample manifests, per-sample calls, batch definitions)
    MAY be tracked. Each is listed in `PROJECT_CONTEXT.md` with the script that regenerates it, and is regenerated,
    never edited by hand, when its inputs change. Never for raw data, controlled-access data or personal data.

### Run outputs, sealing, replacement and recovery

* `CODE-PROV-003` **Each analysis run writes to its own directory (e.g. `results/<run>/`) containing, besides the
  outputs, a provenance file** with: parameters, git commit (and whether the tree was dirty),
  package and external tool versions, input checksums or identifiers, and timestamp.
  * Name runs `YYYYMMDD_<descriptor>`, adding `_2`, `_3` for more runs of one name on the same day
    (`results/20261224_qc-min100/`), and their files `<analysis-id>_<content>.<ext>`
    (`filter_retained-samples.parquet`). Commit, parameters and environment go to the provenance file, not into
    names. Notebooks and scripts write through `open_run` of `recipes/common/workspace/`, which creates the
    directory and its provenance and refuses writes to a sealed run; `workspace runs new` does the same from the shell.
  * `open_run` and `workspace runs execute` record per writer the installed package versions, the checksums of
    the declared inputs and the parameters, including the defaults of the `parameters` cell. Inputs larger than
    `Input checksum limit:` in `PROJECT_CONTEXT.md` (5 GB by default) are identified by size and date.
* `CODE-PROV-004` **Write outputs atomically (write to a temporary file in the same directory, then rename) so a
  failed run never leaves a valid-looking partial file.**
* `CODE-PROV-005` **Scripts MUST NOT overwrite existing outputs unless an explicit `--overwrite` flag is given.**
  Re-running a script with the same inputs and parameters SHOULD give the same outputs.
  * *Why:* re-running a script by mistake should never destroy hours of results; an explicit flag makes overwriting
    a deliberate act.
  * An open run (`CODE-PROV-007`) may be overwritten with `--overwrite` (`open_run(..., overwrite=True)`); a sealed
    run is never modified. The `dev` run is scratch space for interactive work: it is always overwritten, is not
    in `RUNS.tsv` and is never sealed or cited; a result that will be shown is regenerated in a named run.
* `CODE-PROV-006` **Results that must no longer be used are marked and refused.** A run found to be broken or
  superseded is moved to `results/_superseded/<run>/` with a `DO_NOT_USE.md` stating why and which active run
  replaces it, or that none does, and the decision is recorded in the decisions log (`CODE-IFACE-003`, stale
  outputs). Functions that load results MUST raise when given a run under `_superseded/`, containing
  `DO_NOT_USE.md` or marked `superseded` in `RUNS.tsv`; a copy in `ARCHIVE`, which is not moved, is refused
  through the registry.
  * *Why:* a superseded run left readable is eventually loaded by a script whose path was not updated, and its
    numbers are indistinguishable from current ones; an error at load time is a signal that cannot be missed.
  * *Deviate when:* a superseded run is read on purpose (to compare old and new results): through an explicit
    argument (e.g. `allow_superseded=True`) whose use is logged.
  * `workspace runs supersede` moves the run and writes `DO_NOT_USE.md`; it refuses a replacement that is itself
    superseded or that would close a cycle, and takes `--no-replacement` for a run withdrawn without a successor.
    `read_run` refuses superseded runs.
* `CODE-PROV-007` **Seal a run as soon as it is used, and keep the status of every run in `RUNS.tsv`.**
  A run is `open` while it is iterated and nobody uses it. It becomes `sealed` once it supports a decision, a
  figure, a promotion or anything shown to someone, and is not modified again: `workspace runs seal` checks it
  (`CODE-NB-014`), makes its files read-only and records the reason and a link. `key` marks a milestone that the
  user chooses, when sealing or later (`workspace runs key <run>` changes the status of a sealed run and never its
  files): it is never deleted, it is copied to `ARCHIVE` on a cluster (`HPC-FLOW-002`), and when final it is the
  candidate for a public deposit. Superseded runs follow `CODE-PROV-006`. A substantive change of code or
  parameters opens a new run.
  * `RUNS.tsv` sits at the repository root and is tracked in Git, with columns `run_id`, `status`, `tags`, `date`,
    `reason` and `link`; inside `results/` it would sit behind the cluster link to `WORK`, outside Git. Tags come from
    a closed list declared as `Run tags:` in `PROJECT_CONTEXT.md`. Run folders are never renamed to tag them.
  * Code reads an explicit run ID from its configuration or parameters, never "the latest" (`MS-TRACE-001`).
  * The agent seals the runs it uses and says so; marking a run `key` is the user's decision or the agent's
    proposal. At the end of a work session the agent runs `workspace runs status` and reports the open runs. Open
    runs that nobody used may be deleted under the retention policy; sealed runs only with the user's confirmation.
  * A project that versions its results with DVC uses stable paths instead (`CODE-EXP-003`).
* `CODE-PROV-008` **A run records a version of the code that wrote it that can be recovered.** Each writer records
  the commit at the time it writes and whether the tree had uncommitted changes. With changes, the run also keeps a
  patch of the changed source and configuration against that commit, tracked or untracked, without data, results
  or secrets, so that the commit plus the patch restores the code. The agent never commits on the user's behalf to
  obtain a clean tree (`CODE-VCS-004`).
  * `open_run` and `workspace runs execute` write `results/<run>/source/<writer>.patch`. Tracked and untracked
    files get the same exclusions: files under `data/` or `results/`, files that look like secrets and files above
    1 MB are listed under `uncaptured`, not copied. `workspace runs seal` checks that the patch applies to the
    commit in a clean copy and says that the code can be restored only when nothing was left uncaptured; otherwise
    it names the missing files, and `runs status` keeps that warning for sealed runs. `runs bundle` leaves the
    patches out of a deposit unless `--with-source` is given.
  * *Why:* a commit and a "dirty" flag do not identify the code: the uncommitted changes that produced a kept result
    are often edited or discarded afterwards.

### Backups and manual decisions

* `CODE-PROV-009` **Work written by people that lives outside Git has a copy off the working machine.** Notes,
  exploratory code and notebooks in `_research/` and `_sandbox/`, environment specifications and irreplaceable raw
  data are copied to storage that survives the loss of the machine (institutional backup, a synchronized folder, an
  archive). Record the mechanism as `Backup:` in `PROJECT_CONTEXT.md`. The agent says so when relevant work exists
  only on one machine; it never copies data on its own initiative, and outputs that can be regenerated need no copy.
  * `workspace session` prints the declared backup, or warns that none is declared. On a cluster, `HPC-FLOW-003`
    applies as well.
  * *Why:* Git protects only what is committed and pushed; exploratory roots are ignored by design, and weeks of
    notes and drafts can live only on one disk.
* `CODE-PROV-010` **An unavoidable manual step leaves a machine-readable record.** A region of interest drawn by hand,
  a manual curation or an exclusion decided by eye is saved as a file (coordinates, a mask, a table of decisions)
  that the analysis reads as a documented input, with who made it, when, why and on which source.
  * *Why:* the action cannot be scripted, but its result can be kept, and only then can the analysis be run again.

### Downloads from public archives

* `CODE-DL-001` **Every downloaded file MUST be verified against the checksum published by the archive** (e.g. ENA
  `fastq_md5` or `submitted_md5`, Synapse `contentMd5`, the `.md5` files of EGA) before it is used. This holds for
  every code path that yields a file: first download, resumed partial file, retry, parallel or multi-connection
  transfer, and a file found already present from an earlier run. A successful exit code, an HTTP 200, the expected
  size or a check performed internally by the client MUST NOT be taken as evidence of a correct file: the pipeline
  compares the checksums itself and records, per file, the observed and expected values and the verification method
  in the provenance file (`CODE-PROV-003`, run provenance).
  * If the archive publishes no checksum for a file, the download MUST fail, unless (a) the archive provides an
    integrity check for its container format, which is run and recorded instead (SRA: `prefetch --verify yes`
    followed by `vdb-validate`), or (b) the decision to accept the file without a checksum is recorded, with its
    reason, next to the source of the file (`CODE-PROV-002`, how to obtain inputs). Files derived after verification
    (e.g. `fasterq-dump` output, recompressed) record the checksum of the produced file.
  * Tables of URLs and checksums MUST be matched one to one (e.g. `zip(..., strict=True)` in Python); a list of
    checksums shorter or longer than the list of files is an error.
  * *Why:* a multi-connection client can write a file with exactly the published size and a wrong MD5; a `zip` over
    URL and checksum lists of different length drops files silently; client-side checks are skipped in some code
    paths (resume, reuse of an existing file).
* `CODE-DL-002` **Retries restart the whole unit.** MUST NOT combine a client-side retry that restarts the transfer (e.g.
  `curl --retry`) with output to a pipe (`curl … | gzip -dc | head`). Retry the whole unit (e.g. both mates of a pair)
  from the start, and validate each attempt.
  * *Why:* after a dropped connection the client sends the file again after the bytes already passed downstream; the
    consumer receives a truncated record followed by the start of the file, and a line count can still look right.
* `CODE-DL-003` **Validate streamed reads record by record**: every FASTQ record has its `@` and `+` lines and a sequence as long
  as its quality string, the expected number of records arrived, and paired streams have matching read IDs in every
  record, not only the first and the last.
  * A streamed head is a partial extract: the archive's checksum covers the whole file and cannot verify it. It is
    validated by these checks and recorded in the provenance file as a partial extract (source, number of records,
    checks passed); it is never recorded as a checksum-verified file (`CODE-DL-001`).
  * *Note:* the first $N$ reads of a file are not a random sample of the library (they follow lane and tile order);
    state it wherever a streamed head is used as a subsample.
* `CODE-DL-004` **Treat unexpected responses as failed attempts.** Direct file URLs of archives that serve files without
  redirection (e.g. ENA over HTTPS) are fetched without following redirects (`curl` without `-L`,
  `wget --max-redirect=0`); where redirects are part of the service (e.g. signed cloud-storage URLs), check the
  content (gzip header, then checksum) before using the file.
  * *Why:* an archive backend can intermittently answer with a redirect to an HTML listing for a file that exists;
    following it stores HTML or feeds it to a decompressor.
* `CODE-DL-005` **Back off over minutes, not seconds**: several attempts per file with increasing waits (e.g. 8 attempts, waiting
  $\min(60a, 600)$ s before attempt $a$; about half an hour in total) before a batch fails.
  * *Why:* archive-side incidents can last tens of minutes, much longer than a network interruption.
* `CODE-DL-006` **Limit concurrent connections per archive and count all of them** (files in parallel times
  connections per file) against one budget per archive and source address: 3–4 by default, up to about 8 when the
  measured throughput per connection is low and the archive's terms allow it; record the budget and the measurement.
  Retry refused connections (`wget --retry-connrefused`; wget does not retry them by default).
  * *Why:* archives limit or refuse connections per source address, not per file; a multi-connection client
    multiplies the number of connections a budget counted in files suggests.
* `CODE-DL-007` **Fetch and validate the run table once** (URLs, checksums, read counts per run), track it (`CODE-PROV-002`,
  *Deviate when*), and have jobs read it instead of querying the archive API at run time.
  * *Why:* archive APIs can return empty or error responses for a fraction of accessions at any time, and
    downstream tools do not always detect them.
* `CODE-DL-008` **Test downloads from the machines that will run them.** On clusters, compute nodes can reach the internet
  through a different address than login nodes, and external services can answer differently by source.
* `CODE-DL-009` **Bound waits inside download jobs and size their time limit from measured throughput.** A job that
  waits (for a download slot, disk space or a download-ahead limit) spends its time limit while waiting: bound the
  wait, then start or fail explicitly, and add the bound to the time request. Size the transfer part from throughput
  measured on the machines that run the jobs (`CODE-DL-008`, testing from those machines;
  `HPC-JOB-002` in `HPC_GUIDELINES.md` §4, resources from measurements), add the back-off of `CODE-DL-005` (retry waits), and increase
  the time limit with the attempt number when a timed-out job is resubmitted.
  * *Why:* jobs that wait inside their allocation time out without an error of their own, some before transferring a
    byte, and the timeout looks like a slow transfer.
* `CODE-DL-010` **Choose the transfer method per repository in this order**, falling back to the next one when the
  previous is unavailable or fails repeatedly. Every method is subject to the other rules of this subsection.

  | Repository / case | Order of preference | Verification |
  |---|---|---|
  | ENA, run with FASTQ (or submitted FASTQ) and MD5 | 1. HTTPS with a multi-connection client (e.g. `aria2c -x 4 -s 4`), files of a unit in parallel within the budget of `CODE-DL-006`, whole-file retry on MD5 mismatch. 2. HTTPS with `wget` or `curl` and resume (`-c`), files in parallel. 3. FTP, as in 2 (only if HTTPS is blocked). | MD5 from the tracked run table (`CODE-DL-007`), per file |
  | SRA-only run (no FASTQ in ENA) | 1. `prefetch --verify yes` and `vdb-validate`, then `fasterq-dump --split-files --include-technical` and parallel compression. 2. The same from the cloud mirror of SRA, if reachable (test it first, `CODE-DL-008`). | `vdb-validate` on the container; checksum of the produced FASTQ recorded |
  | Synapse | 1. `synapseclient`, one client and one staging directory per file, files in parallel within the budget of `CODE-DL-006` (e.g. 3). | `contentMd5` from the tracked file table, compared by the pipeline |
  | EGA | 1. `pyega3` (or the EGA client in use), resumable. | MD5 published by EGA, from a tracked table |
  | Other HTTPS sources (GEO supplementary files, institutional servers) | 1. `wget` or `curl` with resume; a multi-connection client only if the server supports range requests. | Published checksum; if none is published, `CODE-DL-001` (a) or (b) |

  * *Why:* for large FASTQ files from ENA, multi-connection HTTPS was about 2–5 times faster than single-connection
    `wget` in a pilot (about 20–30 min versus 65–100 min per 19 GB library), and SRA adds conversion and
    recompression to the transfer. Site profiles record such measurements (e.g. `hpc_sites/DIPC_HYPERION.md`, §8).
  * *Deviate when:* the archive's terms limit connections (use the single-connection method), or measurements from
    the machines that run the jobs (`CODE-DL-008`) show another order to be faster or more reliable.


### Deposits to public archives

* `CODE-DEPO-001` **Each artefact goes to the archive that is its archive of record.** Raw reads to ENA/SRA;
  processed matrices and derived tables to BioStudies/ArrayExpress, or to a general-purpose archive (Zenodo) when no
  domain archive fits; browsable single-cell objects to CELLxGENE Discover; code and notebooks to the repository plus
  a snapshot with a DOI at submission; the container images that produced the results, to the same record as the code.
  * *Why:* each archive indexes, validates and preserves one kind of object, and readers look for each where they
    expect it. A deposit in the wrong archive is invisible to the people who would reuse it.
  * *Trade-off:* several deposits instead of one, each with its own metadata. *Deviate when:* the domain archive does
    not accept the organism or the modality; record the reason.

* `CODE-DEPO-002` **MUST NOT deposit a derived file as raw data.** A BAM or CRAM aligned by the project, trimmed or
  deduplicated reads are analysis outputs: what is deposited as reads is what the sequencer produced.
  * *Why:* a read submission declares to the archive that the object is the primary observation. An aligned BAM fixes
    a reference and a parameter set, so the archive preserves an analytical decision as if it were data.
  * *Deviate when:* the platform's raw format is an unaligned BAM (some PacBio and 10x producers). If the derived
    files must be public, deposit them as analysis objects linked to the study, not as reads.

* `CODE-DEPO-003` **A derived deposit cites every source accession it was computed from**, in the deposit metadata and
  in the bundle README, with the exact subset used (which samples, which runs).
  * *Why:* a reprocessed matrix is a derived work of someone else's data. Without the accession the reader can neither
    verify the provenance nor give the credit.

* `CODE-DEPO-004` **Every bundle carries a manifest** with relative path, size, checksum and the script or notebook
  that produced each file (`CODE-PROV-003`, run provenance). The manifest is tracked in git even though the files are
  not (`CODE-PROV-002`, data out of git).
  * *Why:* it is what lets a reader check that a download matches what was published, and what connects a commit to
    the artefacts it generated.
  * For a sealed run, `workspace runs bundle <run>` writes `deposits/<run>/MANIFEST.tsv`; the producer of each file
    comes from the run's provenance, where `open_run` records every path it hands out.
  * A data deposit also carries a README about the dataset as a whole (title, authors, version, design, organism,
    licence, access) and the `<table>_schema.yaml` of each table (`CODE-DATA-011`).

* `CODE-DEPO-005` **Check the archive's size and file-count limits before building the bundle**, and record the
  headroom. Below about 10 % of headroom, split by a criterion that means something to a reader (per dataset, per
  stage), never into arbitrary chunks.
  * *Why:* discovering the limit while uploading forces the bundle and its manifest to be rebuilt. Limits differ per
    archive and some apply per file as well as per record.

* `CODE-DEPO-006` **Deposits and repository link both ways.** The repository records every accession and DOI in
  `PROJECT_CONTEXT.md`; each deposit names the repository, the commit and the licence. Reserve the DOI before
  submission where the archive allows it, so the manuscript can cite it.
  * *Why:* a deposit without a commit does not say which code produced it, and a repository without accessions makes
    the reader hunt for them in the paper.
  * `CITATION.cff` says how to cite the project and lists the DOIs of its data and code deposits.

* `CODE-DEPO-007` **State the re-entry point of each data deposit**: which stage of the analysis it lets a third party
  resume from, and what cannot be reproduced from it (`CODE-REPRO-006`, re-entry points).
  * *Why:* a deposit of intermediate objects is only useful if the reader knows where it plugs into the code.


## 14. Configuration, paths and scripts

*Read when:* you write a script or command-line driver, handle paths, the project root or configuration files, link
external data into `data/`, or are about to store a secret, token or credential.

* `CODE-CONF-001` **The repository MUST be runnable from a fresh clone**: all configuration is tracked in git, and
  the steps from clone to results are documented in `README.md`.
  * *Why:* results that depend on untracked local files cannot be reproduced by anyone else, including the same
    person on another machine. *Trade-off:* configuration that differs between machines must be expressed through
    paths relative to the project root or environment variables.
* `CODE-CONF-002` **Library code MUST NOT contain absolute or machine-specific paths.** Paths enter through
  function parameters, command-line arguments or tracked configuration, and are relative to the
  project root.
* `CODE-CONF-003` **In project scripts and applications, locate the project root from the calling file upwards:
  `pyproject.toml`, or `PROJECT_CONTEXT.md` in a project without one** (`CODE-PROJ-013`, documentation set), such as
  an R project; an environment variable (e.g. `PROJECT_ROOT`) MAY override it. Library code that may be installed as
  a package does not depend on the repository layout: it receives paths as parameters, and locates its own data files
  with `importlib.resources`.
* `CODE-CONF-004` **Inputs that must live outside the repository (large data) are linked into `data/` and their
  origin is documented as in §13 (data provenance).**
* `CODE-CONF-005` **Executable scripts put their logic in a `main()` function guarded by
  `if __name__ == "__main__":`; importing a script MUST NOT run work.**
* `CODE-CONF-006` **Command-line drivers use `argparse` (or `typer` if already a dependency), provide `--help`, and
  expose every analysis parameter that a user may need to change.** The help, or the header of the script, shows at
  least one complete invocation and typical values of the main parameters.
* `CODE-CONF-007` **MUST NOT store secrets, tokens or credentials in code, configuration files or notebooks.**
  * Keep credentials in one folder of the user, outside every repository and readable only by the user (default
    `~/.config/credentials/`, mode 700; another path is declared in `PROJECT_CONTEXT.md` §3). Each project refers
    to it from untracked local configuration. If the agent cannot find the folder, it suggests creating it; the
    user creates and fills it, and the agent checks only that it exists, never reading its contents.

## 15. Reproducibility

*Read when:* you use random numbers, parallel workers or threaded libraries, depend on file or collection order, get
results that differ between runs, thread counts or machines, update the lockfile, or document where third parties can
resume the analysis.

* `CODE-REPRO-001` **Expose random seeds as parameters and use local generators
  (`numpy.random.default_rng(seed)`); MUST NOT rely on implicit global random state.**
* `CODE-REPRO-002` **Results MUST NOT depend on the number of workers, parallel execution order, filesystem
  listing order or iteration order of unordered collections.** Sort explicitly where order
  matters; derive per-task seeds from the master seed and a stable task key, so that random draws are identical.
  Floating-point results MUST agree within a stated tolerance; bit-identical results are not required when the order
  of floating-point operations legitimately changes (parallel reductions, different BLAS).
  * *Why:* parallel execution changes the order of floating-point sums and of random number draws; conclusions must
    not change whether run on a laptop or a cluster.
* `CODE-REPRO-003` **Document operations whose results may vary across runs or environments.**
* `CODE-REPRO-004` **Keep the environment lockfile (see §3, environment) current.**
* `CODE-REPRO-005` **Discrete results MUST NOT depend on the thread count.** A discrete result (a selection, a ranking,
  a neighbour set, a label, a removed item) computed from floating-point values whose order of operations may change
  (threaded BLAS, parallel reductions, approximate search) MUST be identical at any thread count. Make the step
  order-independent: an exact algorithm without threaded reductions, inputs rounded to a stated precision before
  comparisons and ranking, explicit tie-breaking. Test it: run the step at two thread counts (e.g.
  `threadpoolctl.threadpool_limits`) and compare the discrete output exactly. A test on one machine says nothing
  about other CPUs: record the CPU model it was validated on, and compare across CPUs only where a second one is
  available.
  * *Why:* `CODE-REPRO-002` tolerates small floating-point differences, but a threshold, a rank or a graph turns them
    into different decisions. Observed: with 8 instead of 1-4 threads, 1.1 % of the k-NN rows of a single-cell capture
    changed (identical PCA, both with approximate search and with exact brute force through BLAS) and the Leiden
    partition at resolution 2 dropped to ARI 0.72.
  * *Trade-off:* exact single-threaded steps are slower; the rule covers steps whose discrete output is used downstream.
  * *Deviate when:* the step cannot be made order-independent: fix and record the thread count and CPU model, and
    say that the result is environment-specific (`CODE-REPRO-003`).

* `CODE-REPRO-006` **Declare the re-entry points.** The project documentation states, for each stage a third party
  can resume the analysis from: the deposited artefact that corresponds to it, the first notebook or script that
  consumes it, and which parts of the analysis are out of reach from there. A project whose raw data is restricted
  declares at least one re-entry point that does not need it.
  * *Why:* without it, whoever downloads the deposit has to read the code to find where it plugs in, and ends up
    repeating expensive stages the deposit already provided.
  * *Trade-off:* it must be updated whenever the boundaries between stages move; treat it as part of that change, like
    the lockfile (`CODE-REPRO-004`). *Deviate when:* the analysis is a single stage with no publishable intermediates.


## 16. Testing

*Read when:* you write, fix or review tests, choose fixtures or expected values, test an input validation or a pipeline
end to end, or a test fails after a code change.

* `CODE-TEST-001` **Add tests for new behaviour and bug fixes.** For bug fixes, add a regression test that fails
  before the fix and passes after it whenever practical.
* `CODE-TEST-002` **Use pytest. Name tests after behaviour (`test_returns_empty_frame_for_empty_input`), not after
  function names.**
* `CODE-TEST-003` **Test edge cases and error paths, not only the happy path.**
* `CODE-TEST-004` **Test through public interfaces; test private helpers directly only when they contain
  substantial isolated logic.** Avoid tests that mirror implementation details.
* `CODE-TEST-005` **Compare numbers with tolerances (`numpy.testing.assert_allclose`) and tables with
  `polars.testing.assert_frame_equal`.**
* `CODE-TEST-006` **Build small input tables inline or from tiny fixtures in `tests/data/`. Tests MUST NOT read
  real project data or results, nor access the network.**
  * *Why:* tests that read real data are slow, fail on machines without the data, and change their outcome when the
    data change; small fixtures make each test's expectation explicit.
* `CODE-TEST-007` **Keep tests independent: no shared mutable state and no reliance on execution order.**
* `CODE-TEST-008` **For pipelines, SHOULD include an end-to-end test on a minimal fixture whose expected output is
  checked in.**
* `CODE-TEST-009` **Every input validation has a test that triggers it.** Each check at a public entry point
  (`CODE-ROB-001`, `CODE-DATA-003`) has a test that passes the input it guards against (a missing column, a wrong
  dtype, a duplicated key, an empty table, identifiers that do not match) and asserts the specific error. The
  end-to-end test of a pipeline (`CODE-TEST-008`) has a negative counterpart on a deliberately corrupted fixture (a
  truncated file, a duplicated sample) that MUST fail.
  * *Why:* a validation that is never exercised can be dead code (a misspelt column name, an inverted condition);
    the pipeline then passes bad input through while every test stays green (`AGT-VER-005` in
    `AGENTIC_GUIDELINES.md`, refusing bad input).
* `CODE-TEST-010` **Expected values are established independently of the code under test**: from the source the
  code reproduces (a published table, a rule stated in a paper), a hand calculation on a tiny input, or a reference
  implementation, never by running the code and copying its output. When a test fails, MUST NOT change its
  expected value to the observed one until it is established which of the two is right (`AGT-VER-003`,
  `AGT-VER-004`); the commit that changes an expectation states the reason.
  * *Why:* a test whose expectation was copied from the implementation checks only that the code still does what
    it did, bugs included; changing it to match a new output turns a detected regression into a passing test.
  * *Deviate when:* regression tests that pin current behaviour on purpose (snapshot tests) are allowed when marked
    as such in their name or marker, and are not presented as evidence that the behaviour is correct.

## 17. Style

*Read when:* you format Python code, configure ruff, line length or `pre-commit`, order imports, or write string
interpolation or logging messages.

* `CODE-STYLE-001` **Follow PEP 8. Formatting is handled by `ruff format`; do not hand-format against it.**
* `CODE-STYLE-002` **Maximum line length: 99, configured in `pyproject.toml`.**
* `CODE-STYLE-003` **Keep imports at module level unless a lazy or conditional import has a concrete reason.**
  Group them as standard library, third-party, local (ruff rule `I`).
* `CODE-STYLE-004` **Use f-strings for all string interpolation, including `logging` calls (disable ruff rule
  `G004` in `pyproject.toml`).** Use `%`-style lazy logging arguments only where there is a
  measured cost, e.g. debug messages inside hot loops.
* `CODE-STYLE-005` **SHOULD configure `pre-commit` with ruff (lint and format), `shellcheck` and `nbstripout`.**

## 18. Dependencies

*Read when:* you add, upgrade, remove or make optional a library, arrange imports between modules, notebooks and drivers, choose
or review a licence, list dependency licences, or redistribute third-party data, containers or annotations.

* `CODE-DEP-001` **Prefer the standard library and existing project dependencies when they provide a clear
  solution; check the project before adding a library.**
* `CODE-DEP-002` **Add a dependency when it substantially improves correctness, maintainability, performance or
  reliability.** Do not reimplement mature domain algorithms without a good reason; do not add a
  dependency for something a few clear lines can do.
* `CODE-DEP-003` **Heavy or optional dependencies go into an extra in `pyproject.toml`; the core package MUST
  import without them.**

* `CODE-DEP-004` **Keep dependencies directional and visible.** Reusable library modules SHOULD NOT import
  notebooks or command-line drivers. Avoid circular imports; move a shared concept to a cohesive lower-level
  module when necessary. Do not hide a cycle with local imports unless there is a documented reason.
  * *Why:* a maintainer should be able to change presentation without altering the computation layer.
    *Trade-off:* reorganizing established code can break interfaces; apply this to touched boundaries and propose
    unrelated restructuring separately (`CODE-CHG-003`, scope of refactors).
* `CODE-DEP-005` **Before relying on a library or tool that shapes results, check it on a small case with a known
  answer.** On adoption, and on upgrades with behaviour changes, test the conventions the project relies on:
  coordinate base (0 or 1) and interval ends, logarithm base, handling of missing values and ties, strand, and the
  order of the output. Keep the check as a test whose expected values come from outside the library
  (`CODE-TEST-010`).
  * *Why:* a well-maintained library can still follow a convention other than the project's, and the mismatch gives
    plausible numbers rather than an error.
  * *Deviate when:* the dependency does not touch results (plotting, progress bars) or the method is already
    validated against its reference (`CODE-LANG-002`).


### Licensing

* `CODE-LIC-001` **Choose the licence from the most restrictive obligation the project actually carries**, not from
  habit: the licences of the dependencies that are distributed or linked, the terms of the data redistributed in the
  deposits, and any institutional or funder requirement. Record the decision and its inputs in `PROJECT_CONTEXT.md`.
  * **Default when the obligations are unclear: license the code with the most restrictive code licence present**
    (MIT, BSD, Apache-2.0, GPL family), and deposited data and text under the terms of the data (CC family). When
    the obligations conflict (e.g. GPL code with a proprietary dependency), ask the user. Any licence outside these
    sets is read individually before it is relied on.
  * *Why:* the licence of a public repository is a promise to third parties. Choosing it by default and finding an
    incompatible obligation later forces a relicensing, which needs the agreement of everyone who contributed.
  * *Trade-off:* a conservative default can be more restrictive than necessary and limit reuse; it is reversible
    towards a more permissive licence, which is the direction that does not need anyone's permission.

* `CODE-LIC-002` **Keep an inventory of dependency licences that is generated, not written by hand**
  (`pip-licenses`, conda metadata or equivalent), listing each distributed dependency, its licence and whether it is
  copyleft. Regenerate it when the environment changes, alongside the lockfile (`CODE-REPRO-004`).
  * *Why:* a single copyleft dependency changes what the project may be released under, and it is not visible by
    reading the code.
  * **The rule flags, it does not decide.** If the inventory finds strong copyleft, that goes to whoever handles it
    at the institution. These guidelines state no legal conclusions, and neither should an agent applying them.

* `CODE-LIC-003` **Re-examine the licence at defined triggers**, not only when the repository is created: adding a
  dependency, redistributing third-party data, including a container image in a deposit, making a private repository
  public, and before manuscript submission. Each trigger is an item of the release checklist.
  * *Why:* a licence configuration that was right on day one stops being right as soon as the project takes in
    something unplanned — which is exactly when nobody is looking at it.

* `CODE-LIC-004` **Licence code and data separately.** Code under an OSI licence (MIT, BSD-3-Clause or Apache-2.0
  unless an obligation forces otherwise); data, tables and figures under a data licence (CC0-1.0 or CC-BY-4.0), which
  is what Zenodo, BioStudies and most journals expect.
  * *Why:* a software licence applied to a dataset leaves the permissions on the data ambiguous, because its concepts
    (source, object code, linking) do not apply to it.

* `CODE-LIC-005` **A redistributed third-party artefact keeps its own licence and notice.** A container image, a
  reference annotation, a barcode whitelist or a reprocessed matrix carries the upstream terms; record them next to
  the artefact (for example in the container table of `HPC_GUIDELINES.md` `HPC-ENV-002`) and **MUST NOT** relicense
  them under the project's licence.
  * *Why:* including an artefact in a deposit is redistributing it. If its terms are not stated, whoever downloads it
    does not know what they may do with it.
  * *Observed:* an Apptainer image built from a public Docker tag had an empty `org.opencontainers.image.licenses`
    label while bundling software from a vendor's base image with its own terms of service. Depositing that `.sif`
    is redistribution, and the question has to be resolved before, not after.


## 19. Performance

*Read when:* you optimize code, see repeated conversions, allocations or I/O, or consider parallelizing a workload.

* `CODE-PERF-001` **Prioritize correctness and readability; optimize when there is a meaningful expected or
  measured benefit.**
* `CODE-PERF-002` **Avoid repeated expensive conversions, allocations, I/O and computations.**
* `CODE-PERF-003` **Keep optimized code understandable and document non-obvious performance decisions.**
* `CODE-PERF-004` **Parallelize only independent, expensive workloads where the benefit justifies the complexity
  and memory; do not parallelize small or I/O-bound work without evidence.**

## 20. Logging and side effects

*Read when:* you print or log messages or progress bars, or write a function that writes files, uses the network or
holds global or module state.

* `CODE-LOG-001` **Use the `logging` module, not `print()`, in library code.** `tqdm` progress bars are acceptable
  behind a `progress=` flag.
* `CODE-LOG-002` **Functions MUST NOT write files, mutate globals or access the network unless that is their
  stated responsibility.**
* `CODE-LOG-003` **Avoid mutable global state.** Module-level constants are encouraged; if mutable module state is
  unavoidable, make it private (`_name`), access it through functions and document why.
* `CODE-LOG-004` **Prefer pure functions; isolate I/O and side effects at the edges (scripts, loaders, writers).**

## 21. Compatibility and interfaces

*Read when:* you rename, remove or change a public API, output schema, filename, column or serialized format; change a
filter, threshold, classification rule or key that defines outputs; or reuse code from another repository.

* `CODE-IFACE-001` **Treat public APIs, documented output schemas, filenames, column names and serialized formats
  as interfaces.** List them in `PROJECT_CONTEXT.md` §7 (interfaces).
  * *Why:* notebooks, other repositories and people depend on these names; a rename breaks them silently or, worse,
    makes them read the wrong column.
* `CODE-IFACE-002` **MUST NOT rename, remove or change the semantics of an interface unless the task requires it.**
  When it must change, state the compatibility implications explicitly and record the change in
  the decisions log.
* `CODE-IFACE-003` **When a rule defining an output changes (filter, threshold, classification rule, key), say that
  previous outputs are stale and record it in the decisions log.**
* `CODE-IFACE-004` **Code shared across repositories is imported from its home package, never copied.** Exception:
  recipes of this guideline repository MAY be vendored as described in §26 (recipes).

## 22. Notebooks

*Read when:* you create, edit, run, commit or hand over a Jupyter notebook, or decide whether code belongs in a notebook
or in the package, choose between a notebook and a script, or execute notebooks into a run. Apply the full execution
and handover requirements to maintained notebooks. Exploratory drafts follow `AGT-EXP-002` until adopted.

### Notebook structure, parameters and figures

* `CODE-NB-001` **Keep scientific reasoning visible in the notebook and reusable methods in the project package.**
  Show orchestration, simple calculations, checks and plots where the reader uses them. Import reusable logic.
* `CODE-NB-002` **The first code cell resolves the project root (see §14, paths) and enables
  `%load_ext autoreload` / `%autoreload 2`.**
* `CODE-NB-003` **Figures go to `results/<run>/figures/<analysis-id>_<name>.svg` (vector by default) and follow
  `FIGURE_GUIDELINES.md` when present.** Use a stable analysis ID across moves. Preserve existing published paths.
  Name a figure or table by its content, never by its position in a manuscript (`fig3a.svg`); editorial names belong
  to the submission package only (`MS-TRACE-007`).
* `CODE-NB-006` **Write a navigable analysis.** Start with a Markdown cell stating the question, input sources,
  prerequisites, expected outputs and links to the relevant code map or modules. Use named sections for setup,
  inputs/checks, analysis, interpretation and export, omitting sections that do not apply. Each code cell SHOULD
  perform one meaningful step, with prose explaining non-obvious choices and how to interpret the result.
  * *Why:* code and plots alone leave the reader guessing what the analysis establishes.
    *Trade-off:* prose can become stale; update it alongside the cells and distinguish observations from hypotheses.
* `CODE-NB-007` **Expose what the reader can change.** After root setup and imports, put editable parameters in
  one labelled cell (or load one tracked configuration), with units and allowed values where needed. Pass these
  parameters explicitly to package functions; do not redefine them later or copy their defaults into many cells.
  * Name important intermediate results. Avoid hidden inputs from other kernels, `%run` chains and ad hoc
    `sys.path` edits; use the installed project package. Across notebooks, exchange documented files.
  * Tag that cell `parameters`: `workspace runs execute` injects `RUN_ID`, `OVERWRITE` and other values after it
    with papermill (`CODE-NB-014`), and its defaults (`RUN_ID = "dev"`) keep interactive work unchanged. `RUN_ID`
    and `OVERWRITE` belong to the runner: a parameter of either name passed by hand is refused before the notebook
    starts. Values that several notebooks share live in the project configuration and are read in this cell
    (`CODE-NB-013`).
  * *Why:* a single edit point makes the effect of a parameter change traceable.
    *Trade-off:* this is a small configuration surface to maintain; keep it limited to useful analysis choices.
* `CODE-NB-008` **Keep imported logic discoverable.** At the first non-obvious package call, identify the source
  module and function and explain its input, output and scientific role briefly; link to its contract for details.
  Reusable transformations, validation and statistical methods belong in `.py` modules (`CODE-NB-001`, notebook role).
  Keep orchestration, plots and their interpretation visible in the notebook; do not duplicate package code there.
  * *Why:* moving logic out of a notebook helps maintenance only if the reader can find and understand it.
    *Trade-off:* readers cross a file boundary; descriptive calls and source links make that boundary explicit.

### Execution, commits and choice of format

* `CODE-NB-004` **Notebooks MUST run top to bottom on a fresh kernel. Commit them with outputs stripped.**
* `CODE-NB-005` **Notebooks are excluded from ruff and exempt from the docstring rules.**
* `CODE-NB-009` **Verify execution separately from presentation.** Before handing over a changed notebook, run
  it top to bottom on a fresh kernel with the documented environment and a small suitable input; inspect the
  outputs before stripping them for git (`CODE-NB-004`, fresh execution). Autoreload is a convenience, not evidence
  of reproducibility. Record the input, command or UI action, environment and outcome in the handoff.
  * If full execution needs unavailable data or costly compute, report exactly which sections ran and what remains
    unverified. A smoke run does not validate full scientific results. Keep the executed review copy as the run's
    HTML (`CODE-NB-014`), never next to the tracked notebook.
  * *Why:* interactive state can conceal missing steps. *Trade-off:* execution costs time; use an appropriate
    fixture and state its limits instead of claiming an unperformed full run.

* `CODE-NB-010` **Develop interactive scientific analysis in the notebook the reader will use; move heavy or batch computation to scripts.**
  Exploration, visual QC, the choice of thresholds or parameters, statistical interpretation and the generation of
  figures and tables are notebooks in `src/notebooks/` backed by tested package functions (`CODE-NB-001`). Long
  computation (heavy in the sense of `CODE-NB-014`), multi-sample batches, downloads, cluster jobs (`HPC-JOB-001`)
  and established pipelines (`CODE-PIPE-001`) are scripts or workflows that write files which a notebook then
  loads, inspects and interprets.
  * Show the question, a useful intermediate check, the result and its interpretation. Explain a parameter's effect
    where the reader can change it. Avoid a notebook that only calls `run_complete_analysis()`. Show useful
    failures, boundary cases and denominators where they guide interpretation.
  * Every figure or table carries an interpretation that separates observed facts from hypotheses; two to four
    lines is a guide, more for a multi-panel figure.
  * *Deviate when:* the project is a library, a command-line tool or a service with no interactive analysis stage
    (record it in `PROJECT_CONTEXT.md` §3).

### Numbering and the README route

* `CODE-NB-011` **Assign stable three-digit reading positions on adoption.**
  Exploratory drafts carry no number (`_research/20261224_depth/inspect_tail.ipynb`). Maintained notebooks use
  `NNN_description.ipynb`: the analysis starts at 010 in steps of ten (090, 100, 110), and 015 can be inserted if
  helpful. 000 to 009 are kept for transversal notebooks whose role is not known in advance, such as an
  introduction or a final summary; configuration lives in YAML files, not in a notebook. Never infer execution
  dependencies from positions.
  * Use a flat series for a single question. Move to `NNN_topic/` folders, numbered independently inside, when the
    series passes 20 notebooks or the user decides on a clear thematic split, whichever comes first; the agent
    proposes the move and waits for the user. Keep positions unique among siblings. Stable analysis IDs and output
    names SHOULD be independent of position.
  * Check dependencies and phase order on adoption, changed inputs, phase completion and release. Flag conflicts
    and propose a minimal move before renaming. Update links, pipeline commands, dependencies and the README
    together. Avoid renumbering solely to restore gaps.
  * Existing projects with two-digit names (`01_`) keep them as a published interface. When adapting these
    guidelines to such a project, the agent mentions that migrating is possible and migrates only if the user asks.
* `CODE-NB-012` **Publish the maintained notebook route in the root README.** The README MUST link all maintained notebooks.
  List phases, questions, prerequisites and outputs in a valid reading order and identify independent branches.
  Generate the table between `<!-- notebooks:start -->` and `<!-- notebooks:end -->` from declared dependencies:
  `dvc.yaml` when the project has one, otherwise the `Inputs:` and `Outputs:` lines of each notebook's first
  Markdown cell. Keep manual prose, including how to run the route, outside the markers.
  * `workspace notebooks index` reports missing entries, cycles, order violations, outputs without a producer and a
    stale table; `--write` rewrites the table.
  * When `dvc.yaml` and a header disagree, neither wins: the agent reads the notebook's code to see which inputs and
    outputs it really uses, tells the user which declaration is stale (or that both are) and proposes the fix. This
    usually follows a manual edit of the notebook.

### Handover, heavy notebooks and executed HTML

* `CODE-NB-013` **Before handing over a notebook, remove its anti-patterns.** At the final check (`CODE-NB-009`) the agent
  acts on each case:

  | Anti-pattern | Action |
  |---|---|
  | Code cell longer than about 80 lines | Warning. A long function declared in the cell moves to the package; a function that will be tested moves there whatever its size |
  | Trunk variables (usually upper case) declared in a notebook, or one variable repeated across notebooks | MUST move to the project configuration: the agent reports and moves them. A repeated variable with different values stays as it is and is reported to the user |
  | The same function repeated across notebooks | Moves to a `.py` module of the package |
  | Different functions giving the same or a very similar result | Reported to the user, who chooses which one moves to the package |
  | Functions with one name that do different things | Reported to the user, who decides on a rename; small ones may stay in their notebook |

  * Parameters of a single notebook stay in its parameters cell (`CODE-NB-007`); shared values are read from the
    configuration in that cell. `workspace notebooks check` finds long cells, repeated upper-case variables and
    functions with the same name or code; whether two different functions give the same result is the agent's
    judgement.
* `CODE-NB-014` **Keep, inside each run, an HTML of every notebook that wrote into it, executed top to bottom in a fresh kernel.**
  The HTML is a result and follows the run's life cycle (`CODE-PROV-007`): two runs on different dates have one HTML
  each. It sits at the notebook's path inside the run
  (`results/20260510_qc-min100/notebooks/010_quality/020_filter.html`), next to the executed copy, and the run's
  provenance records the commit, the parameters, the date, the duration and a hash of the code cells. A project
  that versions its results with DVC writes it to a stable path instead (`CODE-EXP-003`); DVC used only for inputs
  changes nothing here.
  * `workspace runs execute` runs the notebook with papermill and exports the HTML with nbconvert. Interactive work
    in Jupyter leaves no valid HTML: a run is sealed only when every notebook that wrote into it has its HTML from a
    clean execution, so a notebook worked on interactively is executed again before sealing.
  * A notebook is heavy above 10 minutes or 16 GB of memory, unless a `Heavy notebook:` line in
    `PROJECT_CONTEXT.md` sets other limits. Its first Markdown cell declares `Estimated runtime:` and
    `Estimated memory:`; the agent does not launch it without asking, and on a cluster submits it as a job.
  * `workspace runs status` checks that every sealed or key run has all its HTML, and warns when the run cited by
    the configuration came from code that has changed since: that is documented history, not an error.

## 23. Version control

*Read when:* you commit, write a commit message, push, propose a diff for approval, edit `.gitignore`, or consider
rewriting history or force-pushing.

* `CODE-VCS-001` **Each commit is one logical change; an implementation and its tests go in the same commit.**
* `CODE-VCS-002` **Commit message: a summary line in the imperative, capitalized, at most 50 characters, without
  a trailing period** (`Fix off-by-one in GFF parser`); then a blank line and, when useful, a body
  wrapped at 72 characters explaining why the change is needed and any side effects.
* `CODE-VCS-003` **At the end of each meaningful operation or code change, propose a commit: a summary of the
  diff and the commit message.**
* `CODE-VCS-004` **MUST NOT commit until the user has approved the proposed diff and message. MUST NOT push
  without explicit approval.**
  * *Why:* the user owns the history of the project; reviewing the diff before committing catches unintended
    changes while they are still cheap to undo.
* `CODE-VCS-005` **Maintain a `.gitignore` covering data, results, exploratory roots, environment directories and caches.**
  Exploratory roots are `_research/`, `_sandbox/` and their `WORK` links `_research_work/` and `_sandbox_work/`
  (`CODE-EXP-001`).
* `CODE-VCS-006` **MUST NOT rewrite published history or force-push shared branches unless the user asks.**

## 24. Validation

*Read when:* you have changed code or a notebook and are about to run checks, hand it over or say it works, or tests and
checks could not be run.

* `CODE-VAL-001` **After modifying code, run the most relevant tests and static checks** (`pytest`, `ruff check`,
  `ruff format --check`, `shellcheck` for shell scripts): targeted tests first, the broader
  suite when appropriate.
* `CODE-VAL-002` **MUST NOT claim that tests or checks passed unless they were actually run** (covered in `CORE.md`
  via `AGENTIC_GUIDELINES.md` `AGT-VER-006`).
* `CODE-VAL-003` **If validation cannot be performed, state exactly what was not verified** (covered in `CORE.md`
  via `AGENTIC_GUIDELINES.md` `AGT-VER-006`).
* `CODE-VAL-004` **Run what was changed, not only its tests.** After changing code that produces an output, run the
  changed entry point on a fixture or a small real input and inspect what it produced, where the next step will
  read it: row counts before and after, key columns, a few values against their source (`AGT-VER-001` in
  `AGENTIC_GUIDELINES.md`, outcome over proxy). Report what was inspected.
  * *Why:* tests cover the cases someone thought of; a join that drops rows or a column renamed for a downstream
    reader can pass every test and still change the output.

* `CODE-VAL-005` **Review whether a person can make the next change.** For a substantive code or notebook change,
  trace one representative input through the changed path and identify where a likely follow-up edit belongs,
  which test would check it and which outputs would become stale. Follow the map rather than relying on the
  conversation. Fix confusing names, unnecessary indirection or missing navigation in the touched code.
  * Report a brief reading route and edit point in the handoff, with checks actually run and their limitations.
    Do not require the user to pass a comprehension test or claim that agent self-review proves human usability.
  * *Why:* passing tests establish behaviour, not whether the owner can maintain the implementation.
    *Trade-off:* review is subjective; use concrete edit scenarios rather than a readability score.

## 25. Working process (agents)

*Read when:* always; any task can meet an ambiguous request or an unstated scope, a default parameter, threshold or
reference to choose, results to report, files to delete or overwrite, a long or expensive job or download to launch,
extra documents to create, or file edits to present.

* `CODE-AGENT-001` **Ask before assuming when a request admits more than one reading that changes the result**: a
  vague instruction, a term that can name more than one thing (two files, samples, rules or versions with the same
  name), or an unstated scope. First resolve what the project answers (code, `PROJECT_CONTEXT.md`, the decisions
  log, the data); ask about what remains before doing the work that depends on it.
  * Ask one focused question per decision, with the concrete readings as options and the recommended one first;
    group independent questions in one message.
  * Where a file goes and whether it is a notebook or a script follow `AGT-EXP-001`; open-ended design follows
    `AGENTIC_GUIDELINES.md` §13 (eliciting intent).
  * When one reading is clearly the most plausible, or the readings lead to the same result, proceed and state the
    assumption explicitly in the reply, next to the result it affects, not only in code or logs. Assumptions that
    outlive the task go to the decisions log.
  * Work that cannot be undone (`CODE-AGENT-004`, deletion and overwriting; `CODE-AGENT-005`, long or expensive
    jobs; pushes to shared branches) is never done under an unconfirmed assumption.
  * *Why:* an agent that silently picks one reading delivers a coherent answer to a different question, and the
    error surfaces only when someone checks the premise; a stated assumption costs one sentence and can be corrected
    at once.
  * *Trade-off:* questions interrupt the user; asking what the project already answers, or about choices that do not
    change the result, moves the agent's work to the user.
  * *Deviate when:* no one can answer in time (unattended runs): choose the most plausible reversible reading,
    record it as an assumption in the output, and flag it for review; a doubt about where a file goes is deferred
    instead (`AGT-EXP-001`, placement of new files).
* `CODE-AGENT-002` **State important assumptions explicitly rather than silently choosing defaults**, especially
  analysis parameters, thresholds and reference versions (`CODE-AGENT-001`, stating assumptions).
* `CODE-AGENT-003` **MUST NOT fabricate results, numbers, citations, accessions or tool outputs.** Report only what
  was computed or read, and say where it came from.
* `CODE-AGENT-004` **MUST NOT delete or overwrite data or results, or user files outside the requested edit,
  without explicit confirmation.**
* `CODE-AGENT-005` **Ask before launching jobs that are long-running, expensive, or download large resources.**
  * *Why:* compute, storage and shared resources are limited and their use is the user's decision; a misconfigured
    long job can also occupy resources for hours before the error is visible.
* `CODE-AGENT-006` **Create documents, summaries or example scripts beyond those of §2 (documentation set) only on
  request.**
* `CODE-AGENT-007` **Show only the changed sections when presenting edits to an existing file, unless it is short.**

## 26. Related guidelines

*Read when:* you decide which companion guides to copy into a project, or a guideline links a recipe that you use,
vendor, adapt or find in disagreement with its guide.

Available in the same repository; copy the ones relevant to the project:

* `AGENTIC_GUIDELINES.md` — agent working discipline: scope, evidence, verification, claims, decisions, batches,
  delegation, confidential material, handoffs, iteration. It builds on the rules of §25 (working process); copy it
  into every project developed with agents.
* `MANUSCRIPT_GUIDELINES.md` — manuscripts built on the project's analyses: traceability of figures, tables and
  numbers, claims, citations, pre-submission review, revisions, writing.
* `STATISTICS_GUIDELINES.md` — experimental design, test choice, multiple testing, reporting.
* `FIGURE_GUIDELINES.md` — chart choice, colour, layout, export (planned; not yet available).
* `RNASEQ_BULK_GUIDELINES.md` — bulk RNA-seq from reads to differential expression and enrichment.
* `RNASEQ_LONGREAD_GUIDELINES.md` — long-read RNA-seq (ONT cDNA and direct RNA, PacBio Iso-Seq and Kinnex): isoform
  discovery and curation, novelty, quantification and differential transcript analyses.
* `SCRNASEQ_GUIDELINES.md` — single-cell and single-nucleus RNA-seq.
* `SPATIAL_GUIDELINES.md` — spatial transcriptomics (Visium, Xenium, MERFISH: multiplexed error-robust fluorescence in situ hybridization).
* `META_ANALYSIS_GUIDELINES.md` — combining results across studies, including omics data.
* `SEX_INFERENCE_GUIDELINES.md` — sex-chromosome complement from expression; reference routing.
* `SAMPLE_IDENTITY_GUIDELINES.md` — duplicates, swaps, mixtures and genotype fingerprints.
* `DECONVOLUTION_GUIDELINES.md` — cell-type composition of bulk samples.
* `HPC_GUIDELINES.md` — shared clusters with a batch scheduler: storage roles, data flow, containers, jobs; site
  facts in `hpc_sites/`.
* `MICROBIAL_PROFILING_GUIDELINES.md` — taxonomic profiling of the non-host reads left over from host RNA-seq
  (not for metagenomics, amplicons or clinical diagnostics).
* `STATISTICS_REFERENCES.md`, `OMICS_REFERENCES.md` — references cited by the guidelines above (`references/` upstream,
  `guidelines/references/` in a project).

### Recipes (reference implementations)

* `CODE-RCP-001` **Non-obvious procedures of the domain guidelines MAY have a reference implementation in `recipes/` of
  the same repository**, linked from the guideline as `Recipe: recipes/<area>/<module>.py`. `recipes/README.md` lists,
  per guideline area, which procedures are implemented, delegated to an external tool, or planned, with the scope of
  their tests. Each recipe states the guideline section it implements, its inputs and outputs, and its defaults
  with their source; tests on synthetic data are in `recipes/tests/`. Tests on synthetic data check the contract of
  the code, not the validity of the method on real data.
* `CODE-RCP-002` **When a guideline links a recipe, use it instead of re-implementing the procedure**. Preferred: install the
  repository at a pinned commit and import it. Alternative (vendoring): copy the module together with every
  `recipes` module it imports, its tests, the license and the source commit. Record which one, and the commit, in
  `PROJECT_CONTEXT.md`.
  * *Why:* several agents implementing the same procedure from prose diverge in details (seeds, subsampling, how
    clusters are matched, which tail of a distribution is filtered), and their results stop being comparable.
  * Adapting a recipe follows the levels of `CODE-PIPE-002` (parameters and named constants first; a change to its
    logic is level 4) and is recorded as in `CODE-PIPE-004`.
* `CODE-RCP-004` **If a recipe and its guideline disagree, the guideline wins; report the discrepancy upstream.**
