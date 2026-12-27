# Glossary

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 1.2.0 (2026-12-25)

What the technical terms of these guides mean. It is written for readers who come from biology rather than software,
and for agents and experienced readers who need the exact sense a guide gives a word. Copy it unmodified into
`guidelines/` with the guides (`CODE-USE-001`). Each entry gives the meaning used in the guides and the rules that
define or govern it; where an entry and a rule differ, the rule wins.

Terms are grouped by topic and sorted alphabetically within each group.

## Reading the guides

- **Deviate when**: a sub-item of a rule naming situations it does not cover. After a MUST rule, the situation is
  outside the rule's scope, not an exception to it (`CODING_GUIDELINES.md` §0).
- **Guide**: one of the `*_GUIDELINES.md` files, a set of numbered rules for one domain or activity, copied unmodified
  into each project (`CODE-USE-001`, `CODE-USE-003`).
- **MUST, MUST NOT, SHOULD, SHOULD NOT, MAY**: the strength of a rule, as in RFC 2119. MUST rules are hard
  constraints that can be checked; SHOULD rules are strong defaults that a reason stated in the change or in
  `PROJECT_CONTEXT.md` can set aside; MAY is allowed, not required. A rule without a key word is a default with the
  force of SHOULD (`CODING_GUIDELINES.md` §0).
- **Override**: a project's documented departure from a rule, listed in *Overrides* of `PROJECT_CONTEXT.md` with the
  rule identifier, the replacement and the reason. It wins only for the rules it lists (`CODE-PROJ-008`,
  `CODE-USE-004`).
- **Read when**: the first line of each numbered section, saying which tasks need it; the routing tiers use it
  (`CODE-USE-009`).
- **Routing tiers (`CORE.md`, routers)**: files generated in `guidelines/routing/` from the copied guides. `CORE.md`
  holds the rules that apply to every task; the routers say which line ranges to read for a given task. Agents read
  them instead of whole guides, and nobody edits them by hand (`CODE-USE-009`).
- **Rule identifier (rule ID)**: the stable label of a rule, `PREFIX-TOPIC-NNN` (for example `CODE-VCS-004`). It is
  kept when the rule moves, and a removed rule's identifier is retired, never reused; the registry is `RULE_IDS.tsv`
  (`CODE-USE-008`).
- **Semantic versioning (MAJOR, MINOR, PATCH)**: every guide carries `Version X.Y.Z`. MAJOR when an override written
  against the previous version may no longer apply; MINOR for new rules or requirements that leave overrides valid;
  PATCH for wording that does not change what a rule requires (`CODE-USE-007`).
- **Why, Trade-off**: sub-items that give a rule's reason and its cost, so that a reader can judge an exception.

## Project documents

- **`AGENTS.md`**: the entry point that coding agents read automatically. It only points to other files
  (`CODE-PROJ-013`, `CODE-PROJ-015`); `CLAUDE.md` or `GEMINI.md` point to it.
- **Claims table**: the table of a manuscript's load-bearing claims, each with its evidence and scope
  (`MS-CLAIM-001`).
- **`CODE_MAP.md`**: the reading guide to the code for people: where things are, what depends on what, and common
  edits (`CODE-PROJ-011`, `CODE-PROJ-012`).
- **`CONTRIBUTING.md`**: how collaborators set up the project, check it and propose changes; for repositories shared
  with others (`CODE-PROJ-013`).
- **Decisions log**: the dated record of substantive decisions and their reasons, in §9 of `PROJECT_CONTEXT.md`
  (`CODE-PROJ-009`, `AGT-USER-004`).
- **Handoff**: a file (`handoffs/CURRENT.md`, or one per line of work) that holds the changing state of the work so
  that the next session, another agent or a person can continue: what is in progress, what is blocked, the next step.
  It is a dated snapshot, updated when that state changes for the next session (a decision, a merge or push, a job, the
  end of a session) and checked against the live state before use (`AGT-SESS-001` to `AGT-SESS-004`,
  `AGT-EVID-005`).
- **Ledger**: the record of a long batch, written as each unit finishes; it outranks memory when the work resumes
  (`AGT-BATCH-009`).
- **Logbook**: a record kept outside the project, such as a personal lab notebook, that some projects name in their
  instructions; agents add a line for each unit of work (`AGT-SESS-007` to `AGT-SESS-009`).
- **`PROJECT_CONTEXT.md`**: the project's own facts and decisions in nine fixed sections: purpose, stack, layout,
  domain vocabulary, data model, conventions, interfaces, overrides and decisions log (`CODE-PROJ-016`).
- **`README.md`**: what the project does, how to install and run it, and where outputs go, including the route
  through the maintained notebooks (`CODE-PROJ-013`, `CODE-NB-012`).
- **Task inventory**: the single list of pending work (`TODO.md`, the repository's issues, or an external tracker),
  declared in `PROJECT_CONTEXT.md` (`CODE-PROJ-013`).

## Agents and sessions

- **Agent (coding agent)**: an AI model that reads files, runs commands and edits code for the user, rather than only
  answering in a chat.
- **Approval**: the user's explicit yes to a step the guides reserve for them, such as a design before building
  (`AGT-INTENT-009`), a commit or a push (`CODE-VCS-004`), deleting data (`CODE-AGENT-004`) or a long or expensive job
  (`CODE-AGENT-005`).
- **Batch**: a long piece of work that an agent carries out under a written brief, without asking at each step
  (`AGT-BATCH-001`).
- **Context (context window)**: everything a model has in view during a session: its instructions, the files it has
  read and the conversation. It is limited, and the agent does not know what is not in it (`AGT-DEL-007`).
- **Delegation brief**: the instructions written for a subagent. It carries its own context and authority, because
  the subagent sees nothing else (`AGT-DEL-002`, `AGT-DEL-003`).
- **Exploratory result**: a result from drafts, unplanned analyses or a criterion chosen after seeing the data. It
  stays exploratory when its code is adopted or rerun on the same data; a test planned in advance on independent data
  confirms it, and the confirmation is reported separately (`AGT-CLAIM-005`, `STAT-DES-001`, `MS-CLAIM-003`).
- **Fresh context**: a session or subagent that starts without the history of the current one. Reviews use it, so
  that the reviewer does not share the author's assumptions (`AGT-CHAL-002`, `AGT-REV-001`).
- **Proportionality**: scaling the effort spent on checks to the cost of being wrong, not to the budget or compute
  left over (`AGT-PROP-001`, `AGT-PROP-003`).
- **Real output**: the deliverable the goal names, made from the target data or a share of it. Tests on simulated
  data, pilots, benchmarks and checking runs are not real output unless the goal names one of them as the
  deliverable; a status report starts with it (`AGT-BATCH-004`, `AGT-USER-003`).
- **Review**: an independent reading of work before it is integrated, with findings stated so that they can be acted
  on (`AGT-REV-001`, `AGT-REV-002`).
- **Session**: one continuous conversation with an agent. It ends, and whatever must outlive it goes to files
  (`AGT-SESS-005`, `AGT-SESS-006`).
- **Subagent (worker)**: an agent started by another agent for a bounded task, with its own context; it reports back
  to the agent that started it (`AGT-DEL-001` to `AGT-DEL-010`).
- **Unattended (scheduled) agent**: an agent that runs with no one present to approve its commands, for example a
  scheduled task (`AGT-BATCH-005`).

## Version control and collaboration

- **Branch**: a separate line of commits, so that work can go on without changing the main line until it is merged.
- **CI (continuous integration)**: checks (tests, linters, guide checks) that a server runs automatically on every
  push or pull request.
- **Clone**: a complete local copy of a repository with its history. A fresh clone, with nothing added, shows that a
  project runs from its documented inputs alone (`CODE-CONF-001`).
- **Commit**: a recorded snapshot of changes, with a message saying what changed and why; one logical change each
  (`CODE-VCS-001`, `CODE-VCS-002`). Its hash identifies the exact code.
- **Diff**: the line-by-line difference between two versions of files.
- **Dirty tree (uncommitted changes)**: files changed since the last commit. The commit hash alone then does not
  identify the code that ran (`CODE-PROV-008`).
- **Force-push, rewriting history**: replacing commits that others may already have; not done on shared branches
  unless the user asks (`CODE-VCS-006`).
- **Git**: the version control system the guides assume. It records every change to the files it tracks.
- **`.gitignore`**: the list of paths Git does not track: data, results, exploratory roots, environments and caches
  (`CODE-VCS-005`).
- **Linter, formatter**: tools that check code for style and common errors (`ruff check`) or rewrite its layout
  (`ruff format`); `shellcheck` does the same for shell scripts (`CODE-STYLE-001`, `CODE-STYLE-005`).
- **Merge**: joining the commits of one branch into another.
- **Patch**: a file holding a diff, which `git apply` replays on a given commit (`CODE-PROV-008`).
- **pre-commit**: a tool that runs linters and checks before each commit, and in CI (`CODE-STYLE-005`).
- **Pull request (PR)**: a proposal, on GitHub, to merge a branch into the main line; changes are reviewed and CI runs
  before the merge. A stacked pull request is based on the branch of another one, not on the main line.
- **Push**: sending local commits to the shared remote. An agent pushes only with the user's approval
  (`CODE-VCS-004`).
- **Rebase**: rewriting a branch so that its commits sit on top of a newer base; it changes history.
- **Remote**: the shared copy of a repository on a server such as GitHub, from which clones are made and to which
  commits are pushed.
- **Repository (repo)**: a project folder tracked by Git, with its full history.
- **Tag**: a fixed name for one commit, such as the commit of a submission (`MS-TRACE-004`).

## Code and environments

- **Absolute (hard-coded) path**: a path written for one machine (`/home/alex/data.csv`). Code derives paths from the
  project root or from variables instead (`CODE-CONF-002`, `HPC-STOR-003`).
- **Anti-pattern**: a way of writing code or notebooks that looks reasonable but causes trouble later, such as the
  same constant repeated in several notebooks, very long cells or functions copied instead of imported; removed
  before a notebook is handed over (`CODE-NB-013`).
- **Command-line driver (CLI)**: a script run from the shell with options such as `--input` and `--help`
  (`CODE-CONF-006`).
- **Container, image**: a packaged environment (an Apptainer `.sif` file, a Docker image) that runs the same on every
  machine; its digest (checksum) identifies it (`HPC-ENV-001`, `HPC-ENV-002`).
- **Dependency, extra**: a library the project uses; an extra is an optional group of dependencies installed only
  when needed (`CODE-DEP-001` to `CODE-DEP-005`).
- **Docstring**: the text at the start of a module or function that says what it does and how to use it
  (`CODE-DOC-017`).
- **Environment**: the set of installed software a project runs with, usually a conda environment plus the project's
  own package (`CODE-LANG-007`).
- **Function, module, package, script**: a function is a named block of code; a module is a `.py` file of
  functions; a package is a folder of modules installed together (`src/<package>/`); a script is run directly to do
  one task (`CODE-LANG-008`).
- **Idempotent**: giving the same result when run again. An idempotent job can be restarted after a failure without
  harm (`HPC-JOB-005`).
- **Interface (API)**: what other code or people rely on: function signatures, output files, their columns and their
  names. It changes only on purpose (`CODE-IFACE-001`, `CODE-IFACE-002`).
- **Lockfile**: the exact version of every installed package, exported from the environment so that it can be
  rebuilt (`CODE-REPRO-004`).
- **Production**: the code and runs that produce results others use, as opposed to tests, pilots and drafts. "Test
  before production" means a short run on reduced input before the full job (`HPC-JOB-003`).
- **Refactor**: changing the structure of code without changing what it does.
- **Secret, credential**: a password, token or key. It never goes into code or the repository (`CODE-CONF-007`).
- **Seed**: the starting number of a random generator, exposed as a parameter so that results repeat
  (`CODE-REPRO-001`).

## Tests and checks

- **Edge case**: an unusual but valid input, such as an empty table, a single sample or a missing group
  (`CODE-ROB-003`, `CODE-TEST-003`).
- **End-to-end test**: a test that runs a whole pipeline on a minimal input and compares the final output
  (`CODE-TEST-008`).
- **Expected value**: what a test compares against. It comes from outside the code under test, never from running it
  (`CODE-TEST-010`).
- **Fixture**: a small input prepared for tests (`CODE-TEST-006`).
- **Known case, negative control**: an input whose correct answer is known, or one that should give no signal or be
  refused; it shows that a check can fail (`AGT-VER-005`, `STAT-DES-007`).
- **Regression, snapshot test**: a regression is something that used to work and broke. A snapshot test pins the
  current output on purpose; it is not evidence that the output is right (`CODE-TEST-010`).
- **Smoke test**: a quick run that shows that something works at all, before a long one.
- **Unit test**: a test of one function or behaviour on small inputs, run with `pytest` (`CODE-TEST-001`,
  `CODE-TEST-002`).

## Data and tables

- **Atomic table, aggregate**: the atomic table is the most granular one (one row per observation), the source of
  truth; aggregates (counts, means per group) are derived from it, never accumulated (`CODE-DATA-007`).
- **Cardinality (of a join)**: how many rows on one side match each row on the other (1:1, many:1). Stating it stops
  a join from silently duplicating or dropping rows (`CODE-DATA-005`).
- **Checksum (SHA-256, MD5)**: a short fingerprint computed from a file's bytes; it changes if a single byte changes.
  Used to verify downloads and copies (`CODE-DL-001`, `CODE-PROV-001`).
- **Controlled vocabulary**: the one declared spelling of each label (cell types, conditions), imported everywhere
  it is used (`CODE-NAME-006`).
- **Copy of record, replica**: the copy of raw data that counts, read-only and verified against its checksums, and
  the working copies made from it (`CODE-PROV-001`, `HPC-FLOW-001`).
- **Data dictionary**: `<table>_schema.yaml` next to a table, giving the meaning, unit, allowed values and coding of
  missing values of each column (`CODE-DATA-011`).
- **dtype**: the data type of a column: integer, float, string, category (`CODE-DATA-003`).
- **Entity key**: the column or columns that identify each row, such as `sample_id`, stable across tables
  (`CODE-DATA-008`).
- **Manifest**: a table of files with their size, checksum and origin (`CODE-DEPO-004`).
- **null, NaN**: null is a missing value; NaN ("not a number") is a floating-point result such as 0/0. polars keeps
  them apart, and a missing value is never written as 0 (`CODE-NUM-003`, `STAT-EXPL-002`).
- **Parquet**: an open file format for tables that keeps the data types; the default for tables (`CODE-DATA-009`).
- **polars, pandas**: Python libraries for tables; polars is the default (`CODE-DATA-001`).
- **Raw data**: inputs as received from the instrument, the facility or the archive; never edited
  (`CODE-PROV-001`).
- **Schema**: the columns a table must have and their types (`CODE-DATA-003`).
- **Sentinel value**: a number used as a code for a missing value (`-99`, `999`), replaced by null when the data are
  read (`CODE-DATA-010`).
- **Tidy table**: one variable per column, one observation per row, units outside the values (`CODE-DATA-012`).

## Notebooks, runs and provenance

- **Adoption**: bringing what a result needs from `_research/` into the maintained analysis, to its full standards
  (`CODE-EXP-002`).
- **Analysis ID**: the stable name of an analysis used in output file names, independent of the notebook's position
  (`CODE-NB-003`, `CODE-NB-011`).
- **Cell, kernel, fresh kernel**: a notebook is made of cells; the kernel is the process that runs them and keeps
  their variables. A fresh kernel starts empty, so a notebook run top to bottom in one does not depend on hidden state
  (`CODE-NB-004`).
- **Code hash**: a fingerprint of a notebook's code cells, recorded with each run (`CODE-NB-014`).
- **Dev run**: `results/dev/`, a scratch run for interactive work that is never registered or sealed.
- **Executed HTML**: the HTML export of a notebook run top to bottom by `workspace runs execute`, kept inside the run
  as the record of what produced it (`CODE-NB-014`).
- **Exploratory roots (`_research/`, `_sandbox/`)**: gitignored folders for drafts (`_research/YYYYMMDD_<question>/`,
  each with a `notes.md`) and for trial environments (`_sandbox/`). They skip ceremony, never safeguards
  (`AGT-EXP-001`, `AGT-EXP-002`).
- **Maintained code, maintained notebook**: the code and notebooks that produce kept results and follow all the
  rules, as opposed to exploratory drafts (`CODE-EXP-001`).
- **Notebook**: a Jupyter file (`.ipynb`) that mixes code, results and text (`CODE-NB-001`).
- **papermill**: a tool that runs a notebook from the command line with given parameters; `workspace runs execute`
  uses it (`CODE-NB-014`).
- **Parameters cell**: the notebook cell tagged `parameters`, which holds the values a reader may change (`RUN_ID`,
  thresholds); papermill replaces them (`CODE-NB-007`).
- **Provenance**: the record of how a result was made: the code version, parameters, inputs and their checksums, the
  environment, the machine and the job. In a run it is `provenance.json` (`CODE-PROV-003`, `CODE-PROV-008`,
  `HPC-PROV-001`).
- **Reading position (`NNN_`)**: the three-digit prefix of a maintained notebook (`010_quality.ipynb`) that orders
  the reading route, not the execution; 000 to 009 are kept for transversal notebooks such as an introduction or a
  summary (`CODE-NB-011`).
- **Re-entry point**: a stored intermediate from which an analysis can restart without repeating earlier stages
  (`CODE-REPRO-006`).
- **Run**: one dated execution of an analysis into its own folder, `results/YYYYMMDD_<descriptor>/`, with its outputs
  and provenance (`CODE-PROV-003`).
- **Run states (open, sealed, key, superseded)**: open while it is iterated; sealed once it is used, and read-only
  from then on; key, a milestone the user chooses, never deleted; superseded, no longer to be used, moved aside and
  refused by scripts (`CODE-PROV-006`, `CODE-PROV-007`).
- **`RUNS.tsv`**: the registry of runs at the repository root, tracked in Git: ID, status, tags, date, reason and link
  (`CODE-PROV-007`).
- **Stale output**: an output made under code or a rule that has changed since (`CODE-IFACE-003`).
- **workspace**: the recipe tool (`python -m recipes.common.workspace`, in `recipes/common/workspace/`) that creates
  exploratory folders and runs, executes notebooks, seals runs and checks a project.
- **Writer**: a notebook or script that writes into a run; each has its own entry in the run's provenance
  (`CODE-PROV-003`).

## Clusters (HPC)

- **Allocation (interactive job)**: compute resources reserved for interactive work (`HPC-JOB-007`).
- **Cache**: files kept to avoid downloading or computing them again (packages, images). On a cluster they go under
  `WORK/cache/` (`HPC-ENV-003`).
- **Job, job array**: a unit of work submitted to the scheduler; an array runs the same script over many independent
  inputs (`HPC-JOB-004`).
- **Login node, compute node**: users connect to the login node and submit jobs from it, but never compute there;
  compute nodes run the jobs (`HPC-AGENT-001`).
- **Partition, QoS**: the queues of a cluster and their limits (time, memory, priority), described in the site
  profile.
- **Promotion**: copying a key run from `WORK` to `ARCHIVE` together with its checksums (`HPC-FLOW-002`,
  `recipes/hpc/promote.sh`).
- **Purge**: the automatic deletion of old files from scratch storage (`WORK`) by the site (`HPC-FLOW-004`).
- **Quota**: the limit on space and on number of files per user or project in a storage area (`HPC-AGENT-004`).
- **Site profile**: the dated facts of one cluster: storage paths, partitions, purge policy (`guidelines/hpc_sites/`).
- **Slurm (`sbatch`, `squeue`, `sacct`)**: the scheduler that queues jobs on the cluster. `sbatch` submits a job,
  `squeue` lists queued and running jobs, and `sacct` reports finished ones with the time and memory they used
  (`HPC-AGENT-005`).
- **Staging**: copying inputs from `ARCHIVE` to `WORK` before jobs read them (`HPC-FLOW-001`).
- **Storage roles (`CODE`, `WORK`, `ARCHIVE`, `NODE`)**: `CODE` holds the Git clone; `WORK` is fast scratch for what
  jobs read and write, not permanent; `ARCHIVE` keeps raw inputs and promoted results long term; `NODE` is the local
  disk of a compute node, for one job (`HPC-STOR-001`).
- **Symbolic link (symlink)**: a file that points to another path. A repository reaches `WORK` and `ARCHIVE` through
  gitignored links (`HPC-STOR-004`).

## Pipelines, deposits and manuscripts

- **Accession**: the identifier of a dataset in a public archive such as ENA, GEO or ArrayExpress (`CODE-DEPO-003`,
  `MS-TRACE-005`).
- **Archive of record**: the archive where each kind of artefact belongs: raw reads in ENA or SRA, processed tables in
  BioStudies or ArrayExpress, code with a DOI snapshot (`CODE-DEPO-001`).
- **Bundle, deposit**: the set of files uploaded to an archive, with its manifest (`CODE-DEPO-004`).
- **DOI**: a persistent identifier of a publication, a dataset or a software release (`CODE-DEPO-006`).
- **DVC (Data Version Control)**: an optional tool that versions data next to Git, with a cache, a remote store and a
  `dvc.lock` file (`CODE-EXP-003`).
- **Equivalence test**: a test showing that a modified pipeline step gives the same result as the original one where
  it should (`CODE-PIPE-003`).
- **nf-core**: a community collection of Nextflow pipelines with versioned releases (`CODE-PIPE-001`).
- **Pinned release**: a pipeline or tool fixed to an exact version or commit (`CODE-PIPE-004`).
- **Pipeline, workflow manager, stage**: a pipeline is a chain of processing steps (stages); a workflow manager such
  as Nextflow or Snakemake runs them, tracks which are done and restarts the ones that failed (`CODE-PIPE-001`).
- **Pipeline deviation, return condition**: a recorded departure from an established pipeline, with the condition
  under which the project returns to it (`CODE-PIPE-004`, `CODE-PIPE-005`).
- **Provenance record (manuscript)**: the table (e.g. `paper/provenance.tsv`) that says where each number or fact of
  a manuscript that is not generated comes from: a command, a file, a citation, or why a chosen setting is not a
  result (`MS-TRACE-006`).
- **Sidecar**: a small text file next to a figure or table (`<name>.source.txt`) naming the script, the run and the
  commit that produced it (with DVC, the stable path and the tag instead of the run) (`MS-TRACE-001`).
- **Source data**: the values behind a figure or a supplementary table, published as an open file
  (`MS-TRACE-007`).
- **Values file**: the generated file from which the manuscript takes every generated number, such as LaTeX macros
  or a YAML file (`MS-TRACE-002`).
