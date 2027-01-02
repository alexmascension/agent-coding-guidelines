# Changelog

All notable changes to the guideline files in this repository are recorded here. The format
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and each guideline file is
versioned with [Semantic Versioning](https://semver.org/) as defined in `CODING_GUIDELINES.md`
§0 (versioning).



## 2027-01-02 (upstream source review of 2027-01)

Adapts obra/superpowers v7.1.0 (commit `522986d`, reviewed from `22f0b46`). zhengxinchang/isomatch moved from
`27f467d` to `077a462` without changing the defaults the long-read guide cites.

### AGENTIC_GUIDELINES.md [1.12.0]

#### Added

- `AGT-BATCH-010` (§8, batches): a batch that commits works on a branch of its own, created before the first edit,
  unless the user named the main branch; "go ahead" authorises the work, not where it lands (superpowers
  `executing-plans` and `subagent-driven-development/references/branch-guard.md`).

#### Changed

- `AGT-INTENT-001` (§13): a new, standalone one-file tool whose missing details have obvious defaults is built
  directly, with the defaults stated (superpowers `brainstorming`).
- `AGT-INTENT-004` (§13): when the request and the project make the why plain, it is stated as a reading the user
  can correct instead of asked (superpowers `brainstorming`, with its 15-to-6-of-35 test result).
- `AGT-INTENT-007` (§13): a change that fits whole in a message is its own design: shown, approved, then made, with
  no written design or plan (superpowers `brainstorming`).
- `AGT-BATCH-007` (§8): the closing report, and the pull request description, also list deferred findings; the
  version history does not recover rulings or deferred findings (superpowers `subagent-driven-development`).
- `AGT-DEL-007` (§9): a task brief from a plan opens with the plan's goal and the constraints that bind every task
  (superpowers `subagent-driven-development`).
- `AGT-PLAN-001` (§14): files are named by path, not line numbers (superpowers `writing-plans`).
- `AGT-PLAN-005` (§14): the plan's checks outside its tasks run before the final review (superpowers
  `executing-plans`, `subagent-driven-development/references/final-review.md`).
- §0: superpowers reviewed at commit `522986d`.

MINOR: one new rule and requirements added to existing rules; no rule removed or reversed.

### references

- `SOURCE_REPOS.toml`: superpowers reviewed up to `522986d` and isomatch up to `077a462` (2027-01-02); `into` fields
  updated; new paths for superpowers' `executing-plans/scripts/` and isomatch's `docs/merge.md`, `docs/classify.md`
  and `docs/bench.md`, where the README content the guide cites now lives.

## 2026-12-27 (preambles and SCRNASEQ §10 subsections)

The two items the reviews of #53 and #54 left in `TODO.md` for the domain guides. No rule changes.

### MANUSCRIPT_GUIDELINES.md [1.6.1]

#### Changed

- Preamble: *Deviate when* names the situations a rule does not cover (after a MUST rule they are outside its
  scope, not exceptions to it), as in the CODING, AGENTIC and HPC preambles and the glossary.

### MICROBIAL_PROFILING_GUIDELINES.md [2.0.5]

#### Changed

- Preamble: *Deviate when* as in `MANUSCRIPT_GUIDELINES.md` above.

### RNASEQ_BULK_GUIDELINES.md [4.2.1]

#### Changed

- Preamble: *Deviate when* as in `MANUSCRIPT_GUIDELINES.md` above.

### RNASEQ_LONGREAD_GUIDELINES.md [1.0.2]

#### Changed

- Preamble: *Deviate when* as in `MANUSCRIPT_GUIDELINES.md` above.

### SCRNASEQ_GUIDELINES.md [6.2.1]

#### Changed

- Preamble: *Deviate when* as in `MANUSCRIPT_GUIDELINES.md` above.
- §10 (differential expression between conditions): three `###` subsections, 10.1 Pseudobulk and mixed models
  (`SC-DE-001` to `SC-DE-004` and `SC-DE-006`), 10.2 Correction, calibration and reading DE lists (`SC-DE-005`,
  `SC-DE-007` to `SC-DE-010`) and 10.3 Other aggregations, detection, variability and zero inflation (`SC-DE-011` to
  `SC-DE-014`). No rule moves. The router now lists their line ranges, so a lookup in §10 reads about 1,500 tokens
  instead of 4,100, and the route stays within the ~8,000 tokens of `CODE-USE-009`.

### SEX_INFERENCE_GUIDELINES.md [3.0.4]

#### Changed

- Preamble: *Deviate when* as in `MANUSCRIPT_GUIDELINES.md` above.

### STATISTICS_GUIDELINES.md [3.3.1]

#### Changed

- `STAT-USE-002` (§0), the note on the audience: *Deviate when* as in `MANUSCRIPT_GUIDELINES.md` above.

### TODO.md

- The preamble item is done; the item on large sections no longer lists SCRNASEQ §10.

## 2026-12-25 (navigation and core from the integrity review)

Shorter reads for agents: subheadings that the routers can index, and shorter core rules with the same meaning.

### AGENTIC_GUIDELINES.md [1.11.1]

#### Changed

- `AGT-PROP-003` (§1), `AGT-EVID-001` (§3), `AGT-VER-003` and `AGT-VER-006` (§5): shorter wording, same
  requirements.

### CODING_GUIDELINES.md [4.21.0]

#### Changed

- §13 and §22: eight `###` subheadings (exploratory work and DVC; raw inputs and files in Git; run outputs,
  sealing, replacement and recovery; backups and manual decisions; notebook structure, parameters and figures;
  execution, commits and choice of format; numbering and the README route; handover, heavy notebooks and executed
  HTML). `CODE-NB-004` and `CODE-NB-005` move to the head of the second subsection of §22, next to the execution
  checks that cite them; no rule leaves its section. The router now gives line ranges for each subsection, so a
  lookup of the sealing rules reads about 1,600 tokens of §13 instead of the whole section.
- `CODE-USE-009` (§0): the cold walk counts two index lookups (a compact view counts as a third) and one read, and
  its ~8,000-token budget includes the guide's router; a section that cannot meet them is divided into
  subsections; *Why* explains why two indices apply the one-step selection of the cited work.
- `CODE-IFACE-003` (§21): the headline carries the duty to say that earlier outputs are stale and to record it in
  the decisions log, which the body already required, so `CORE.md` and the compact view show it.
- `CODE-USE-003` and `CODE-USE-004` (§0), `CODE-EXP-001` (§13), `CODE-AGENT-006` and `CODE-AGENT-007` (§25):
  shorter wording, same requirements; the reason of `CODE-USE-003` moves to *Why*, out of `CORE.md`.
- §25: its opening sentence moves to the `AGENTIC_GUIDELINES.md` entry of §26, out of `CORE.md`.

#### Note

`CORE.md` goes from about 2,090 to 1,960 tokens (2,010 before the coherence fixes, which added to it).

### TODO.md

- Sections above ~1,500 tokens without subsections, whose route can exceed the budget of `CODE-USE-009`.

## 2026-12-25 (coherence fixes from the integrity review)

Contradictions between rules found by the integrity review of the series #40–#50, settled without changing
identifiers.

### AGENTIC_GUIDELINES.md [1.11.0]

#### Changed

- `AGT-INTENT-004` (§13) and `AGT-BATCH-007` (§8): where a file goes, and whether it is a notebook or a script,
  follow `AGT-EXP-001`; the example asks for the purpose before offering choices.
- `AGT-BATCH-004` (§8): a benchmark the user asked for as the result is real output.
- `AGT-BATCH-007` (§8): a deferred placement question is recorded.
- `AGT-PROP-001` (§1): "when unsure, treat the task as the more expensive kind" moves from *Trade-off* into the
  rule, so that `CORE.md` carries it.
- `AGT-DEL-001` (§9): searching, extracting, classifying and checklists from prose go to a mid tier at least, as in
  `AGT-DEL-011`.
- `AGT-USER-004` (§7): the entry records the outputs the decision affects, as in `CODE-PROJ-009`.
- `AGT-VER-006` (§5): no longer cites `CODE-VAL-002` and `003`, which cite it.
- Preamble: *Deviate when* names situations outside a rule, as in CODING.

### CODING_GUIDELINES.md [4.20.0]

#### Changed

- `CODE-AGENT-001` (§25): file placement follows `AGT-EXP-001`, open-ended design AGENTIC §13; an unattended run
  defers a placement doubt instead of choosing.
- `CODE-AGENT-004` (§25): editing the file the user asked to edit is not overwriting it.
- `CODE-REPRO-005` (§15): discrete results MUST NOT depend on the thread count; the CPU model the test ran on is
  recorded; the fallback moves to *Deviate when*.
- `CODE-NB-014` (§22) and `CODE-EXP-003` (§13): stable paths only when DVC versions results.
- `CODE-USE-001`, `CODE-USE-005`, `CODE-USE-006`, `CODE-USE-008` (§0): the glossary is copied; examples name guides
  that exist; headlines state the rule; prefixes are those of `RULE_IDS.tsv`.
- `CODE-DOC-016` (§9): a rule identifier needs a description only when its sentence does not say what it is about.
- `CODE-LANG-007` (§3): *Deviate when* for cluster images and Python-only projects with a lock file.
- `CODE-LIC-001` (§18): code and data licences are chosen separately; conflicts go to the user.
- `CODE-CONF-003` (§14): the project root of a project without `pyproject.toml` is found by `PROJECT_CONTEXT.md`.
- `CODE-PROJ-013` (§2): the example of a copied domain guide names one that exists.
- `CODE-DOC-010` (§9): *Deviate when* names the situations a rule does not cover, as in the preamble.
- `CODE-NUM-013` (§11): cites `CODE-REPRO-005` for reproducibility across thread counts.

### HPC_GUIDELINES.md [1.12.0]

#### Changed

- `HPC-STOR-005` (§1): the headline states the rule: `CODE` holds the repository only; environments, caches and job
  output never go there.
- `HPC-AGENT-002` (§8): the headline carries the whole condition (partition or QoS, deleting or overwriting).
- `HPC-PROV-002` (§7): stable paths under DVC.
- §1 *Read when* names exploratory work. Preamble as in AGENTIC.

### MANUSCRIPT_GUIDELINES.md [1.6.0]

#### Changed

- `MS-TRACE-002` and `MS-TRACE-004` (§2): numbers and facts that are not generated are checked against their row in
  the provenance record (`MS-TRACE-006`); the headline of `MS-TRACE-002` covers the numbers the analysis computes,
  and under DVC the decisions log records the tag alone.
- `MS-TRACE-001` (§2): under DVC the script takes the stable path and the sidecar names the script, the stable path,
  the commit and the tag.
- `MS-RESP-003` (§6): every generated figure and number of each version can be regenerated.
- `MS-CITE-003` (§4): a changed citation is checked again even when its sentence did not change, and the second check of
  `AGT-DEL-005` runs in the same round.

### GLOSSARY.md [1.2.0]

#### Changed

- *Exploratory result* stays exploratory when its code is adopted; *Real output* includes a benchmark the user asked
  for as the result.
- *Sidecar* under DVC; the *Values file* holds the generated numbers.

### SCRNASEQ_GUIDELINES.md [6.2.0]

#### Changed

- `SC-CLUST-004` (§8): a clustering that drives decisions MUST NOT depend on the thread count, with the CPU model it
  was validated on recorded, as in `CODE-REPRO-005`; the method is unchanged. MINOR: the scope of the rule narrows
  from any CPU to any thread count, so overrides still apply.
- `SC-QC-010` (§4): the MUST moves from *Why* into step 4 of the rule, with the same meaning.

### SEX_INFERENCE_GUIDELINES.md [3.0.3]

#### Changed

- `SEX-THR-006` (§5): the MUST moves from *Why* into the rule, with the same meaning.

### TODO.md

- Shortening the *Read when* lines of CODING, tested against `CODE-USE-009`.
- The preambles of the other domain guides still call *Deviate when* "justified exceptions".

## 2026-12-25 (workspace fixes from the integrity review)

Fixes found by the integrity review of the series #40–#50, each with a test that reproduces it.

### CODING_GUIDELINES.md [4.19.0]

#### Changed

- `CODE-PROV-008` (§13): tracked and untracked files get the same exclusions from the code patch (data, results,
  secrets, files above 1 MB), and sealing claims that the code can be restored only when the patch applies and
  nothing was left out; deposits leave the patches out unless asked.
- `CODE-PROV-007` (§13): a sealed run can be marked `key` later, without touching its files.
- `CODE-PROV-006` (§13): the replacement of a superseded run is an active run, or none; a copy in `ARCHIVE` is
  refused through the registry.
- `CODE-PROV-005` (§13): the `dev` run is scratch space, always overwritten and never cited.
- `CODE-NB-007` (§22): `RUN_ID` and `OVERWRITE` belong to the runner.
- `CODE-PROJ-008` (§2): each override starts with the identifier of the rule it replaces (or several, listed
  before the colon); later identifiers are references; a `rule:` of the `pipeline_deviations` block overrides too.

### HPC_GUIDELINES.md [1.11.0]

#### Changed

- `HPC-FLOW-002` (§2): a run is registered before its jobs are submitted, and jobs never write `RUNS.tsv`; a `key`
  run is promoted as it is marked (`--promote`), and `runs status` lists one not yet in `ARCHIVE`.

### recipes [0.23.0]

- `workspace`: `runs key`; `runs supersede --no-replacement`, refusing superseded replacements; `runs bundle
  --with-source`; reserved `RUN_ID` and `OVERWRITE`; no registry writes from a cluster job; patch exclusions for
  tracked files and an apply check at sealing that names why a patch cannot restore the code; patches capture
  any file name and a project in a subfolder of its repository (changes outside it listed as not copied), ignore
  the user's diff settings, measure deleted files at the commit, and no longer take `secretome`, `secreted` or
  `secretion` for secrets; a clean rerun removes the writer's earlier patch; deposits leave out only the recorded
  patches, not other files under `source/`; `project check` requires `routing/CORE.md` and
  `ROUTER.md`, warns on a missing `GLOSSARY.md`, and checks each section's number and title together, whether
  or not another section is missing.
- `setup_storage.sh`: on a local site, checks that `conda/` and `cache/` are ignored.

### tools

- `build_core.py`: only the leading identifiers of an *Overrides* entry are overridden (one, or several listed
  before the colon), with a warning for entries in the old format; a `rule:` of the `pipeline_deviations` block
  is still marked (other code blocks are not read), and an unindented continuation line stays part of its item; the size in each header measures
  the whole generated file.
- `README.md`: a MAJOR version may retire rules or change their meaning; identifiers are never reassigned.

## 2026-12-25 (upstream source review of 2026-12)

Carries over the content of #16 that the maintainer approved, onto the current guides.

### AGENTIC_GUIDELINES.md [1.10.0]

#### Added

- `AGT-PROP-003` (§1, proportionality): spare budget, compute or model allowance is never a reason for an extra
  review or checking layer; the stakes of the result decide.

#### Changed

- `AGT-USER-003` (§7): on computational work spanning sessions, decisions open with the goal, its deliverables and
  their real output; a choice explainable only through the project's own machinery is not put to the user.
- `AGT-BATCH-004` (§8): status reports open with the real output made since the last report and give the checking
  effort beside the production effort.
- `AGT-SESS-003` (§11): the handoff is updated at decisions, merges or pushes, job submissions or completions and
  the end of a session, not after every edit, and kept to a few thousand words.
- `AGT-INTENT-004` (§13): ask only what would change what gets built; process steps are the agent's calls; open
  questions until the why is known, then named choices with their trade-offs and a recommendation. MINOR: the rule's
  aim (one question at a time, open before closed) is kept.
- `AGT-INTENT-006` (§13): when the user has handed the how over, say which approach will be used instead of asking;
  approval of a design shown in a message counts as approval of the written design (`AGT-INTENT-009`).
- `AGT-INSTR-004` (§16): test scenarios of an instruction are kept out of the folders agents load instructions from.
- §0: superpowers reviewed at commit `22f0b46`.

#### Note

Upstream: shocklab/co-scientist-toolkit at `df6784a` and obra/superpowers at `22f0b46` (v7.0.2), as reviewed in #16.
Declined by the maintainer: `AGT-LOOP-007` (checking outgrowing the work), `AGT-LOOP-008` (a fresh reader before
large compute) and the `AGT-INTENT-002` and `AGT-INTENT-003` changes; the identifiers were never assigned. The
co-scientist checking route, approved in content, is a MAJOR change to §5 and §15 and waits in `TODO.md` for its own
round.

### MANUSCRIPT_GUIDELINES.md [1.5.0]

#### Added

- `MS-TRACE-006` (§2, traceability): MUST keep a provenance record (e.g. `paper/provenance.tsv`) for every number and
  fact that is not generated: a recomputing command, a file, a citation, or the reason a chosen setting is not a
  result. A script that checks the text against it at the printed precision is recommended.

#### Changed

- `MS-CITE-003` (§4, citations): a claim check runs once on a finished draft; after corrections only the changed
  claims are checked again.
- §0: the skill `paper-provenance` added to the sources.

### GLOSSARY.md [1.1.0]

- New entries *Real output* and *Provenance record (manuscript)*; *Handoff* and *Proportionality* follow
  `AGT-SESS-003` and `AGT-PROP-003`.

### references

- `SOURCE_REPOS.toml`: co-scientist-toolkit, superpowers and single-cell-best-practices reviewed up to 2026-12-02;
  paths for `paper-provenance`, `library-search` and superpowers' moved pressure scenarios.

## 2026-12-25 (glossary)

### GLOSSARY.md [1.0.0]

- New `guidelines/GLOSSARY.md`: 136 plain entries for the technical terms of the guides, grouped by topic (reading
  the guides, project documents, agents and sessions, version control, code, tests, data, notebooks and runs,
  clusters, pipelines and manuscripts), each with the rules that govern it. Copied with the guides.

### CODING_GUIDELINES.md [4.18.0]

- `CODE-PROJ-013`: the glossary is copied with the guides; the `AGENTS.md` template points to it.

### tools

- `check_guides.py` checks the glossary's version line, rule identifiers, cross-references and links.

## 2026-12-25 (collaboration and publication)

### CODING_GUIDELINES.md [4.17.0]

- `CODE-PROJ-013`: `CONTRIBUTING.md` and a contact for shared or public repositories; one inventory of pending work
  declared in `PROJECT_CONTEXT.md`, in the repository by default or external when the user keeps one.
- `CODE-NB-003`: figures and tables are named by content, never by manuscript position.
- `CODE-CONF-006`: the help shows an invocation and typical parameter values.
- `CODE-DOC-008`: behaviour is switched with a parameter or a branch, not by commenting lines.

### MANUSCRIPT_GUIDELINES.md [1.4.0]

- New `MS-TRACE-007`: source data of figures and supplementary tables as open, machine-readable files with their
  dictionary; a manifest maps content names to editorial numbers. `MS-TRACE-006` stays free for the provenance rule
  of #16.
- `MS-TRACE-001`: outputs are named by content, not by position in the manuscript.

## 2026-12-25 (data preparation, dictionaries and dependency checks)

### CODING_GUIDELINES.md [4.16.0]

- New `CODE-DATA-010`: non-destructive preparation (open formats, sentinels to null, codes to labels) apart from
  analytical filtering, which uses flags, masks or exclusion tables.
- New `CODE-DATA-011`: a reusable table carries `<table>_schema.yaml` next to it, with unit, key and the meaning,
  unit, values and missing-value coding of each column.
- New `CODE-DATA-012`: prefer tidy tables; matrices and wide metadata tables are exceptions.
- New `CODE-DEP-005`: check a library that shapes results on a small case with a known answer.
- New `CODE-PROV-010`: an unavoidable manual step leaves a machine-readable record.
- `CODE-DEPO-004`: dataset README and table dictionaries in data deposits; `CODE-DEPO-006`: `CITATION.cff` lists the
  deposit DOIs.

## 2026-12-25 (recoverable run code and consistency of the stack)

### AGENTIC_GUIDELINES.md [1.9.0]

- `AGT-EXP-002`: notes, code and environment specifications of exploration have a copy off the working machine.
- `AGT-EXP-003`: an exploratory project starts with the documents of `CODE-PROJ-013`, which `project check` requires.

### CODING_GUIDELINES.md [4.15.0]

- New `CODE-PROV-008`: each writer records the commit and, with uncommitted changes, a patch that restores the code.
- New `CODE-PROV-009`: work written by people outside Git has a copy off the working machine (`Backup:`).
- `CODE-EXP-003`: how the run rules map onto a DVC project; `CODE-NB-014` points to it.
- `CODE-NB-011`: 000 to 009 are transversal, as the checker already treated them.

### recipes [0.22.0]

- `common/workspace/`: `source_state` writes `source/<writer>.patch`; `runs seal` and `runs status` warn about
  uncommitted code without a patch; `session` prints `Backup:`.
- `notebook_project/`: stages run their notebook with papermill and keep the executed copy and its HTML as outputs.

## 2026-12-24 (raw data verification and deposit manifests)

### CODING_GUIDELINES.md [4.14.0]

- `CODE-PROV-001`: `workspace data verify` checks the copy of record against a tracked `sha256sum` manifest
  (`config/raw_data.sha256` or `Raw data manifest:`) and that it is read-only.
- `CODE-DEPO-004`: `workspace runs bundle <run>` writes `deposits/<run>/MANIFEST.tsv` for a sealed run.

### recipes [0.21.0]

- `common/workspace/data.py`: `data verify [--write] [--dir]` and `runs bundle`; `open_run` records the outputs of
  each writer, and `runs seal` points to the bundle.

## 2026-12-24 (project check and session report)

### AGENTIC_GUIDELINES.md [1.8.0]

- `AGT-SESS-002`: `workspace session` prints the live state next to each handoff.

### CODING_GUIDELINES.md [4.13.0]

- `CODE-PROJ-008`: the adopted guides and their versions go in one line, `Adopted guides: <FILE> <version>, …`.
- `CODE-PROJ-016`: `workspace project check` checks it together with `CODE-PROJ-012`, `CODE-PROJ-013`,
  `CODE-VCS-005`, `CODE-REPRO-004`, `CODE-LIC-002`, `CODE-CONF-002`, `CODE-PROV-002` and `CODE-PIPE-004`.
- `CODE-PIPE-005`: `--online` evaluates the typed return conditions on GitHub.

### HPC_GUIDELINES.md [1.10.0]

- `HPC-STOR-004`: `workspace project check` checks the role links on a cluster site.
- `HPC-AGENT-004`: the site profile names its quota command in `PROJECT_QUOTA_CMD` (`getquota` on Hyperion).

### recipes [0.20.0]

- `common/workspace/project.py` (`project check [--online]`) and `common/workspace/session.py` (`session`);
  `hpc/sites/hyperion.env` exports `PROJECT_QUOTA_CMD`. Replaces the planned `tools/check_deviations.py`.

## 2026-12-24 (complete run provenance)

### CODING_GUIDELINES.md [4.12.0]

- `CODE-PROV-003`: `open_run` and `runs execute` record package versions, input checksums and the parameters with
  the defaults of the `parameters` cell; new setting `Input checksum limit:` in `PROJECT_CONTEXT.md`.
- `CODE-EXT-003`: `run.call([...])` applies `CODE-EXT-001` to `CODE-EXT-004` and records each call in the run.

### HPC_GUIDELINES.md [1.9.0]

- `HPC-PROV-001`: the run's `provenance.json` is the manifest; Slurm job, node and image are recorded, and
  `runs seal` adds the `sacct` rows.
- `HPC-FLOW-002`, `HPC-ENV-003`: on a cluster site, runs outside `WORK` are refused and caches outside `WORK` are
  reported.

### recipes [0.19.0]

- `common/workspace/provenance.py`: environment, input checksums with a cache, Slurm job and image, `sacct`,
  cache and `WORK` checks, and `call` for external tools; `Run.call`, `open_run(inputs=...)` and
  `parameter_defaults`.
- `hpc/job.slurm` exports `PROJECT_IMAGE` and `PROJECT_IMAGE_SHA256`.

## 2026-12-24 (workspace tool as a package)

### AGENTIC_GUIDELINES.md [1.7.1]

- `AGT-EXP-002`: points to `recipes/common/workspace/`.

### CODING_GUIDELINES.md [4.11.1]

- `CODE-PROJ-009`, `CODE-EXP-001`, `CODE-PROV-003`: point to `recipes/common/workspace/`.

### recipes [0.18.1]

- `common/workspace.py` becomes the package `common/workspace/` (`core`, `research`, `notebooks`, `runs`, `cli`),
  one module per command group; the command line, `open_run` and every public name are unchanged.

## 2026-12-24 (optional DVC versioning)

### CODING_GUIDELINES.md [4.11.0]

- New `CODE-EXP-003`: DVC is optional and adopted per project when a persistent authorized remote exists; such a
  project uses stable output paths instead of run directories, never both. `CODE-PROV-007` points to it.

### HPC_GUIDELINES.md [1.8.0]

- `HPC-EXP-001`: with DVC, cache in `WORK` and the remote in separate persistent storage.

### recipes [0.18.0]

- `notebook_project/`: standalone three-notebook Git and DVC example with phase-local numbering, a README route
  generated by `common/workspace.py` and a clean clone exercise; excluded from the wheel.

## 2026-12-24 (exploratory work, maintained notebooks and analysis runs)

Merges the two proposals compared in the project's decision document (exploration in `_research/`, three-digit
notebook positions, generated README route; decisions-log fields, relaxed-versus-kept table and audit tool), with
the decisions taken on each step.

### AGENTIC_GUIDELINES.md [1.7.0]

- `AGT-EXP-001` (core): classify each task before writing files, with a table of destinations (maintained tree,
  `_research/YYYYMMDD_<question>/`, `_sandbox/YYYYMMDD_<name>/` for trial environments); always ask when the
  destination or notebook versus script is uncertain; defer the step in unattended work.
- `AGT-EXP-002`: what exploration relaxes and what it always keeps; mandatory `notes.md`; folders inside a question
  on proposal; trial environments keep their specification, built environments may be deleted.
- `AGT-EXP-003`: starting structure by project type (new, branch of a long project, exploratory idea).
- `AGT-INTENT-010`: drafts retained under `AGT-EXP-001`; adoption through `CODE-EXP-002`.

### CODING_GUIDELINES.md [4.10.0]

- `CODE-EXP-001` (core): the maintained analysis runs with every exploratory root absent; `workspace research check`.
- `CODE-EXP-002`: adopt only the steps needed to reproduce a result, close the adoption, adopt trial environments by
  their specification.
- `CODE-PROJ-003`, `CODE-PROJ-009`: project type and credentials folder in the layout; two levels of decisions-log
  entry for explorations, commit of `src/` only with `reproducible_from_src`.
- `CODE-PROV-003`, `CODE-PROV-005`, `CODE-PROV-006`; new `CODE-PROV-007`: run and file names, `open_run`; open runs
  overwritable, sealed runs never; run life cycle (open, sealed, key, superseded) in `RUNS.tsv` at the repository
  root, closed tag list, read-only on sealing.
- `CODE-NB-001`, `CODE-NB-003`, `CODE-NB-007`, `CODE-NB-009`: reasoning visible in the notebook; figures in the run
  with a stable analysis ID; `parameters` cell tagged for papermill; executed copy as the run's HTML.
- New `CODE-NB-010` to `CODE-NB-014`: notebook versus script; three-digit reading positions (010 onwards, 001 to 009
  transversal, `NNN_topic/` past 20 notebooks, legacy names kept); README route from `dvc.yaml` or headers;
  anti-patterns at the final check; HTML of every notebook inside each run, heavy-notebook threshold.
- `CODE-VCS-005`, `CODE-CONF-007`: exploratory roots in `.gitignore`; one credentials folder outside repositories.

### HPC_GUIDELINES.md [1.7.0]

- `HPC-EXP-001`: one exploratory identifier across roles, `_research_work/` and `_sandbox_work/` links, purge
  warning always.
- `HPC-STOR-002`, `HPC-STOR-004`, `HPC-FLOW-002`: `WORK/_research/` and `WORK/_sandbox/`; their links; exploratory
  material never promoted as a run, `key` runs promoted when sealed.
- `HPC-PROV-002`: runs are named `YYYYMMDD_<descriptor>` as in `CODE-PROV-003`; the commit moves to the manifest.

### recipes [0.17.0]

- `common/workspace.py`: `research`, `notebooks` and `runs` commands and `open_run`, with tests; `workspace` extra.
- `hpc/setup_storage.sh`: creates `WORK/_research/` and `WORK/_sandbox/` and their links, and warns when they are not
  ignored by Git.

## 2026-12-18 (DECONVOLUTION 4.0.0, recipes 0.16.0: open-simplex unknown fraction, stability grid and semi-NMF baseline)

### DECONVOLUTION_GUIDELINES.md [4.0.0]

#### Added

- §1 (`DECON-EST-004`): defines the `Unknown` / unexplained fraction estimand, warns that it conflates missing cell
  types, snRNA-seq/bulk material mismatch (`DECON-REFR-005`), disease state shifts and scaling differences, and forbids
  interpreting raw `Unknown` as "% missing cells" without baseline-floor calibration and residual-gene inspection.
- §3 (`DECON-PREP-004`): retain unnormalized bulk raw counts alongside normalized matrices for count-level perturbation
  stability checks.
- §5 (`DECON-VAL-005`): stability and perturbation protocol separating LODO donor stability, algorithmic seed variance
  ($S \ge 10$) and library-size-preserving Gamma–Multinomial bulk count perturbation ($\tau = 0.10$ default,
  $\tau = 0.25$ stress test), factorial LODO × bulk-noise/seed grid, dual 95% empirical perturbation-interval scatter
  plots, and a `MUST NOT` rule against averaging noise-perturbed bulk replicates into final point predictions (Recipe:
  `recipes/deconvolution/stability.py`).
- §5 (`DECON-VAL-006`): separates estimator precision from target identifiability under incomplete references and notes
  `fitdrop` as an optional audit tool ([Jiang 2026]).
- §7 (`DECON-REP-007`): reporting requirements for stability parameters, perturbation intervals, residual-correlated
  genes and identifiability bounds.

#### Changed

- §1 (`DECON-EST-001`, `DECON-EST-002`): expanded the method contract table with simplex constraint (`open` vs.
  `closed`) and determinism columns, adding Rectangle ([Eder 2026]), Deconomix ([Mensching-Buhr 2026]), DICEPro
  ([Ba 2026]), DeconX ([Fan 2026]), BLEND ([Huang 2025]) and the 1-component semi-supervised NMF baseline.
- §4 (`DECON-METH-001`, `DECON-METH-002`, `DECON-METH-003`, `DECON-METH-005`): MAJOR change prioritizing open-simplex
  (unknown-aware) methods with Rectangle as primary default, deprioritizing closed-simplex methods to sensitivity
  contrasts (`BLEND` / `Bisque` / `hspe`), and pairing NNLS with a 1-component semi-supervised NMF baseline; added
  `omnideconv` ([Dietrich 2026]).
- §2 (`DECON-REFR-002`, `DECON-REFR-003`, `DECON-REFR-005`, `DECON-REFR-006`), §5 (`DECON-VAL-001`, `DECON-VAL-003`,
  `DECON-VAL-004`), §6 (`DECON-DOWN-001`, `DECON-DOWN-002`), §7 (`DECON-REP-002`–`006`) and §9: integrated complete
  versus LOCTO `Unknown` calibration, residual diagnostics ([Ivich 2025]), compositional handling of `Unknown` in
  downstream DE/DA, and updated implementation table.

### Recipes [0.16.0]

#### Added

- `deconvolution/stability.py` (`DECON-METH-002`, `DECON-VAL-005`): `nnls_deconvolve`,
  `semi_supervised_nmf_baseline` (1-component open-simplex baseline via alternating NNLS),
  `perturb_bulk_counts_fixed_libsize` and `perturb_bulk_tpm_fixed_sum` (Gamma–Multinomial library-size-preserving
  perturbation), `leave_one_donor_out_splits`, `evaluate_stability_grid` (factorial and cross modes enforcing
  unperturbed final predictions), and `plot_dual_interval_scatter`.
- `recipes/tests/test_deconvolution_stability.py` (7 tests) covering baselines, LOCTO recovery, exact library-size
  invariance, CV/TV calibration, unperturbed final-prediction enforcement and dual-interval plotting.
- `recipes/README.md`: updated `DECONVOLUTION` row from `planned` to `implemented`.

## 2026-12-17 (STATISTICS 3.3.0, RNASEQ_BULK 4.2.0: genomic inflation diagnostic; hidden factors associated with the condition)

### STATISTICS_GUIDELINES.md [3.3.0]

#### Added

- §7 (`STAT-MT-010`): genomic inflation λ as a descriptive diagnostic of a family of tests, with its definition for
  one-degree-of-freedom tests, the causes it cannot separate, the role of the global null, and a rule against
  rescaling by default. References [Devlin 1999], [Yang 2011], [van Iterson 2017].

### RNASEQ_BULK_GUIDELINES.md [4.2.0]

#### Added

- §7 (`BULK-HF-005`): checks when hidden factors are associated with the condition (direction of the nuisance
  process, composition, loadings, calibration with the reported engine, label-dependent factors re-estimated in every
  permutation), reporting with and without the factors, and a rule against dropping factors after looking at
  results.

#### Changed

- §7 (`BULK-HF-002`): the qSVA row of the method table names the composition risk.
- §8 (`BULK-DE-005`): when the global null fails, compare engines on the same design, genes and permutations before
  changing the model (reference [Liu 2015]).

## 2026-12-15 (RNASEQ_LONGREAD 1.0.1, recipes 0.15.0: long-read recipes)

### RNASEQ_LONGREAD_GUIDELINES.md [1.0.1]

#### Changed

- `LRRNA-REF-003`, `LRRNA-IQC-005`, `LRRNA-IQC-007`, `LRRNA-NOV-007`, `LRRNA-DRNA-001`: inline `Recipe:` links to
  `recipes/longread/`. PATCH: no rule changes what it requires.

### Recipes [0.15.0]

#### Added

- `longread/curation.py`:
  - `attrition_table` (`LRRNA-IQC-005`): models per curation step, structural category and exon class, with
    entries, exits and reclassifications in and out, so that each row balances against the previous step.
  - `expression_filter` and `threshold_sensitivity` (`LRRNA-IQC-007`): median CPM above a threshold (`robust`),
    recurrence in at least *k* samples of one group (`subgroup`) or neither (`below`); denominators and their source
    recorded; counts per status over several thresholds.
- `longread/polya.py` (`LRRNA-DRNA-001`, `LRRNA-DRNA-002`): `tails_from_sam` (the `pt:i` tag of primary alignments),
  `classify_reads` (used, failed, zero, ceiling; mitochondrial ceiling by contig), `summarize_tails` (density mode
  with R's `bw.nrd0` bandwidth, at least 100 reads, second-peak ratio, flag near the floor) and
  `check_dorado_version` (0.9.0 or later).
- `longread/catalogue.py` (`LRRNA-NOV-007`, `LRRNA-REF-003`): `read_gtf`, `compare_catalogues` (locus, junction,
  chain and chain with ends, reported separately; mono-exonic models by reciprocal overlap), `summarize_levels` and
  `compare_by_reference`.
- `tests/test_longread_recipes.py` (31 tests) on synthetic tables, reads and GTFs.
- `recipes/README.md`: rows for the three modules and the external steps of the long-read guide.

## 2026-12-15 (long-read pointers: CODING 4.9.1, RNASEQ_BULK 4.1.1, SCRNASEQ 6.1.3)

### CODING_GUIDELINES.md [4.9.1]

#### Changed

- PATCH: §26 lists `RNASEQ_LONGREAD_GUIDELINES.md` among the related guidelines.

### RNASEQ_BULK_GUIDELINES.md [4.1.1]

#### Changed

- PATCH: §0 names `RNASEQ_LONGREAD_GUIDELINES.md` as a companion for ONT or PacBio RNA reads and in the scope line;
  `BULK-QUANT-001` notes that long reads do not go through `nf-core/rnaseq`.

### SCRNASEQ_GUIDELINES.md [6.1.3]

#### Changed

- PATCH: §0 scope and `SC-QUANT-002` point long-read cells and nuclei to `RNASEQ_LONGREAD_GUIDELINES.md` §16.

### Other files

- `references/SOURCE_REPOS.toml`: IsoMatch, Isopedia, SALRR, RAPID, PSQAN and ORFannotate registered at the commits
  the long-read guide follows (README files integrated, code that holds the cited defaults on watch).

## 2026-12-15 (RNASEQ_LONGREAD 1.0.0: new guide; SCRNASEQ 6.1.2: citation key)

### RNASEQ_LONGREAD_GUIDELINES.md [1.0.0]

#### Added

- New guide for long-read RNA-seq of human and mouse, ONT first with PacBio where it differs: scope and activation,
  design and protocol, reference and annotation, raw signal and basecalling, read and sample QC, alignment, discovery
  and catalogue merging (IsoQuant, StringTie, IsoMatch), structural curation (SQANTI3), novelty and population
  context (Isopedia, IsoAtlas), quantification (oarfish, IsoQuant), DGE/DTE/DTU, molecular consequence, validation,
  poly(A) and modifications, targeted clinical splicing (RAPID), difficult loci and fusions, single cell, variants,
  reporting and implementation (106 rules, prefix `LRRNA`).
- Merged from two consensus drafts (one by Claude, one by Antigravity), each built from three agent proposals.
- `OMICS_REFERENCES.md` and `.bib`: section "Long-read RNA-seq" with 53 entries checked against PubMed (four against
  publisher or Sciety pages); `tools/rule_ids.py`: prefix `LRRNA` and its topics; `README.md`: new row (draft).

### SCRNASEQ_GUIDELINES.md [6.1.2]

#### Changed

- PATCH: `[Tang 2020]` renamed `[Tang 2020a]` (no change in content) because the long-read guide cites another Tang
  et al. (2020) as `[Tang 2020b]`.

## 2026-12-15 (STATISTICS 3.2.0, MICROBIAL_PROFILING 2.0.4: multiverse and specification curves)

### STATISTICS_GUIDELINES.md [3.2.0]

#### Added

- §1 (`STAT-DES-013`): when a choice is analysed under several alternatives (the multiverse that `STAT-DES-010` asks
  for when a choice was made after seeing the outcome, a specification curve, or many model variants run by an
  agent), the set holds only alternatives that estimate the same quantity validly, fixed with the plan.
  - Alternatives that change the estimand or bias it (a covariate affected by the condition, a collider, a filter
    that removes the effect) are analysed apart or dropped [Del Giudice & Gangestad 2021].
  - Every estimate is reported with its interval against the smallest effect of interest. The claim rests on the
    primary analysis or on a joint test over the set [Simonsohn 2020], never on the proportion of significant
    specifications.
  - Agreement among specifications on the same data is not replication.
  - Every variant run is recorded, including those an agent runs and does not report.
  - *Deviate when:* a declared exploratory multiverse [Steegen 2016].
  - *Examples:* two correct uses and two incorrect ones. Correct: a bulk RNA-seq set of filters and shrinkage
    estimators read against the smallest effect of interest; a scRNA-seq abundance curve with a joint test that
    permutes condition among donors. Incorrect: composition-adjusted and unadjusted estimates in one curve; an agent
    reporting the share of 48 variants that are significant, with an invalid test among them and discarded runs
    missing from the log.
- §1 *Read when* names analyses under several alternative choices; `STAT-DES-010` points to the new rule.
- MINOR: a new rule; overrides still apply.

#### Note

Prompted by a post by Rosana Ferrero (LinkedIn, December 2026) on the limits of specification curve and multiverse
analyses when AI makes running many variants cheap. The rule rests on the three peer-reviewed sources cited. The
post's attributions to Lakens and Mayo were not checked against primary sources and are not cited; the points they
support (variants are not a joint test; correlated agreement is not independent evidence) are stated without them.

### MICROBIAL_PROFILING_GUIDELINES.md [2.0.4]

#### Changed

- `MPROF-STAT-005`: the agreement of the robustness methods in sign and significance describes robustness to the
  method; it does not add evidence, and the claim rests on the primary method (`STAT-DES-013`). PATCH: it states how
  to read what the rule already reports.

### Repository

#### Added

- `references/STATISTICS_REFERENCES.md` and `.bib`: Steegen 2016, Simonsohn 2020, Del Giudice & Gangestad 2021
  (§B). Crossref was not reachable from the session that added them; the bibliographic data come from the
  publishers' and indexing pages and should be checked against Crossref.

## 2026-12-07 (STATISTICS 3.1.0: Anderson–Darling default for EDF/CDF tests and tail-sensitive Q–Q bands)

### STATISTICS_GUIDELINES.md [3.1.0]

#### Added

- §3.3 (`STAT-MOD-012`) and §13: set Anderson–Darling as the default full-distribution (EDF/CDF) test over
  Kolmogorov–Smirnov (with Cramér–von Mises when tail weighting is not wanted), noting `PermutationMethod` for
  `scipy.stats.anderson_ksamp` to avoid clipped p-values, composite-null goodness-of-fit requirements, and
  exclusions for normality pre-testing (`STAT-MOD-005`) and dependent observations (`STAT-HIER-001`).

#### Clarified

- §3.1 (`STAT-MOD-002`) and §3 `*Read when:*`: noted tail-sensitive simultaneous confidence bands
  (`[Aldor-Noiman 2013]`) for normal Q–Q plots over Kolmogorov–Smirnov bands.

### STATISTICS_REFERENCES.md

#### Added

- `[Scholz 1987]`, `[Engmann 2011]` and `[Aldor-Noiman 2013]` (with matching BibTeX entries in
  `STATISTICS_REFERENCES.bib`; CrossRef DOIs verified for `[Scholz 1987]` and `[Aldor-Noiman 2013]`).

## 2026-12-06 (Consistency audit, 2-level routing, ICM patterns, recipes 0.14.1)

### CODING_GUIDELINES.md [4.9.0]

#### Added

- §2: promoted the four un-identified MUST/MUST NOT documentation requirements to stable rules (`CODE-PROJ-013`,
  `CODE-PROJ-015`, `CODE-PROJ-016`, `CODE-PROJ-017`), added `guidelines/AGENTIC_GUIDELINES.md` to the mandatory
  project documentation set (`CODE-PROJ-013`), and added an optional (`MAY`) stage-folder `CONTEXT.md` pattern for
  multi-stage analyses with checkpoints (`CODE-PROJ-014`).
- §0 (`CODE-USE-009`) and §2 (`AGENTS.md` template): documented two-level routing (`ROUTER.md` →
  `<GUIDE>.router.md` with line ranges, token counts and `###` subsection indices for sections above ~1,500 tokens),
  rationale-stripped `CORE.md`, the cold walk test, an explicit `Do NOT load by default` block, and one-line entry
  pointers for other agents (`CLAUDE.md`, `GEMINI.md`).

#### Changed

- §0 (`CODE-USE-001`): copy `*_REFERENCES.md` by default and `*_REFERENCES.bib` only when writing a manuscript; copy
  companion guides cited by adopted rules; added `OMICS_REFERENCES.md` key note to the header.
- §3 (`CODE-LANG-001`, `CODE-LANG-002`): aligned default Python version to 3.12+ (matching recipes and tools) and
  moved `*Deviate when:*` in `CODE-LANG-002` onto its own sub-item.
- §11 (`CODE-NUM-013`): added `*Deviate when:*` covering precision rounding for cross-thread/CPU reproducibility
  (`CODE-REPRO-005`, `SC-CLUST-004`) and reduced-precision storage when full precision causes excessive disk cost.
- §24 (`CODE-VAL-002`, `CODE-VAL-003`): removed duplicate `*Read when:* always.` marks (already in `CORE.md` via
  `AGT-VER-006`). MINOR: new rules and widened/clarified scopes; existing overrides remain valid.

### AGENTIC_GUIDELINES.md [1.6.0]

#### Changed

- Header: listed all five RFC 2119 key words and added `STATISTICS_REFERENCES.md` (`†`) pointer.
- §0 and §1 (`AGT-PROP-001`): widened proportionality scope from `§2 to §6` to all procedures of the guide
  (`§2 to §16`).
- §12 (`AGT-LOOP-005`): linked `STAT-DES-009`, `STAT-DES-011` and `STAT-DES-012` (pilots decide feasibility, not
  power effect size).
- §17 (`AGT-REP-006`): removed duplicate listing of external logbooks in `AGENTS.md` so `AGENTS.md` stays pointer-only
  (`CODING_GUIDELINES.md` §2, `CODE-PROJ-015`).

### RNASEQ_BULK_GUIDELINES.md [4.1.0]

#### Changed

- §0: noted copying `SCRNASEQ_GUIDELINES.md` when modeling repeated samples per donor (`BULK-DES-001` → `SC-DES-005`).
- §8 (`BULK-DE-006`): reconciled fixed schema column `p_adjusted` with `STATISTICS_GUIDELINES.md` `STAT-MT-009`
  (record adjustment method in table metadata and name the procedure in reports or multi-method tables).

### SCRNASEQ_GUIDELINES.md [6.1.1]

#### Clarified

- §4 (`SC-QC-016`, `SC-QC-017`, `SC-QC-008`): reconciled `SC-QC-017` *Trade-off* with step 5 (keeping lower-tail
  removal while noting `SC-QC-015` audit when a minor real population is suspected), and listed `SC-QC-017` /
  `mixture_outlier_flags` in `SC-QC-016` step 2 and `SC-QC-008`.
- §10 (`SC-DE-008`): aligned wording to "binomially thinned" (matching `recipes/scrnaseq/depth_matching.py`).
- §16: reminded adopters to record `use_ambient_corrected_counts: true` (`SC-QC-012`) in `PROJECT_CONTEXT.md`.

### STATISTICS_GUIDELINES.md [3.0.1]

#### Clarified

- §2 (`STAT-EXPL-004`): moved `*Deviate when:*` onto its own sub-item so compact views do not truncate it.
- §7 (`STAT-MT-009`): reconciled fixed machine-schema columns (`BULK-DE-006`) via `*Deviate when:*`.

### MANUSCRIPT_GUIDELINES.md [1.3.1]

#### Clarified

- Header: listed all five RFC 2119 key words and added `OMICS_REFERENCES.md` / `STATISTICS_REFERENCES.md` key notes.
- §2 (`MS-TRACE-003`): deduplicated against `CODE-PROV-006` and restored its `*Deviate when:*` opt-in clause.

### SAMPLE_IDENTITY_GUIDELINES.md [4.0.1]

#### Clarified

- §3 (`ID-DUP-002`): split combined `*Trade-off / Deviate when:*` into standard `*Trade-off:*` and `*Deviate when:*`
  sub-items so compact views capture the clause.

### SEX_INFERENCE_GUIDELINES.md [3.0.2]

#### Clarified

- §2 (`SEX-MARK-001`): relabelled the prohibition on other X-linked genes from `*Deviate when:*` to `*Note:*`.
- §5 (`SEX-THR-001`): split combined `*Trade-off / Deviate when:*` into standard `*Trade-off:*` and `*Deviate when:*`
  sub-items.

### HPC_GUIDELINES.md [1.6.1]

#### Clarified

- Header: listed all five RFC 2119 key words and added `OMICS_REFERENCES.md` pointer.
- §2 (`HPC-FLOW-002`): aligned promotion manifest description with `recipes/hpc/promote.sh` (`MANIFEST.sha256` and
  `PROMOTION.yaml`; job IDs live in the run manifest of `HPC-PROV-001`).
- `hpc_sites/DIPC_HYPERION.md`: put `WORK/cache/apptainer` first in §6 to agree with §7 and `HPC-ENV-003`.

### MICROBIAL_PROFILING_GUIDELINES.md [2.0.3]

#### Clarified

- §2 (`MPROF-PROT-008`): merged duplicate consecutive `*Why:*` bullets.
- §3, §9, §11: added inline `Recipe:` links to `recipes/microbial/simulation.py` (`MPROF-CTRL-003`, `MPROF-CTRL-004`)
  and `recipes/microbial/validation.py` (`MPROF-CONS-006`, `MPROF-VAL-001`).
- §12 (`MPROF-STAT-010`): clarified scope of ConQuR/MMUPHin relative to `META_ANALYSIS_GUIDELINES.md` §9.
- §15: marked pre-guide departures in the ALS worked example explicitly.

### Recipes [0.14.1]

#### Fixed

- `microbial/counts.py` and `microbial/qc.py`: replaced `np.allclose` with exact integer, finiteness and `int64`
  range checks; `qc.py` now rejects duplicate `(sample, step)` / `(sample, profiler)` rows and unmatched profiler
  samples.
- `microbial/detection.py`: `flag_scores` now validates `strategies` and keeps `flags`/`kept` as `pd.NA` when fewer
  than `min_strategies` ran in a sample (`MPROF-STD-003`); `apply_detection_limit` validates `nonhost_reads` and
  guards all-missing profilers.
- `microbial/simulation.py`: `spike_into_host` uses `strict=True` on host FASTQ pairs; `_records` checks
  `len(seq) == len(qual)` and opens files with explicit UTF-8 encoding.
- `microbial/contaminants.py` and `microbial/taxonomy.py`: `batch_screen` rejects missing `condition` values and
  avoids coercing NaN `v_condition` to `-1.0`; `taxonomy` CLI adds `--overwrite` and cleans `.partial` on error.
- `scrnaseq/pc_robustness.py` and `scrnaseq/clustering_stability.py`: accept and forward `knn` (`"approximate"` or
  `"tree"`, `SC-CLUST-004`); `scrnaseq/depth_matching.py` sets `matched.uns["X_content"]`; `bulk/deseq2.py` rejects
  negative `lfc_null`.
- `hpc/job.slurm`, `setup_storage.sh`, `stage.sh`, `promote.sh`: bind `${PROJECT_NODE}` in `apptainer exec` and add
  `set -E` + `ERR` traps (`CODE-LANG-004`).
- `pyproject.toml` and CI wheel smoke test: exclude `recipes.tests*` from wheel discovery and verify shipped `.tsv`
  data files.

### Tools and repository navigation

- `tools/build_core.py`: pure 2-level routing (`ROUTER.md` → `<GUIDE>.router.md`) with exact line ranges, token
  estimates and `###` subsection indices for sections ≥1,500 tokens; rationale-stripped `CORE.md` (~1.2k tok);
  fixed code-fence truncation in `overridden_ids`, multi-line override marker placement, multiple `*Deviate when:*` /
  `*Scope:*` clauses, and LF line endings on Windows.
- `tools/rule_ids.py`: added missing `DEPO` and `LIC` subtopics and fixed sticky subsection state.
- `tools/check_guides.py`: enabled citations on `CODING_GUIDELINES.md`, expanded `RECIPE` paths (`.tsv`, `.md`,
  directories), removed hardcoded `ROUTED` list, and added relative Markdown link and inline rule-ID checks.
- `tools/ci_scope.py` and `tools/check_versions.py`: added UTF-8 decoding for Git calls; `ci_scope.py` now tracks
  `RECIPES_REQUIRE_R` (`conftest.py`), `ast.Import`, test classes and module-level `pytestmark`.
- Added `tools/lookup_rule.py`, root `AGENTS.md` (with `CLAUDE.md`/`GEMINI.md` pointers), `PROJECT_CONTEXT.md`,
  `.rgignore`, and updated `templates/CODE_MAP.template.md`, `CODE_MAP.md`, `README.md` and `recipes/README.md`.

## 2026-12-04 (MICROBIAL_PROFILING 2.0.2, recipes 0.14.0: in silico controls)

### MICROBIAL_PROFILING_GUIDELINES.md [2.0.2]

#### Changed

- §16: the row of read simulation names `recipes/microbial/simulation.py` (with InSilicoSeq). PATCH: no rule changes
  what it requires.

### Recipes [0.14.0]

#### Added

- `microbial/simulation.py` (`MPROF-CTRL-003`, `MPROF-CTRL-004`): one library of `calibration.dilution_design`
  turned into an InSilicoSeq run.
  - `record_readcounts`: each taxon's reads split over its source records (transcripts, not whole genomes), with an
    optional rRNA share per taxon. The host reads go to host transcripts, or are left for spiking.
  - `write_readcount_file`, `iss_generate_command`, `iss_model_command` (error model from a BAM of the study's
    reads).
  - `run_tool`: checks the executable, logs the command and the tool version, and raises with the tail of stderr on
    failure or timeout (`CODE-EXT-001` to `CODE-EXT-004`).
  - `spike_into_host`: host pairs drawn by reservoir sampling from the study's host reads, written with the simulated
    pairs, mates kept in step.
  - `simulated_truth`: reads per taxon read back from the FASTQ names, so the truth of the scoring is what was
    simulated.
  - Host-only libraries are the negative control.
  - InSilicoSeq 2.0.1 behaviour checked on 2026-12-04 and written in the module: read counts include both mates; read
    names carry the record; the HiSeq model writes 126-base reads; a temporary VCF is left next to the output.
- `tests/test_microbial_simulation.py` (8 tests):
  - the split (totals, weights, rRNA share, refusals) and the read-count file;
  - commands as argument lists;
  - `run_tool` on a missing tool, a failure and a timeout;
  - spiking (draw, mates in step, too few host pairs, files out of step);
  - parsing of read names.
  - A run of InSilicoSeq that reproduces a positive and a host-only library of the design; skipped without `iss` on
    PATH, as in CI. Run locally with InSilicoSeq 2.0.1: passed.
- `recipes/README.md`: the in silico controls are implemented.

### Repository

#### Changed

- `TODO.md`: the microbial recipes are done; the item keeps the calibration of the validation thresholds and the
  InSilicoSeq test that CI skips.
- `pyproject.toml`, `README.md`: recipes 0.14.0.

## 2026-12-04 (MICROBIAL_PROFILING 2.0.1, recipes 0.13.0: read-level validation)

### MICROBIAL_PROFILING_GUIDELINES.md [2.0.1]

#### Changed

- §16: a row for read-level validation pooled across samples (`recipes/microbial/validation.py`, on external
  alignments and `samtools depth`). PATCH: no rule changes what it requires.

### Recipes [0.13.0]

#### Added

- `microbial/validation.py` (`MPROF-CONS-006`, `MPROF-VAL-001`). The extraction of the reads, the competitive alignment
  to the taxon's genomes, the host, vectors and related taxa, and `samtools` are external; the module docstring lists
  the commands.
  - `read_depth` and `pool_depth`: `samtools depth -a` tables summed over BAMs, all together or per group.
  - `competitive_assignment`: per candidate, the reads whose primary alignment falls on its own genomes, the host,
    vectors or other taxa, or that are ambiguous below a MAPQ, and the share on its own genomes.
  - `coverage_evidence`, per genome:
    - mean depth and breadth, against the breadth expected for that depth spread at random (`1 - exp(-depth)`);
    - share of the depth on regions shared with the host, vectors or other taxa (a BED; `mask_from_bed`);
    - share in the most covered window and Gini coefficient of window depths.
  - `validate_taxa`: `confirmed`, `not_confirmed` with the failed criteria, or `insufficient_reads`, on the genome with
    the most depth, with the thresholds recorded in the table. The defaults (50 reads, 80% on its own genomes, breadth
    ratio 0.5, masked share 0.5, window share 0.25) are placeholders: the guide gives no numbers, and they are
    calibrated on the in silico controls.
- `tests/test_microbial_validation.py` (8 tests):
  - parsing and pooling;
  - competitive categories, unknown contigs and origins rejected;
  - a genome covered throughout separated from a pile-up;
  - BED coordinates against 1-based depth;
  - confirmed, rejected for the right criteria, and too few reads;
  - reads on expressed genes spread over the genome passing.
- `recipes/README.md`: the row of read-level validation; the in silico controls stay external in their own row.

### Repository

#### Changed

- `TODO.md`: read-level validation done; the in silico controls remain, and the validation thresholds wait for them.
- `pyproject.toml`, `README.md`: recipes 0.13.0.

## 2026-12-04 (SCRNASEQ 6.1.0, recipes 0.12.0: mixture filter for bimodal captures)

### SCRNASEQ_GUIDELINES.md [6.1.0]

#### Changed

- `SC-QC-017`: a new step 3 decides which components are populations. A component whose weight is below a minimum
  (default 5%), or whose spread (geometric mean of its SDs) is more than twice that of the heaviest component, models
  outlying cells; its cells are measured against the nearest population component, and the outer tails are taken from
  the population components. The report says which components are populations (step 6). Steps renumbered (4 to 6).
  - *Why* (found while writing the recipe): the mixture can spend a component on the low-quality cells themselves,
    either light and tight on a cluster of them or broad over them and the cells of the valley. That component then
    becomes the lowest, no cell lies below its mean, and none is flagged. In simulated captures of glial and neuronal
    nuclei with 60 low-quality cells (a cluster or a continuous tail, with and without cells in the valley; 3 seeds
    each), none was flagged in any of the 12 cases. With the condition, 38 to 60 were flagged, and no cell of the two
    populations.
  - *Trade-off* added: a real population lighter than the minimum, or broader than twice the heaviest, is treated as
    outlying (check `SC-QC-015`); with a third population between the modes, recall can fall to 2 of 60. The minimum
    weight and the spread ratio join the project parameters.
  - Recipe pointer added.
  - MINOR: the rule gains a requirement; overrides of it still apply.
- §16: a row for the cell filters of bimodal captures (`SC-QC-017`): the recipe, scikit-learn, and SampleQC as the R
  alternative.

### Recipes [0.12.0]

#### Added

- `scrnaseq/qc.py`:
  - `mixture_outlier_flags` (`SC-QC-017`):
    - per capture, a full-covariance Gaussian mixture on (log1p total counts, log1p genes detected) with one to three
      components chosen by ICL = BIC + 2 × entropy;
    - populations by minimum weight and spread;
    - squared Mahalanobis distance to the own population component, flagged only in the outer tails:
      `qc_outlier_mixture` (lower tail, in `qc_fail`) and `qc_review_mixture_high` (upper tail, for the doublet
      review, not in `qc_fail`);
    - in each evaluated capture, the MAD count and gene flags of `mad_outlier_flags` are cleared, and `qc_outlier`,
      `qc_invalid` and `qc_fail` are recomputed;
    - captures with fewer than 100 finite cells are not evaluated and keep their MAD flags;
    - reports per capture: the selection (BIC, entropy and ICL per number of components) and the components (weight,
      means, spread ratio, population, cells flagged, $\chi^2$ quantile of $k$).
  - `plot_mixture_qc`: the per-capture histogram of log genes by component, with the flagged cells as rugs.
- `tests/test_scrnaseq_mixture_qc.py` (12 tests): bimodal captures with low-quality cells as a cluster or a tail,
  multiplets and cells in the valley; a light and a broad outlier component not taken as populations (without the
  condition, none flagged); the MAD rule missing the low-quality cells of a bimodal capture; ICL choosing one component
  where BIC splits a skewed mode; replacement of the MAD flags only in evaluated captures, other metrics kept;
  selected captures; non-finite values; reproducibility and report fields; invalid arguments; the figure.
- `recipes/README.md`: the row of `SC-QC-017`.

### Repository

#### Changed

- `TODO.md`: the `SC-QC-017` recipe is done; a new item asks to test the filter on real captures, calibrate the two
  parameters and consider a noise component for the case of three populations.
- `pyproject.toml`, `README.md`: recipes 0.12.0.

## 2026-12-04 (CODING 4.8.0, AGENTIC 1.5.0: reading in tiers)

### CODING_GUIDELINES.md [4.8.0]

#### Added

- `CODE-USE-009`: guides are written in the routing format (a *Read when* line per section, a headline of at most 25
  words per rule) and agents read the tiers generated from them rather than whole guides. Core marks: a section whose
  *Read when* line starts with `always`, or a rule whose first sub-item is `*Read when:* always.`. The project copies
  `tools/build_core.py` to `guidelines/build_core.py`, generates `guidelines/routing/` (core, router, compact views)
  and checks it with `--check`. Backstops: stages named in `AGENTS.md`, a fresh-context review (`AGT-REV-001`), and
  corrections to *Read when* lines when a section was missed (`AGT-INSTR-001`). *Deviate when:* the agent cannot read
  files before work, or the guides adopted are few and short.
- Core: §1 (priority order) and §25 (working process) whole, and `CODE-USE-003`, `CODE-USE-004`, `CODE-VAL-002`,
  `CODE-VAL-003`. Their *Read when* lines now start with `always` and keep the situations they listed.

#### Changed

- §2: `guidelines/routing/` joins the files every project contains. The `AGENTS.md` template points to
  `PROJECT_CONTEXT.md`, `guidelines/routing/CORE.md` and `ROUTER.md` instead of the guides whole, names the stages at
  which `AGENTIC_GUIDELINES.md` §5, §6 and §15 are read whatever the router selects, and falls back to reading the
  guides whole when `guidelines/routing/` is missing or stale.
- §0: the *Read when* line covers marking the core and generating the tiers.
- MINOR: a new rule; the template change adds requirements to the project set-up of §2, and overrides still apply.

#### Note

Motivation (`AGT-INSTR-008`): the *Note* of SCRNASEQ 5.6.0. Measured with `build_core.py` for a project that adopts
the coding, agentic, statistics and single-cell guides (characters / 4): core about 2,000 tokens and router about
4,100, read before work, against about 71,000 for the four guides whole; compact views about 13,400 in all, read on
demand. The choice of core rules was made by an AI agent from the rules that every task can meet (no fabrication,
confirmation before deleting, claims tied to observations, reading before concluding); it has not yet been tested on
real tasks (`TODO.md`).

### AGENTIC_GUIDELINES.md [1.5.0]

#### Added

- Core (`CODING_GUIDELINES.md` `CODE-USE-009`): §1 (proportionality) whole, and `AGT-EVID-001`, `AGT-EVID-007`,
  `AGT-VER-003`, `AGT-VER-006`. The *Read when* line of §1 now starts with `always`. MINOR, as for the routing
  format: no rule changes what it requires; the marks change when the rules are read.

### Repository

#### Changed

- `tools/build_core.py`: usage from its copied location `guidelines/build_core.py`.
- `README.md`, *Use in a project*: copy `tools/build_core.py`, generate the tiers and check them in pre-commit (new
  step 3); regenerate on update.
- `TODO.md`: the routing item is done; a new item asks to test the tiers on real tasks and to consider core marks in
  domain guides.

## 2026-12-04 (tools: reading tiers)

### Repository

#### Added

- `tools/build_core.py`: step 2 of the reading plan in tiers (SCRNASEQ 5.6.0, *Note*). From the guides in
  `guidelines/` and the *Overrides* of `PROJECT_CONTEXT.md` it writes to `guidelines/routing/`:
  - `CORE.md`, the rules loaded before any work: whole sections whose *Read when* line starts with `always`, and
    single rules whose first sub-item is `*Read when:* always.`;
  - `ROUTER.md`, per guide one line per other section with its *Read when* line;
  - `<GUIDE>.compact.md`, per section each rule's identifier, headline and *Deviate when*.

  Rules cited in *Overrides* are marked in all three, and a cited identifier that no adopted guide holds (retired,
  mistyped, or of a guide not adopted) is reported. `--check` writes nothing and fails when a generated file is
  missing, stale or no longer produced, for a pre-commit hook or CI in the project. Standard library only.
- Measured on the 13 guides of this repository (characters / 4): router about 10,300 tokens, compact views about
  23,800 in all (`CODING_GUIDELINES.md` about 6,000, `SCRNASEQ_GUIDELINES.md` about 2,700). A project that adopts
  four guides (coding, agentic, statistics, single-cell) reads a router of about 4,200 tokens.
- `tools/tests/test_build_core.py`: parsing, core marks of sections and rules (bullets and numbered steps; the core
  rules of one section under one heading), the three outputs, overrides and unknown identifiers, `--check`; on the
  real guides, every numbered section is parsed with its *Read when* line and the rules found are exactly the active
  identifiers of `RULE_IDS.tsv`.

#### Changed

- `TODO.md`: the `tools/build_core.py` item is done; the routing item now says how the core is marked (no section or
  rule is marked yet, so the generated core is empty until the rule of `CODING_GUIDELINES.md` §0 lands).
- `README.md`, `CODE_MAP.md`: the tool; `.gitignore`: `guidelines/routing/`, which is generated in projects, not
  here.

## 2026-12-04 (SCRNASEQ 6.0.1, SEX_INFERENCE 3.0.1)

### SCRNASEQ_GUIDELINES.md [6.0.1]

#### Changed

- Headlines that named a topic now state the requirement of the rule; the rest of each rule is unchanged except where
  noted. PATCH: no rule changes what it requires.
  - `SC-DATA-004` *Which layer each step reads* → *Read the input of each step from the layer this table assigns to
    it*.
  - `SC-DES-004` *Single-donor studies* → *From a single-donor study, draw only descriptive conclusions about that
    donor* (the sentence it opened).
  - `SC-DES-006` *Cells or nuclei* → *Prefer nuclei for frozen and hard-to-dissociate tissue (brain, spinal cord)*;
    the sentence that followed now reads "nuclei avoid dissociation artefacts", since the headline carries the rest.
    The default with the force of SHOULD and its *Deviate when* are unchanged.
  - `SC-CLUST-001` *Leiden* → *Cluster with Leiden on the neighbour graph*.
  - `SC-DE-002` *Pseudobulk procedure* → *Build pseudobulk samples and test them as bulk RNA-seq, in these steps*.

### SEX_INFERENCE_GUIDELINES.md [3.0.1]

#### Changed

- `SEX-THR-003`: headline *Categories* (one per sample) → *Assign each sample one call from these categories, with the
  action of its row*. PATCH: the table and its *Action* column are unchanged.

### Repository

#### Changed

- `RULE_IDS.tsv`: summaries of the six rules regenerated.
- `TODO.md`: the six headlines are done; the item now records the remaining short headlines found on 2026-12-04
  (177 with four words or fewer, 116 outside report checklists, the `PROJECT_CONTEXT.md` structure and ordered lists)
  for a later audit.

## 2026-12-04 (CODING 4.7.0)

### CODING_GUIDELINES.md [4.7.0]

#### Changed

- `CODE-USE-007`: the level of a version is decided by whether overrides written against the previous version still
  apply. MINOR now names what recent rounds already bumped as MINOR: a requirement added to a rule, and the scope of
  a rule narrowed or widened (e.g. `SC-QUANT-001` in SCRNASEQ 3.1.0). MAJOR is a rule removed, or what it requires
  reversed or replaced so that an override no longer describes a deviation from it. When the level does not follow
  plainly from the list, the changelog entry says why. The rule gained a headline that states the requirement, and a
  *Why*. MINOR: the rule gains a requirement (the reason in the changelog); overrides of it still apply.

### Repository

#### Changed

- `TODO.md`: the `CODE-USE-007` item is done and removed.

## 2026-12-03 (SCRNASEQ 6.0.0, STATISTICS 3.0.0, RNASEQ_BULK 4.0.0, SPATIAL 4.0.0, META_ANALYSIS 3.0.0, DECONVOLUTION 3.0.0, SEX_INFERENCE 3.0.0, SAMPLE_IDENTITY 4.0.0, MICROBIAL_PROFILING 2.0.0)

### SCRNASEQ_GUIDELINES.md [6.0.0]

#### Removed

- `SC-PC-006` (retired): moved into `SC-PC-003` as a sub-item; its text is kept. Overrides that cite `SC-PC-006` now
  point to `SC-PC-003`.
- `SC-PC-007` (retired): moved into `SC-PC-003` as a sub-item; its text is kept. Overrides that cite `SC-PC-007` now
  point to `SC-PC-003`.

### STATISTICS_GUIDELINES.md [3.0.0]

#### Removed

- `STAT-USE-001` (retired): moved into `STAT-USE-002` as a sub-item; its text is kept. Overrides that cite
  `STAT-USE-001` now point to `STAT-USE-002`.

### RNASEQ_BULK_GUIDELINES.md [4.0.0]

#### Removed

- `BULK-ENR-007` (retired): moved into `BULK-ENR-001` as a sub-item; its text is kept. Overrides that cite
  `BULK-ENR-007` now point to `BULK-ENR-001`.

### SPATIAL_GUIDELINES.md [4.0.0]

#### Removed

- `SP-QC-006` (retired): moved into `SP-QC-001` as a sub-item; its text is kept. Overrides that cite `SP-QC-006` now
  point to `SP-QC-001`.
- `SP-NBH-001` (retired): moved into `SP-NBH-002` as a sub-item; its text is kept. Overrides that cite `SP-NBH-001`
  now point to `SP-NBH-002`.
- `SP-NBH-004` (retired): moved into `SP-NBH-003` as a sub-item; its text is kept. Overrides that cite `SP-NBH-004`
  now point to `SP-NBH-003`.

### META_ANALYSIS_GUIDELINES.md [3.0.0]

#### Removed

- `META-SC-003` (retired): moved into `META-SC-001` as a sub-item; its text is kept. Overrides that cite `META-SC-003`
  now point to `META-SC-001`.

### DECONVOLUTION_GUIDELINES.md [3.0.0]

#### Removed

- `DECON-METH-004` (retired): moved into `DECON-METH-005` as a sub-item; its text is kept. Overrides that cite
  `DECON-METH-004` now point to `DECON-METH-005`.
- `DECON-EST-003` (retired): moved into `DECON-EST-001` as a sub-item; its text is kept. Overrides that cite
  `DECON-EST-003` now point to `DECON-EST-001`.

### SEX_INFERENCE_GUIDELINES.md [3.0.0]

#### Removed

- `SEX-MOUSE-003` (retired): moved into `SEX-MOUSE-001` as a sub-item; its text is kept. Overrides that cite
  `SEX-MOUSE-003` now point to `SEX-MOUSE-001`.

### SAMPLE_IDENTITY_GUIDELINES.md [4.0.0]

#### Removed

- `ID-ORDER-007` (retired): moved into `ID-ORDER-001` as a sub-item; its text is kept. Overrides that cite
  `ID-ORDER-007` now point to `ID-ORDER-001`.
- `ID-POOL-003` (retired): moved into `ID-POOL-001` as a sub-item; its text is kept. Overrides that cite `ID-POOL-003`
  now point to `ID-POOL-001`.
- `ID-MIX-003` (retired): moved into `ID-MIX-002` as a sub-item; its text is kept. Overrides that cite `ID-MIX-003`
  now point to `ID-MIX-002`.

### MICROBIAL_PROFILING_GUIDELINES.md [2.0.0]

#### Removed

- `MPROF-PROT-006` (retired): merged into `MPROF-PROT-008` as a sub-item; its text is kept. Overrides that cite
  `MPROF-PROT-006` now point to `MPROF-PROT-008`.
- `MPROF-CONT-005` (retired): moved into `MPROF-CONT-001` as a sub-item; its text is kept. Overrides that cite
  `MPROF-CONT-005` now point to `MPROF-CONT-001`.

### Repository

#### Changed

- `RULE_IDS.tsv`: 16 identifiers marked `retired`.
- `TODO.md`: items not audited in this round.

#### Note

MAJOR versions: these items were registered as rules but held the rationale, a note, evidence or a pointer for another
rule, or duplicated one (`CODE-USE-008`: every top-level item of a section with rules is a rule). Each was examined
against its section; 16 were moved, as *Why*, *Trade-off*, *Note* or evidence, into the rule they serve, and 12
flagged items were kept because they state a requirement of their own (`STAT-DES-008`, `STAT-USE-003`, `SP-SECT-002`,
`META-HET-002`, `META-EFF-003`, `DECON-SPAT-001`, `DECON-SPAT-002`, `SEX-LOY-002`, `SEX-LOY-003`, `ID-POOL-004`,
`ID-POOL-009`, and the top-level recipe pointers). Words removed: only the headlines added to these items by the
routing migration. Informational items whose bold headline predates the migration were not audited one by one
(`TODO.md`). Decisions drafted by an AI agent and checked: routing checker empty, identifiers equal to the original
minus the retired ones, no other word removed, *Read when* lines and headers unchanged.

## 2026-12-03 (DECONVOLUTION 2.1.0, HPC 1.6.0, SEX_INFERENCE 2.3.0, SAMPLE_IDENTITY 3.2.0, MANUSCRIPT 1.3.0, MICROBIAL_PROFILING 1.3.0)

### DECONVOLUTION_GUIDELINES.md [2.1.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 10 numbered sections, and
  every rule opens with a bold headline of at most 25 words (13 rules gained or shortened one). No rule changes what
  it requires.
- Short headline before the unchanged text, where the opening did not state the requirement: `DECON-METH-003`,
  `DECON-METH-004`, `DECON-METH-005`, `DECON-SPAT-001`, `DECON-SPAT-002`; elsewhere the existing opening words were
  set in bold or the closing `**` moved.
- Measured (characters / 4): full guide about 3,634 tokens; *Read when* lines about 492; rule headlines about 568.

### HPC_GUIDELINES.md [1.6.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 11 numbered sections, and
  every rule opens with a bold headline of at most 25 words (12 rules gained or shortened one). No rule changes what
  it requires.
- Measured (characters / 4): full guide about 6,540 tokens; *Read when* lines about 498; rule headlines about 980.

### SEX_INFERENCE_GUIDELINES.md [2.3.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 11 numbered sections, and
  every rule opens with a bold headline of at most 25 words (12 rules gained or shortened one). No rule changes what
  it requires.
- Short headline before the unchanged text, where the opening did not state the requirement: `SEX-LOY-002`,
  `SEX-LOY-003`, `SEX-SC-004`, `SEX-MOUSE-002`, `SEX-MOUSE-003`; elsewhere the existing opening words were set in bold
  or the closing `**` moved.
- Measured (characters / 4): full guide about 5,091 tokens; *Read when* lines about 465; rule headlines about 712.

### SAMPLE_IDENTITY_GUIDELINES.md [3.2.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 10 numbered sections, and
  every rule opens with a bold headline of at most 25 words (10 rules gained or shortened one). No rule changes what
  it requires.
- Short headline before the unchanged text, where the opening did not state the requirement: `ID-ORDER-007`,
  `ID-MIX-003`, `ID-POOL-003`, `ID-POOL-009`, `ID-POOL-004`; elsewhere the existing opening words were set in bold or
  the closing `**` moved.
- Measured (characters / 4): full guide about 4,856 tokens; *Read when* lines about 423; rule headlines about 621.

### MANUSCRIPT_GUIDELINES.md [1.3.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 9 numbered sections, and
  every rule opens with a bold headline of at most 25 words (4 rules gained or shortened one). No rule changes what it
  requires.
- Short headline before the unchanged text, where the opening did not state the requirement: `MS-REP-001`,
  `MS-REP-002`, `MS-REP-003`, `MS-REP-004`; elsewhere the existing opening words were set in bold or the closing `**`
  moved.
- Measured (characters / 4): full guide about 4,869 tokens; *Read when* lines about 417; rule headlines about 702.

### MICROBIAL_PROFILING_GUIDELINES.md [1.3.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 17 numbered sections, and
  every rule opens with a bold headline of at most 25 words (5 rules gained or shortened one). No rule changes what it
  requires.
- Short headline before the unchanged text, where the opening did not state the requirement: `MPROF-PROT-006`,
  `MPROF-CONT-005`; elsewhere the existing opening words were set in bold or the closing `**` moved.
- Existing headlines over 25 words shortened by moving the closing `**`: `MPROF-STD-003`, `MPROF-STAT-009`.
- Drafted on 1.1.0 and carried onto 1.2.0 by a three-way merge without conflicts; the *Read when* lines of §2, §4 and
  §6 also cover the rules added in 1.2.0 (read lengths and platforms, index swapping, host mitochondrial and rRNA
  reads, viral assignments, calibration on synthetic references).
- Measured (characters / 4): full guide about 14,179 tokens; *Read when* lines about 871; rule headlines about 2,046.

### Repository

#### Changed

- `tools/check_guides.py`: `DECONVOLUTION_GUIDELINES.md`, `HPC_GUIDELINES.md`, `SEX_INFERENCE_GUIDELINES.md`,
  `SAMPLE_IDENTITY_GUIDELINES.md`, `MANUSCRIPT_GUIDELINES.md`, `MICROBIAL_PROFILING_GUIDELINES.md` added to `ROUTED`.
- `RULE_IDS.tsv` regenerated: 49 summaries now carry the new headlines; no identifier or status changed.
- `TODO.md`: guides left to migrate.

#### Note

Headlines and *Read when* lines drafted by AI agents from the full text of each section, then checked: the checker of
`ROUTED`, the same sequence of rule identifiers, no word of the original with fewer occurrences, header, code blocks
and tables unchanged. Where a new bold pushed a line past 120 characters, the rule's continuation lines were rewrapped
(whitespace only).

## 2026-12-03 (STATISTICS 2.4.0, RNASEQ_BULK 3.6.0, SPATIAL 3.2.0, META_ANALYSIS 2.4.0)

### STATISTICS_GUIDELINES.md [2.4.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 15 numbered sections, and
  every rule opens with a bold headline of at most 25 words (24 rules gained or shortened one). No rule changes what
  it requires.
- Short headline before the unchanged text, where the opening did not state the requirement: `STAT-USE-001`,
  `STAT-USE-003`, `STAT-DES-008`, `STAT-HIER-002`, `STAT-REP-001`, `STAT-REP-002`, `STAT-REP-003`, `STAT-REP-004`,
  `STAT-REP-005`, `STAT-REP-006`, `STAT-REP-008`, `STAT-IMPL-002`; elsewhere the existing opening words were set in
  bold or the closing `**` moved.
- Measured (characters / 4): full guide about 11,492 tokens; *Read when* lines about 906; rule headlines about 1,825.

### RNASEQ_BULK_GUIDELINES.md [3.6.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 14 numbered sections, and
  every rule opens with a bold headline of at most 25 words (17 rules gained or shortened one). No rule changes what
  it requires.
- Short headline before the unchanged text, where the opening did not state the requirement: `BULK-DE-006`,
  `BULK-ENR-007`, `BULK-REP-001`, `BULK-REP-002`, `BULK-REP-003`, `BULK-REP-004`, `BULK-REP-005`; elsewhere the
  existing opening words were set in bold or the closing `**` moved.
- Existing headlines over 25 words shortened by moving the closing `**`: `BULK-QUANT-005`.
- Measured (characters / 4): full guide about 6,963 tokens; *Read when* lines about 788; rule headlines about 1,045.

### SPATIAL_GUIDELINES.md [3.2.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 14 numbered sections, and
  every rule opens with a bold headline of at most 25 words (30 rules gained or shortened one). No rule changes what
  it requires.
- Short headline before the unchanged text, where the opening did not state the requirement: `SP-DES-003`,
  `SP-QC-006`, `SP-SVG-001`, `SP-NBH-001`, `SP-NBH-004`, `SP-SECT-002`, `SP-REP-001`, `SP-REP-002`, `SP-REP-003`,
  `SP-REP-004`, `SP-REP-005`, `SP-REP-006`; elsewhere the existing opening words were set in bold or the closing `**`
  moved.
- Measured (characters / 4): full guide about 5,329 tokens; *Read when* lines about 638; rule headlines about 1,181.

### META_ANALYSIS_GUIDELINES.md [2.4.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 14 numbered sections, and
  every rule opens with a bold headline of at most 25 words (30 rules gained or shortened one). No rule changes what
  it requires.
- Short headline before the unchanged text, where the opening did not state the requirement: `META-HET-002`,
  `META-SC-003`, `META-OREP-004`; elsewhere the existing opening words were set in bold or the closing `**` moved.
- Measured (characters / 4): full guide about 5,056 tokens; *Read when* lines about 673; rule headlines about 1,153.

### Repository

#### Changed

- `tools/check_guides.py`: `STATISTICS_GUIDELINES.md`, `RNASEQ_BULK_GUIDELINES.md`, `SPATIAL_GUIDELINES.md`,
  `META_ANALYSIS_GUIDELINES.md` added to `ROUTED`.
- `RULE_IDS.tsv` regenerated: 190 summaries now carry the new headlines; no identifier or status changed.
- `TODO.md`: guides left to migrate.

#### Note

Headlines and *Read when* lines drafted by AI agents from the full text of each section, then checked: the checker of
`ROUTED`, the same sequence of rule identifiers, no word of the original with fewer occurrences, header, code blocks
and tables unchanged. Where a new bold pushed a line past 120 characters, the rule's continuation lines were rewrapped
(whitespace only).

## 2026-12-03 (MICROBIAL_PROFILING 1.2.0, recipes 0.11.0)

### MICROBIAL_PROFILING_GUIDELINES.md [1.2.0]

#### Added

- §6, *Calibration on synthetic references* (`MPROF-CAL-001` to `MPROF-CAL-008`): a synthetic panel with
  in-database taxa, out-of-database taxa and host and technical decoys; libraries simulated per read length with a
  dilution series and host-only libraries, the host background simulated from an assembly other than the host-removal
  reference; objective and false-positive ceiling fixed in advance (constraint on false-positive taxa per million host
  reads); grid over the tiers with ties resolved to the strictest setting; whole genera held out; end-to-end scoring
  of detection limit and consensus; a transfer check on real data without the condition; settings frozen in the
  database manifest and the analysis plan.
- `MPROF-PROT-007`: cohorts with several read lengths or platforms (Bracken and calibration per read length,
  platform modelled, trimming to the shortest length as a sensitivity analysis).
- `MPROF-PROT-008`: index design and lane recorded; index swapping on patterned flow cells [Costello 2018].
- `MPROF-HOST-007`: mitochondrial genome and rDNA in the host reference; host mitochondrial and rRNA reads in the QC
  table.
- `MPROF-HOST-008`: viral assignments checked against the host genome (endogenous retroviruses); vector reads in cell
  lines reported as vector.

#### Changed

- §0: the objective and false-positive ceiling of the calibration are questions for the user.
- `MPROF-CTRL-003`, `MPROF-PROF-004`: point to the calibration procedure.
- §15: calibration per read length in the worked example; §16: calibration recipe and read simulators.

### OMICS_REFERENCES.md

- Added [Costello 2018] (index swapping and unique dual indexes).

### recipes/ [0.11.0]

#### Added

- `microbial/calibration.py`: `split_panel` (whole genera to calibration or held-out sets), `dilution_design`
  (multinomial reads per taxon over a host background at a series of microbial fractions, with replicates and a
  seed), `ancestor_at_rank`, `truth_at_rank` (out-of-database taxa expected only when their genus is represented),
  `score_run` (precision, recall, F1, false-positive taxa per million host reads, false-read fraction, L1) and
  `select_setting` (best objective under a false-positive ceiling, ties to the strictest setting, no relaxation of the
  ceiling).
- 5 tests in `tests/test_microbial_recipes.py`.

### Tools

- `rule_ids.py`: subsection *Calibration on synthetic references* of the microbial guide has topic `CAL`.
## 2026-12-03 (CODING 4.6.0, AGENTIC 1.4.0)

### CODING_GUIDELINES.md [4.6.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 27 numbered sections, and
  the 142 rules without a bold headline of at most 25 words have one. No rule changes what it requires.
- Short headline before the unchanged text (the opening did not state the requirement): `CODE-LANG-006`,
  `CODE-NAME-004`, `CODE-REPRO-005`, `CODE-IFACE-003`; elsewhere the existing opening words were set in bold or the
  closing `**` moved.
- Measured (characters / 4): full guide about 22,214 tokens; *Read when* lines about 1,504; rule headlines about
  5,392.

### AGENTIC_GUIDELINES.md [1.4.0]

#### Added

- Routing format, as in `SCRNASEQ_GUIDELINES.md` 5.6.0: a *Read when* line opens each of the 18 numbered sections, and
  the 6 rules without a bold headline of at most 25 words have one. No rule changes what it requires.
- Short headline before the unchanged text (the opening did not state the requirement): `AGT-REP-001`, `AGT-REP-002`,
  `AGT-REP-003`, `AGT-REP-004`, `AGT-REP-005`, `AGT-REP-006`; elsewhere the existing opening words were set in bold or
  the closing `**` moved.
- Measured (characters / 4): full guide about 14,680 tokens; *Read when* lines about 1,077; rule headlines about
  2,210.

### Repository

#### Changed

- `tools/check_guides.py`: `CODING_GUIDELINES.md`, `AGENTIC_GUIDELINES.md` added to `ROUTED`.
- `RULE_IDS.tsv` regenerated: 125 summaries now carry the new headlines; no identifier or status changed.
- `TODO.md`: guides left to migrate.

#### Note

Headlines and *Read when* lines drafted by AI agents from the full text of each section, then checked: the checker of
`ROUTED`, the same sequence of rule identifiers, no word of the original with fewer occurrences, header, code blocks
and tables unchanged. Where a new bold pushed a line past 120 characters, the rule's continuation lines were rewrapped
(whitespace only).

## 2026-12-03 (SCRNASEQ 5.6.0)

### SCRNASEQ_GUIDELINES.md [5.6.0]

#### Added

- Routing format, first guide to adopt it: every numbered section (§0 to §16) opens with a *Read when* line that lists
  the situations that call for it (tasks, tools, symptoms), and the header says that these lines and the rule
  headlines are for deciding what to read, while the full section governs.
- A bold headline for the 40 rules that had none. Where the rule already stated its requirement first, the existing
  words were set in bold; otherwise a short headline precedes the unchanged text (`SC-DATA-005`, `SC-CLUST-004`,
  `SC-CLUST-005`, `SC-PC-006`). Recipe pointers carry the recipe path as headline; the items of §15 carry a label
  (*Quantification*, *Processing*, *Annotation*, *Downstream analyses*). No rule changes what it requires.

#### Changed

- `SC-QUANT-004`, `SC-CCC-002`, `SC-INT-006`, `SC-PC-007`: sentences reordered so that the requirement comes first;
  wording otherwise unchanged.
- `SC-QC-017`, `SC-DE-001`: a short headline before the original sentence, which keeps its MAY and MUST;
  `SC-DE-013`: the bold ends before "with donors as replicates". Headlines are at most 25 words.
- `SC-PC-006` and `SC-PC-007` held the *Why* and the *Trade-off* of `SC-PC-003` as top-level items, so the registry
  counted them as rules. They keep their identifiers and text, with headlines stating what they require (find what
  the added PCs carry when the clustering changes; the robustness thresholds are project defaults).

#### Note

Motivation (`AGT-INSTR-008`): the `AGENTS.md` template of `CODING_GUIDELINES.md` §2 has an agent read the coding and
agentic guides whole before any work, plus whole domain guides: about 50,000 to 72,000 tokens for a single-cell, bulk
or manuscript task (characters / 4), of which 28% is *Why*, *Trade-off* and notes. Repository context files did not
generally improve task success and raised inference cost by over 20% (Gloaguen et al., arXiv:2602.11988 v3); adherence
falls and favours earlier instructions as their number grows (IFScale, arXiv:2507.11538); one level of routing by
when-to-use descriptions is enough, and a second does not help (arXiv:2607.17598). The registry summary, a cut at 80
characters, said what a rule says rather than when it applies (`AGT-INSTR-005`). Measured on this version: the *Read
when* lines of the 17 sections cost about 700 tokens, the headlines of the 105 rules about 1,900, and the headlines
with *Deviate when* about 2,700, against about 21,500 for the full guide. Drafted by an AI agent, as the pilot of step
1 of a reading plan in tiers (core always loaded, router, section on demand); the other guides, the rule in
`CODING_GUIDELINES.md` and the generated core follow (`TODO.md`).

### Repository

#### Changed

- `tools/check_guides.py`: for the guides in `ROUTED` (now `SCRNASEQ_GUIDELINES.md`), every numbered section opens
  with a `*Read when:*` line and every rule opens with a bold headline of at most 25 words. On adoption it found
  three headlines over the limit (`SC-QC-017`, `SC-DE-001`, `SC-DE-013`). Tests in `tools/tests/test_check_guides.py`.
- `tools/rule_ids.py`: the registry summary is the rule's bold headline, read across a line break and cut at 160
  characters; rules without one keep the first 80 characters. `RULE_IDS.tsv` regenerated: 608 summaries changed in
  all guides; no identifier or status changed. Tests in `tools/tests/test_rule_ids.py`.
- `TODO.md`: migration of the remaining guides to the routing format and the steps after it.

## 2026-12-02 (MICROBIAL_PROFILING 1.1.0, recipes 0.10.0)

### MICROBIAL_PROFILING_GUIDELINES.md [1.1.0]

#### Added

- Recipe links in `MPROF-DB-004`, `MPROF-HOST-006`, `MPROF-PROF-006`, `MPROF-STD-003`, `MPROF-STD-005`,
  `MPROF-QC-003`, `MPROF-CONS-001`, `MPROF-CONS-005`, `MPROF-CONT-001` and `MPROF-CONT-004`; §16 lists tools and
  recipes per task.

### recipes/ [0.10.0]

#### Added

- `microbial/taxonomy.py`: `read_nodes`, `lineage`, `lca`, `is_descendant`, and `collapse_accessions` with a command
  line that streams an accession map sorted by accession and collapses accessions shared by several taxa to their
  LCA (unsorted input, unknown taxids and existing outputs refused).
- `microbial/krakenuniq.py`: report reader and unique k-mer filter with the thresholds of the tiers (strict 2000,
  balanced 1000, lenient 500).
- `microbial/counts.py`: three-state count table from long counts and a table of runs; removal of the host clade
  and unclassified reads; reads per million non-host.
- `microbial/qc.py`: host-removal QC table and its invariants (`QCInvariantError`).
- `microbial/detection.py`: knee of the rank-ordered abundance curve (Kneedle difference curve, offline) with a
  fixed-floor fallback; strategy-aware vote; flag score on CLR values.
- `microbial/contaminants.py` and `microbial/data/contaminant_genera.tsv` (93 genera: Table 1 of [Salter 2014] and
  *Cutibacterium* [Mollerup 2016]); batch-structured contaminant screen.
- `tests/test_microbial_recipes.py` (21 tests on synthetic data); package data for `recipes.microbial`.

## 2026-12-02 (MICROBIAL_PROFILING 1.0.0; CODING 4.5.0, RNASEQ_BULK 3.5.0, STATISTICS 2.3.1)

### MICROBIAL_PROFILING_GUIDELINES.md [1.0.0]

#### Added

- New guide (prefix `MPROF`) for taxonomic profiling of the non-host reads left over from host RNA-seq; explicitly
  not for metagenomics, metatranscriptomics of communities, amplicons, clinical diagnostics, single-cell or spatial
  data, or DNA leftovers (§0). Claim types and interpretation, including the cancer-microbiome retraction and the
  priors for blood and brain (§1); library protocols and what each lets into the library (§2); negative controls for
  new studies and substitutes for public data, in silico positive and host-only negative controls with an empirical
  error model, host background and dilution series (§3); host removal in several passes with the host genome inside
  every database and an invariant-checked QC table (§4); frozen, all-domain, contamination-screened databases with
  LCA collapse of protein accessions (§5); profilers from different strategies, parameter tiers (strict, balanced
  as default, lenient) with corrections to Table S4 of [Ascensión 2025], MetaPhlAn as an option (§6); taxpasta
  standardization and a three-state count table (§7); QC of profiles, confounder screen and a knee-based detection
  limit (§8); consensus by strategy, a compositional form of the flag score, genome evidence pooled across samples,
  sensitivity filters chosen by the user (§9); contaminant screening from batch structure and controls (§10);
  read-level validation of candidate taxa (§11); statistics: donor as unit, zeros kept, one primary DA method,
  no stacking of profilers, presence/absence for sparse taxa, PERMANOVA with dispersion test, nested
  cross-validation, exclusions by plan (§12); reporting (§13); compute (§14); worked example (§15).

#### Note

Evidence: literature searched in OpenAlex with citation-graph expansion (103 references added to
`OMICS_REFERENCES.md`); the user's workflow paper and repository (NanoNeuro/EV_taxprofiling); a review of twelve
analysis notebooks of a plasma EV study (local experience, cited in the rules as such); and the ALS reprocessing with
nf-core/createtaxdb 3.1.0 and nf-core/taxprofiler 2.0.1 (local experience). Recipes are planned for 1.1.0
(`TODO.md`). Drafted by Claude (Opus 5.5) in a Claude Science session, from a plan reviewed by the maintainer.

### CODING_GUIDELINES.md [4.5.0]

#### Changed

- `CODE-USE-008`: prefix `MPROF` added to the list of guide prefixes.
- §26 (related guidelines): lists `MICROBIAL_PROFILING_GUIDELINES.md`.

### RNASEQ_BULK_GUIDELINES.md [3.5.0]

#### Added

- §3: `BULK-RQC-005`, profiling of reads that do not align to the host follows `MICROBIAL_PROFILING_GUIDELINES.md`;
  keep the unaligned reads when it is planned. §0 lists the new guide among the related guides.

### STATISTICS_GUIDELINES.md [2.3.1]

#### Changed

- §3.2, data type to model, compositions: pointer to `MICROBIAL_PROFILING_GUIDELINES.md` §12 for microbial counts
  from host sequencing.

### OMICS_REFERENCES.md

- New section for `MICROBIAL_PROFILING_GUIDELINES.md` (103 entries, each note labelled with its kind of evidence);
  BibTeX in `OMICS_REFERENCES.bib`. [Poore 2020] is listed as retracted, with its retraction note [Poore 2024].

### Repository

#### Changed

- `tools/rule_ids.py`: prefix `MPROF` and its topics.
- `README.md`: contents table and scope.
- `references/SOURCE_REPOS.toml`: NanoNeuro/EV_taxprofiling (parameters of the profiler scripts).
- `TODO.md`: recipes for MICROBIAL_PROFILING 1.1.0; topics out of scope in 1.0.0.

## 2026-12-01 (DIPC announcement: login node limits)

### hpc_sites/DIPC_HYPERION.md

- §1: login nodes renamed to their current host names (`hyperion-login-01`, `hyperion-login-02`); per-account limits
  on login nodes lowered to 2 GB of memory and 2 cores (from 4 GB and 4 cores) on 2026-12-01; reboots close `tmux`
  and `screen` sessions but not Slurm jobs; interactive example `salloc -n 1 -c 4 --mem=8G -t 01:00:00`;
  long-running controllers as their own low-resource job, because a controller in `tmux` dies with the node and a
  Nextflow JVM with `-Xmx4g` no longer fits. Header records the date of the check.

#### Note

Source: email of the DIPC HPC team of 2026-12-01 (reboot of both login nodes to apply the limits). On that morning
one account had a Nextflow controller (13 days running, about 1.4 GB resident, `-Xmx4g`) and two watch processes on
`hyperion-login-01`, and a promotion loop on `hyperion-login-02`. Drafted by Claude (Opus 5.5) in a Claude
Science session.

## 2026-11-22 (AGENTIC 1.3.0)

### AGENTIC_GUIDELINES.md [1.3.0]

#### Added

- §11, sessions and handoffs: `AGT-SESS-007` to `AGT-SESS-009`, for projects whose instructions name a logbook kept
  outside the project (a record across projects of commitments, status and next steps). The logbook is updated in
  the same step as the event that changes it (a task starts, finishes, is blocked; a decision, priority or deadline
  is set; the next step changes), not at the end of the session; a session that cannot write to it leaves a handoff
  with a unique source identifier; every reply that closes a unit of work ends with a logbook line.
- §17: `AGT-REP-006`, where the logbook is, the project's identifier in it and how sessions write to it; named also
  in `AGENTS.md`.

#### Note

Motivating case (`AGT-INSTR-008`): the maintainer observed that agents told about his logbook (Bitácora) updated it
only when asked, because its instructions placed the update at the close of a session, which often never happens.
Drafted by Claude (Opus 5.5) in a Claude cloud session. The wording has not yet been tested against behaviour
(`AGT-INSTR-004`).

## 2026-11-20 (CODING 4.4.0)

### CODING_GUIDELINES.md [4.4.0]

#### Added

- §13, *Deposits to public archives*: `CODE-DEPO-001` to `CODE-DEPO-007`. The guide covered the inbound direction
  (`CODE-DL-001` to `009`, downloads from public archives) and said nothing about depositing the project's own
  artefacts. The new rules route each artefact to its archive of record, forbid depositing derived files as raw
  reads, require derived deposits to cite their source accessions, require a manifest per bundle, require checking
  the archive's limits before building it, link deposits and repository both ways, and state the re-entry point of
  each data deposit.
- `CODE-REPRO-006`: declare the re-entry points — for each stage a third party can resume from, the deposited
  artefact that corresponds to it, the first notebook or script that consumes it, and what cannot be reproduced from
  there. `CODE-PIPE-004` recorded a re-entry point for a pipeline deviation; nothing covered the analysis as a whole.
- §18, *Licensing*: `CODE-LIC-001` to `CODE-LIC-005`. Licence awareness in the guides was entirely inbound
  (`AGENTIC_GUIDELINES.md` §10, what an agent may read; `MANUSCRIPT_GUIDELINES.md` §3, literature that may not be
  redistributed) plus the `LICENSE` file required of published repositories. Nothing covered which licence the
  project emits, the obligations inherited from its dependencies, or relicensing third-party artefacts in a deposit.
  The default when obligations are unclear is the most restrictive well-known public licence present in the project;
  `CODE-LIC-002` states explicitly that the rule flags the situation and does not resolve the legal question.

#### Note

The deposit family is `CODE-DEPO-*`, not `CODE-DEP-*`: §18 already uses `CODE-DEP-001` to `004` for dependencies.


## 2026-11-17 (CODING 4.3.0, SCRNASEQ 5.5.0, recipes 0.9.0)

### CODING_GUIDELINES.md [4.3.0]

#### Added

- `CODE-REPRO-005`: discrete results (selections, rankings, neighbour sets, labels, removals) computed from
  floating-point values whose order of operations may change MUST be identical across thread counts and CPUs, made
  order-independent (exact algorithm without threaded reductions, rounding to a stated precision, explicit
  tie-breaking) or else run with a fixed, recorded thread count and CPU; tested at two thread counts. Closes the gap
  left by the floating-point tolerance of `CODE-REPRO-002`.

### SCRNASEQ_GUIDELINES.md [5.5.0]

#### Added

- `SC-CLUST-004`: clusterings that drive decisions on cells use exact k-NN with a tree algorithm on the rounded
  embedding, single-threaded, passed to scanpy as precomputed distances in its convention; approximate search and
  scanpy's BLAS brute force only for exploration. Evidence: on brain snRNA-seq captures both scanpy options changed
  the Leiden partition between 1 and 8 threads (ARI 0.72); the tree search was identical on three CPU models.
- `SC-CLUST-005`: decisions keyed by cluster label are stored with a SHA-256 fingerprint of the clustering and refused
  when it differs.

### recipes/ [0.9.0]

#### Changed

- Require Python >=3.12 and Scanpy >=1.12 for precomputed neighbour distances. Python 3.11 is no longer
  supported; existing 3.11 environments must be recreated with Python >=3.12.
- CI tests recipes on Python 3.12, 3.13 and 3.14, and builds and installs the wheel on Python 3.12.

#### Added

- `scrnaseq/_clustering`: `tree_knn_distances` (kd-tree on the embedding rounded to 1e-6, one thread,
  `n_neighbors - 1` neighbours, zero distances of duplicated cells kept as `ZERO_DISTANCE`), `labels_fingerprint`,
  and `leiden_labels(..., knn="tree")`; the default `knn="approximate"` keeps the behaviour of 0.8.0 for
  `clustering_stability` and `pc_robustness`.

## 2026-11-16 (CODING 4.2.0)

### CODING_GUIDELINES.md [4.2.0]

#### Added

- `CODE-PROJ-010` to `012`: a proportionate human reading guide, dependency/data-flow legends,
  verified navigation and common-change routes, synchronized with touched boundaries.
- `CODE-PRIN-006` to `008`: explicit reading paths, cohesive extraction and visible intermediate stages.
- `CODE-DOC-017`, `CODE-DEP-004`: module introductions, small examples and directional dependencies.
- `CODE-NB-006` to `009`: notebook narrative, editable parameters, discoverable package logic and honest
  fresh-kernel execution evidence before stripping outputs.
- `CODE-VAL-005`: a representative reading/change walkthrough in review and handoff.
- `CODE_MAP.md`: a concrete reading route and dependency map for this repository.
- `templates/CODE_MAP.template.md`: adaptable structure with an explicitly illustrative dependency diagram.
- `references/MAINTAINABILITY_REFERENCES.md`: consulted resources, scope, adaptations and access limits.

#### Clarified

- `CODE-USE-002`: the reading guide links to authoritative project facts in `PROJECT_CONTEXT.md`.
- README adoption instructions distinguish the adaptable template from verbatim guideline copies.

## 2026-11-06 (SCRNASEQ 5.4.0)

### SCRNASEQ_GUIDELINES.md [5.4.0]

#### Added

- `SC-QC-017`: when log total counts or log genes detected is bimodal within a capture (e.g. neuronal and glial nuclei
  in brain snRNA-seq), the count and gene thresholds of `SC-QC-003` MAY come from a per-capture Gaussian mixture on
  (log1p total counts, log1p genes detected): one to three components chosen by ICL rather than BIC, outliers beyond a
  Mahalanobis radius of $k$ SD from their own component and only in the outer tails (below the lowest component, above
  the highest), lower tail removed, upper tail flagged and reviewed with the doublets (`SC-QC-010`). Motivated by a
  re-analysis of public snRNA-seq of human cortex in which the median-and-MAD limits fell outside or inside the modes.

#### Changed

- `SC-QC-003`: *Trade-off* adds that MAD filters assume one population per capture and points to `SC-QC-017` for
  bimodal metrics.

### STATISTICS_REFERENCES.md

#### Added

- [Biernacki 2000] (integrated completed likelihood); metadata and BibTeX from Crossref (month written as the macro
  `Jul`); no abstract in Europe PMC, the note states the criterion as used and was not checked against the full text.

### OMICS_REFERENCES.md

#### Added

- [Macnair 2023] (SampleQC), [Subramanian 2022] (ddqc); DOIs verified against Crossref, BibTeX from Crossref, notes from
  the abstracts (Europe PMC).

## 2026-11-05 (external audit of c981ac89; recipes 0.8.0; CODING 4.1.0, AGENTIC 1.2.0, MANUSCRIPT 1.2.0, STATISTICS 2.3.0, SCRNASEQ 5.3.0, RNASEQ_BULK 3.4.0, SEX_INFERENCE 2.2.0, SAMPLE_IDENTITY 3.1.0, DECONVOLUTION 2.0.1, SPATIAL 3.1.0, META_ANALYSIS 2.3.0, HPC 1.5.0)

An external audit of commit `c981ac89` raised 99 tabulated observations (76 on the guides, 23 on the recipes and
tooling), plus the Hyperion site profile and two reference notes. Each
item was checked against the rule text or the code before it was adopted (`AGT-REV-004`, `AGT-REV-006`); the items
not adopted are listed at the end. The reproduced recipe failures have regression tests that fail on `c981ac89`.
New and changed reference notes state whether they rest on the full text or on the abstract.

### CODING_GUIDELINES.md [4.1.0]

#### Changed

- `CODE-PROV-001`: the copy of record of a raw input is read-only and MUST NOT be modified, overwritten or deleted; a
  replica (a copy staged on `WORK` or `NODE`, a cache) MAY be deleted once the copy of record has been verified to
  exist and to match its recorded checksum (`HPC-FLOW-001`, `HPC_GUIDELINES.md` §2). *Why* added.
- `CODE-DL-003`: a streamed head is a partial extract: validated record by record, recorded as a partial extract in the
  provenance file and never recorded as a checksum-verified file (`CODE-DL-001`).
- `CODE-PIPE-001`: *Why* no longer says that the outputs of a hand-built equivalent are not comparable; they match the
  pipeline's only if every tool, version, parameter and reference matches, which the project would have to show and a
  pinned release with tracked parameters fixes.
- `CODE-LANG-007`: the `conda-lock` lock file is the reproducible record; an export with `--no-builds` records package
  versions, not builds, and still lists platform-specific dependencies; the export is written to
  `environment.export.yml` (was `environment.lock.yml`, a name that suggested a lock file).

### AGENTIC_GUIDELINES.md [1.2.0]

#### Changed

- `AGT-DEL-003`: do not assume that a subagent sees the project's instructions; unless the harness documents what it
  inherits, the brief names the rules that apply.
- `AGT-USER-001`: scoped to questions about the work; a request phrased as a question ("can you fix X?") is a request
  from the user; a request relayed from a co-author or reviewer stays the user's to decide (`MS-RESP-001`).
- `AGT-USER-005`: the fix for the task at hand goes ahead; the generalised rule is confirmed before it is recorded
  beyond the task.
- `AGT-REV-004`: an unclear item blocks itself and the items that depend on it or touch the same code, data or text;
  clear independent items may proceed.
- `AGT-EVID-006`: a figure, or a table or equation the conversion may have garbled, is checked on the page image when a
  claim depends on it.
- `AGT-CLAIM-003`: the source of a regenerated number is the stored result file of the run (`CODE-PROV-003`), not a
  re-run of the analysis.
- `AGT-INTENT-005`: playback length scales with the part (about 200 to 300 words for a complex part, fewer for a simple
  one).
- `AGT-LOOP-006`: an attempt is a fix based on a hypothesis about the cause; automatic retries of a transient failure
  (`CODE-DL-002`, `CODE-DL-005`) are not attempts.
- `AGT-LOOP-002`: three or more framings of unchanged results are a signal to examine the evidence, the argument and
  the audience, not a diagnosis that the data are the bottleneck (consistent with `MS-RESP-004`).
- `AGT-INSTR-002`, `AGT-INSTR-003`: *Note* on the evidence (superpowers' wording tests: one model, one test harness,
  five samples per variant); the table is a set of heuristics to check against the failures observed.

### MANUSCRIPT_GUIDELINES.md [1.2.0]

#### Changed

- `MS-TRACE-001`: *Deviate when* for hand-drawn schematics and acquired images: keep the source file and record in the
  sidecar the source and, for an image, the acquisition and every processing step.
- `MS-RESP-004`: the reframing count is a prompt to examine the evidence, the argument and the audience, not a
  diagnosis that the bottleneck is the data or the question.

### STATISTICS_GUIDELINES.md [2.3.0]

#### Changed

- `STAT-MOD-006`: statistic, hypothesis and assumptions separated. Mann-Whitney $U$ estimates
  $\theta = P(X > Y) + \tfrac{1}{2}P(X = Y)$ but is a valid test of $\theta = 1/2$ only when the groups have the same
  distribution under the null (e.g. shift model); Brunner-Munzel (`scipy.stats.brunnermunzel`) when spread or shape may
  differ; Kruskal-Wallis and Friedman stated as tests of identical distributions; MUST NOT on medians kept. *Why* and
  *Note* (Brunner-Munzel is an approximation; group sizes) added [Fay 2010; Brunner 2000; Divine 2018]. §13 table:
  `scipy.stats.brunnermunzel`; the equal-medians wording of the `kruskal` docstring holds only under a shift model;
  `brunnermunzel` returns `nan` (`0.0` with `distribution="normal"`) for non-overlapping groups. Below about 10 per
  group, the permuted Brunner-Munzel test, as the SciPy documentation recommends.
- `STAT-RES-003`: $(b+1)/(m+1)$ scoped to $m$ random permutations; with complete enumeration the exact p-value is $b/M$,
  the observed arrangement counted among the $M$. Both two-sided conventions (doubling the smaller one-sided p,
  comparing $|T|$) give valid tests under exchangeability; $|T|$ matches a two-sided alternative only when the null
  of $T$ is centred at 0 and roughly symmetric, so the recipe doubles; state the convention used. Replaces "comparing
  absolute values is valid only for statistics centred at 0 under the null". §13 table: `permutation_test` enumerates
  when `n_resamples` reaches the number of distinct permutations.
- `STAT-RES-004`: smallest attainable p-value $1/(m+1)$ one-sided and $2/(m+1)$ for the doubled two-sided p ($1/M$ and
  $2/M$ with complete enumeration).
- `STAT-RES-005`: units MUST be resampled; a two-stage bootstrap MAY additionally resample measurements within each
  resampled unit; resampling only the measurements is what is prohibited. *Trade-off*: resampling both levels with
  replacement counts the within-unit variation twice and tends to give conservative intervals; units alone is the
  default.
- `STAT-RES-008`: "so the estimates are upper bounds" replaced: recall and precision against the held-out reference
  measure agreement with an imperfect reference, not true power or precision (recall tends to be optimistic,
  precision pessimistic, neither a guaranteed bound).
- `STAT-DES-002`: observational studies: the unit is the unit of sampling and inference (the smallest entity sampled
  independently, e.g. a donor); repeated samples of one donor are dependent. Glossary entry *Experimental unit*
  aligned.
- `STAT-EXPL-005`: the prohibition covers choosing a transformation or deleting data after looking at the results (to
  pass a normality test or reach significance); a transformation chosen in advance for the estimand and data type is
  part of the model; *Why* added (`STAT-DES-010`).
- `STAT-MT-002`: *Trade-off* gives the FDR level as an average; one list can contain more.
- `STAT-MT-009`: name the column after the procedure; a Storey q-value and the BH-adjusted p of the same p-values are
  different numbers [Storey 2003].
- `STAT-EFF-005`: values near the point estimate, not the centre (intervals can be asymmetric).
- `STAT-USE-002`: installation follows `CODE-USE-001` (this file into `guidelines/`, the reference files into
  `guidelines/references/`) instead of "into the project root".
- `STAT-USE-003`, `STAT-REP-007`: `FIGURE_GUIDELINES.md` marked as planned.

### SCRNASEQ_GUIDELINES.md [5.3.0]

#### Changed

- `SC-DATA-004`: pseudobulk row extended to depth matching and empirical power (`counts_ambient_corrected` if it
  exists, else `counts`); recipes resolve the layer with one function, `layer=None` in normalization and pseudobulk
  recipes meaning the table's row; a non-integer corrected layer MUST NOT be rounded silently for count-based DE
  (explicit rounding recorded in `PROJECT_CONTEXT.md`, e.g. SoupX `adjustCounts(roundToInt = TRUE)` with its seed, or
  `layer="counts"`); *Recipe* line (`recipes/scrnaseq/layers.py`, `input_layer`).
- `SC-DE-001`, `SC-DES-004`: the prohibition is on tests that treat cells as independent replicates; mixed models
  with the donor (and the sample) as random effects remain allowed.
- `SC-DE-002`: the example aggregates the layer that `SC-DATA-004` selects (`input_layer(adata, "pseudobulk")`), not
  `layer="counts"`.
- `SC-DE-010`: the DE list is incomplete, enriched for large effects and highly expressed genes, and contains false
  discoveries at the controlled rate (was "a lower bound of the true changes"); genes for validation from the most
  significant, claims about single genes need family-wise control.
- `SC-DE-011`: `median` MUST NOT be the input of count-based DE tools (was "used for DE"); "No benchmark supports it"
  removed.
- `SC-DE-014`: zero-inflated mixtures (read counts without UMIs) distinguished from hurdle models, which separate
  detection from level and, fitted to cells, need the donor as a random effect; the pseudobulk workflow of
  `SC-DE-012` stays the default for differential detection; Poisson or negative binomial remains the default for UMI
  counts; cites [Finak 2015] (MAST).
- `SC-QC-003`: MADs on logit(clip(f, ε, 1 − ε)), after checking that f lies in [0, 1] (was logit(f + ε)); ε = 10⁻⁴ in
  the recipe.
- `SC-QC-016`, §16: the first pass removes no cells (not only doublets): samplesheet values that disable each cell
  filter at commit `0048567` (and the pipeline parameters `sample_n`, `sample_fraction` unset), the filters that cannot
  be disabled there, and a per-capture check that every barcode leaving cell calling reaches the first-pass object.
- `SC-QC-014`: *Deviate when* requires roughly equal donor proportions; same-donor doublet share under random pairing is
  the sum of squared donor fractions.
- `SC-PC-002`: when the full singular-value spectrum cannot be computed, the elbow alone, recording that Gavish–Donoho
  was not evaluated; `SC-PC-008` records the criteria evaluated.
- `SC-PC-004`: embeddings not ordered by variance (scVI latent space) vary the number of latent dimensions by
  refitting, not by truncation. `SC-PC-006`: a clustering that changes with one or two more PCs may depend on noise or
  on a weak signal (e.g. a rare population); check which.
- `SC-QUANT-002`: full-length isoforms are not quantified from 3' tag data; poly(A)-site usage (APA) can be studied
  with dedicated methods [Wu 2020; Bi 2026].
- `SC-QC-001`: *Why* and *Trade-off* cite a seven-tool decontamination benchmark with no single best tool [Nie 2026].
- `SC-DES-007` (*Trade-off*), `SC-DE-008`, `SC-DE-009`, `SC-DE-010` (*Note*): scope of [Crampton 2026†] (sex
  differences, three brain cell types, one cohort of 1,494 donors).
- `SC-DES-007` (*Trade-off*): recall and precision of the benchmark are read as `STATISTICS_GUIDELINES.md`
  `STAT-RES-008` describes (neither is a guaranteed bound).

### RNASEQ_BULK_GUIDELINES.md [3.4.0]

#### Changed

- `BULK-DES-001`: samples that share a donor (tissues, time points, aliquots, pools containing the same donor) are
  dependent; the donor is modelled (`STAT-DES-002`) with the designs of `SC-DES-005`.
- `BULK-HF-002`: *Note* separating PCA of expression from residual principal components with the design protected
  (`recipes/bulk/hidden_factors.py`), which are exploratory and not a substitute for qSVA, SVA or RUV.
- `BULK-HF-004`: MUST NOT kept; batch is modelled as a covariate on the original counts. *Why* from [Nygaard 2015†];
  [Zhang 2020†] now cited for what it proposes (adjusted counts for DE software, with its simulation results and the
  authors' qualifiers) instead of as support for the prohibition.

### SEX_INFERENCE_GUIDELINES.md [2.2.0]

#### Changed

- `SEX-MARK-003`: pairs with X + Y = 0 are left out of the median; the project states a minimum number of informative
  pairs, below which the sample is `LOW_SIGNAL`; "most sensitive signal" and "without a cohort-level threshold"
  replaced by statements consistent with `SEX-THR-002`, `SEX-THR-004` and `SEX-THR-006`.
- `SEX-COUNT-001`: introns counted for nuclei including 3' single-nucleus libraries; exonic counts for whole-cell
  poly(A) or 3' libraries; "about half of the reads are intronic" replaced by a hedged statement.
- `SEX-COUNT-002`: the log scale separates the modes and compresses the range ("stabilizes Poisson noise" removed).
- `SEX-COUNT-003`: calls from a streamed head only when it reaches the informative reads of `SEX-COUNT-004`; otherwise
  `LOW_SIGNAL`.
- `SEX-DEC-002`: RNA genotype evidence is partly independent of expression (shares reads, mapping and coverage), not
  orthogonal.
- `SEX-LOY-002`: genotype evidence suggests the explanation of `XIST+Y+`; a karyotype is confirmed only with DNA.
- `SEX-REP-001`: the table states that the call is an expression-based screening result; labels unchanged.

### SAMPLE_IDENTITY_GUIDELINES.md [3.1.0]

#### Changed

- `ID-DUP-001`: identical file hashes mean byte-identical files (compare decompressed content for recompressed files);
  identical count vectors flag a probable duplicate to confirm, empty or very sparse vectors excluded; flagged pairs
  MUST NOT be deleted automatically.
- `ID-GENO-002`: renaming contigs presupposes the same assembly; genome build and REF/ALT alleles of the sites are
  checked against the BAMs' reference.
- `ID-GENO-004`: two modes are expected only with same-individual pairs in the cohort; otherwise calibrate with known
  pairs, controls and expected relatedness.
- `ID-POOL-001`: the MUST applies to donors that differ genetically at the covered sites; *Scope* for pools of one
  inbred strain (hashtags or design, limit stated).
- `ID-POOL-004`: animals of one inbred strain cannot be distinguished by genotype; pooling different strains has been
  reported to work [Cardiello 2023].
- `ID-POOL-005`: conflicts between sources are recorded and checked for provenance and fingerprint quality, not
  resolved by the order; unresolved clusters stay unnamed.

### DECONVOLUTION_GUIDELINES.md [2.0.1]

#### Changed

- `DECON-EST-001`: comparisons between groups cancel only a bias common to the groups.
- `DECON-METH-002`: agreement between methods is neither necessary nor sufficient for correctness; a method that does
  not beat NNLS adds no accuracy on the validation criteria and is kept only for its other outputs.
- `DECON-DOWN-001`: *Note* that the estimation error of proportions is not propagated when they enter a model as
  fixed covariates.

### SPATIAL_GUIDELINES.md [3.1.0]

#### Added

- §1: table of which `SCRNASEQ_GUIDELINES.md` QC and normalization rules apply to Visium spots, imaging panels and
  whole-transcriptome data with segmented cells, with the spatial rule that replaces each; §0 points to it.

#### Changed

- `SP-DES-001`: sections from one block are nested in the donor; they can differ anatomically but add no independent
  donors (were "technical replicates").
- `SP-NORM-001`: comparing normalized and unnormalized results is a sensitivity analysis, judged with histology,
  technical controls and replicate sections.
- `SP-NBH-002`: donors are the units (title fixed); sections are aggregated to the donor or modelled as nested in it,
  and the aggregation or model is stated.

### META_ANALYSIS_GUIDELINES.md [2.3.0]

#### Changed

- `META-MOD-003`: DerSimonian-Laird can underestimate $\tau^2$.
- `META-PUB-001`: asymmetry tests only with at least 10 studies; with fewer, a funnel plot MAY be shown as a
  description and is not interpreted.
- `META-STRAT-001`: *Note* that an effect-size threshold used to select is prioritization (`STAT-MT-007`).
- `META-STRAT-002`: the two one-sided analyses form one family, corrected across both directions; a combined p-value
  shows an effect in at least one study, not replication.
- `META-SC-001`: the MUST NOT names tests that treat cells as replicates (`SC-DE-001`), not "cell-level tests";
  *Why* corrected (pooling ignores study and donor; confounding when conditions are unbalanced across studies);
  *Deviate when* for a joint pseudobulk model when every study contains every compared condition.

### HPC_GUIDELINES.md [1.5.0]

#### Changed

- `HPC-FLOW-001`: staging is verified against checksums of the source (`HPC-FLOW-005`). *Trade-off*: a staged copy
  is a replica, which `CODE-PROV-001` lets be deleted, or overwritten with the source, once the copy of record in
  `ARCHIVE/data/raw` has been verified to exist and match its checksum; the copy of record is never modified or
  deleted; a replica that differs from the source is replaced only after the copy of record has been checked.
- `HPC-FLOW-002`: the promotion manifest holds checksums computed on the run before the copy and checked on the copy.
- `HPC-FLOW-005`: verification compares content (`rsync --checksum`, or SHA-256 checksums of the source checked on
  the copy). *Why* added (by default rsync skips files whose size and modification time match), and *Trade-off*
  (checksums read every file on both sides).
- `HPC-FLOW-006`: an equal record count no longer suffices before the BAM is deleted. `samtools checksum -a` of the
  BAM and of the CRAM (samtools 1.22 or later, the same version for both; mate checksums changed in 1.24) MUST match
  in every column, except `+aux` and `combined` when tags were removed on purpose; the checksum reports go into
  provenance.
- `HPC-BATCH-001`: the inputs a batch deletes are replicas (`CODE-PROV-001`), whose copy of record stays in
  `ARCHIVE/data/raw` or is the public archive (`CODE-DL-001`).
- `HPC-JOB-001`: *Why* refers to the submission environment. *Note* added: with `--export=NONE`, only `SLURM_*` and
  SPANK variables come from the submitting shell, and Slurm then loads the user's login environment on the node, as
  with `--get-user-env` (`--export=NIL` does not). `srun` steps inherit `NONE` unless `SLURM_EXPORT_ENV=ALL` (or
  `srun --export=ALL`) is set. `--export=NONE` stays the default.
- `HPC-JOB-004`: *Why* corrected: an array is submitted, monitored and cancelled as one unit, but each task counts as
  a job toward per-user limits (`MaxJobs`, `MaxSubmitJobs`), and the throttle bounds the running tasks. This replaces
  "accounted as one job".
- `HPC-IO-001`: zarr is no longer listed as a single-file container. A zarr directory store writes one file per
  chunk, so zarr is used with sharding (zarr format 3, `shards=`) or in a zip store (`zarr.storage.ZipStore`), with
  chunk and shard shapes matched to access; *Why* added.
- §10 (implementation): the staging and promotion rows describe the checksum verification.

### STATISTICS_REFERENCES.md

#### Added

- [Fay 2010], [Brunner 2000]; metadata and BibTeX from Crossref (the `number={none}` field of the Crossref export
  dropped from [Fay 2010]).

#### Changed

- [Crampton 2026]: note states the three brain cell types (scope from the abstract), as cited by `SC-DES-007` and
  `SC-DE-008` to `SC-DE-010`.
- [Fay 2010]: the note states that it rests on the full text.
- [Divine 2018]: note names the quantity tested (from the abstract) and the paper's remark on unequal variances and
  the Brunner-Munzel variant, instead of "it tests stochastic dominance".
- [Zhang 2020]: note rewritten from the full text (adjusted integer counts for DE software; power and false-positive
  rates in the authors' simulations, against batch as a covariate); it described the corrected data as being for
  visualisation, which the paper does not say.

### OMICS_REFERENCES.md

#### Added

- [Wu 2020] (scAPAtrap), [Bi 2026] (benchmark of poly(A)-site methods for 3' tag scRNA-seq), [Nie 2026] (benchmark of
  seven ambient-RNA tools), [Finak 2015] (MAST); DOIs verified against Crossref, BibTeX from Crossref (month of
  [Nie 2026] written as the macro `Sep`).

#### Changed

- [Sosina 2021]: truncated note completed from the abstract (DNA-methylation reference; RNA composition, not cellular
  composition).
- [Cardiello 2023]: note adds the inbred-strain result cited by `ID-POOL-004` (from the full text).

### recipes/ [0.8.0]

#### Added

- `scrnaseq/layers`: `input_layer(adata, step)`, the table of `SC-DATA-004` (steps `qc` and `doublets` read
  `counts`; `normalization` and `pseudobulk` read `counts_ambient_corrected` if it exists, else `counts`; an unknown
  step, or a resolved layer absent from `adata.layers`, raises; the choice is logged); `require_integer_counts`, which
  rejects a non-integer layer for count-based DE with an error naming the layer and the remedies (round explicitly and
  record it in `PROJECT_CONTEXT.md`, e.g. SoupX `adjustCounts(roundToInt = TRUE)`, or pass `layer="counts"`), never
  rounding silently; `check_output_layer` and `PROTECTED_LAYERS` (`counts`, `counts_ambient_corrected`, `spliced`,
  `unspliced`, `ambiguous`; `SC-DATA-003`).
- `scrnaseq/units`: `unit_ids` (missing identifiers, and distinct values that become the same string such as `1` and
  `"1"`, raise before any conversion), `unit_metadata` (moved from `scrnaseq/pseudobulk`, which still exports it) and
  `conflicting_values`.
- `scrnaseq/abundance`: `cell_count_table(..., subcomposition=False)` and output column `denominator`
  (`all_cell_types` or `listed_cell_types`).
- `scrnaseq/pc_robustness`: `propose_n_pcs` returns `criteria` (the criteria evaluated) and logs a warning when
  Gavish-Donoho is not evaluated (`SC-PC-002`).
- `scrnaseq/empirical_power`: run statuses `reference_not_testable` and `reference_empty`, and summary columns
  `n_reference_not_testable` and `n_reference_empty`.
- `tests/test_audit_regressions.py`.
- `common/build_gene_groups`: every response a build uses is saved byte for byte in a snapshot directory (default
  `build/gene_groups_sources/<date and time>`, gitignored), with `SOURCES.json` (URL, parameters, size, SHA-256, download
  date) and `SHA256SUMS`. `--from-snapshot DIR` rebuilds the lists offline after checking every checksum, and the
  result is identical to the original build. The lists record `sources_sha256`.
- `tests/test_build_gene_groups.py` (offline, with responses written by hand).

#### Changed

- Default input layer (behaviour change): `scrnaseq/normalization` (`median_size_factors`, `scranpy_size_factors`,
  `scran_size_factors`, `log_normalize`), `scrnaseq/pseudobulk.aggregate_counts`, `scrnaseq/depth_matching.match_depth`
  and `scrnaseq/empirical_power.empirical_power` take `layer=None`, resolved with `input_layer`: they now read
  `counts_ambient_corrected` when it exists (0.7.0 read `counts`). An explicit layer is honoured; the QC and doublet
  recipes keep `layer="counts"`. When that layer is not integer (SoupX or decontX without rounding),
  `aggregate_counts`, `match_depth` and `empirical_power` called without `layer=` now raise, where 0.7.0 ran on
  `counts`.
- `stats/permutation.permute_within_strata`: strata are visited in order of first appearance instead of set order, so
  a seed gives the same permutations whatever `PYTHONHASHSEED` (`CODE-REPRO-002`). For the same seed the permutation
  stream differs from 0.7.0, also in `bulk/fdr_calibration` and `scrnaseq/pseudobulk.null_split_de`, which use it.
  `stats/heldout`: ties in the order of strata are broken by first appearance (splits unchanged otherwise).
- `stats/permutation`, `stats/heldout`, `scrnaseq/empirical_power` docstrings and `recipes/README.md`, worded as
  `STAT-RES-003` and `STAT-RES-008`: both two-sided conventions are valid under exchangeability; comparing |T| matches
  a two-sided alternative only when the null distribution of T is centred at 0 and roughly symmetric, so the recipe
  doubles the smaller one-sided p; recall and precision against a held-out reference measure agreement with an
  imperfect reference (recall tends to be optimistic, precision pessimistic), not upper bounds.
- `scrnaseq/doublets.run_scdblfinder`, called directly, applies `ambient_method_of_layer` as `detect_doublets` does
  (`SC-QC-012`).
- `scrnaseq/abundance` imports `scrnaseq/units` instead of `scrnaseq/pseudobulk`, so it no longer needs `pydeseq2`.
- `common/build_gene_groups`: existing lists are replaced only with `--overwrite`, so a rebuild into the shipped
  directory now needs the flag; a non-empty snapshot directory is never written into, so the snapshot behind
  earlier lists survives a build that fails midway. Lists are written atomically (temporary file +
  `os.replace`) after every source has been read. `mouse_genes(human, sources=None, file=...)` takes the snapshot.
- `hpc/stage.sh` (behaviour change): a staged file that differs from the source stops the staging (exit 7) unless
  `--overwrite` is given, after the copy of record has been checked (`CODE-PROV-001`); sources that are or contain
  symbolic links (exit 5) or hold no files (exit 2) are refused. `logs/staging.tsv` gains two columns (number of
  files, `sha256-verified`), so an existing log mixes rows of 4 and 6 fields, and directory sources are logged
  without a trailing `/`. `--help` states that verification reads the source and the copy twice, and that
  `--dry-run` compares checksums.
- `hpc/job.slurm`: comment on `--export=NONE` and on `SLURM_EXPORT_ENV=ALL` before `srun` steps.

#### Fixed

- `bulk/deseq2.validated_counts`: the integer check is exact (`np.allclose` let `100000.4` through and returned
  `100000`); counts at or above 2**63 raise. `run_deseq2` raises a clear error when there are no genes.
- `scrnaseq/pseudobulk`: missing unit or sample identifiers, and identifiers that collide as strings, raise (they
  became a `"nan"` unit or were merged); a cell type with no gene passing the filter is reported in `not_testable`
  (pydeseq2 failed with an unrelated error).
- `scrnaseq/abundance.cell_count_table`: a `cell_types` list that omits observed types raises unless
  `subcomposition=True` (it changed the denominator silently: 1 A and 3 B gave A = 100%); manifest covariates that
  contradict `obs` raise (they overwrote them); the manifest index is validated (missing, repeated or colliding IDs).
- `scrnaseq/pc_robustness`: `elbow_index` raises on constant, non-finite, unordered or too short spectra (a constant
  spectrum returned 1 after a 0/0); `robustness_verdict` raises on clusters of interest absent from the reference, or
  on an empty list (an empty selection was read as robust).
- `scrnaseq/normalization.log_normalize` refuses `key_added` in `PROTECTED_LAYERS` or equal to the input layer
  (`key_added="counts"` overwrote the raw counts; `SC-DATA-003`).
- `scrnaseq/qc.mad_outlier_flags`: fraction metrics with finite values outside [0, 1] (e.g. percentages) raise before
  the logit clip (`SC-QC-003`).
- `scrnaseq/empirical_power`: a split whose reference has no unit with `min_cells` cells, or whose reference DE is not
  testable, is marked `reference_not_testable` (it crashed in `np.vstack`); a split whose reference DE calls no gene
  is marked `reference_empty` (it reported `ok`, with precision 0 for every bin with calls).
- `hpc/stage.sh`: a staged file with the size and modification time of the source but different content was kept,
  and the script exited 0. The script now copies with `rsync -a --checksum` and checks every file against SHA-256
  checksums computed on the source before the copy (exit 6 and no log line on mismatch). `--dry-run` creates,
  copies and logs nothing. Absolute paths, `.`/`..` components and destinations that resolve outside
  `WORK/data/raw` are refused.
- `hpc/promote.sh`: `MANIFEST.sha256` keeps the mode of the other promoted files (it was written from a `mktemp`
  file, 0600, and became unreadable by the group); after `PROMOTION.yaml` is appended, only its line is checked
  (exit 6 on mismatch), not every file again.
- `hpc/promote.sh`: a run argument such as `../outside` copied and made read-only a directory outside the results
  roots. The run must now be one directory name, and source and destination must resolve directly under
  `WORK/results` and `ARCHIVE/results` before any copy or `chmod`. Checksums are computed on the source before the
  copy (the manifest was computed on the destination), and the copy is checked against them and against the file
  count. `PROMOTION.yaml` is appended to `MANIFEST.sha256`. Runs that already contain `MANIFEST.sha256` or
  `PROMOTION.yaml`, or that hold no files, are refused.
- `hpc/load_site.sh`, `hpc/sites/local.env`, `hpc/sites/hyperion.env`: the scripts failed when `USER` was unset,
  after copying in the case of `stage.sh`. The user is now resolved as `${USER:-$(id -un)}` before any side effect,
  with an early error when neither gives a name. `tests/test_hpc_scripts.py` runs the scripts without `USER` and
  adds regressions for each of these fixes.

### Tools

- `tools/check_sources.py`: a compare whose file list reached the API limit (`COMPARE_FILE_LIMIT`, 300 files) now
  needs review (`needs_review()` is true). `review_reasons()` lists why, and the report shows a "Review needed: ..."
  line. The unused `REVIEW_STATUSES` constant is removed. Tests in `tools/tests/test_check_sources.py`.

### Repository

#### Fixed

- `README.md`: recipes version 0.8.0 (the table said 0.6.0 while `pyproject.toml` said 0.7.0).
- `TODO.md`: follow-ups of this round (reference notes, gene-list snapshot, versioning text, checker coverage).

### Not adopted

- G-C04 (a named constant for every literal): `CODE-NAME-006` already applies only to controlled vocabulary.
- G-C06, G-W02 (moving CODING §§24–25, AGENTIC §§13–16 or writing for funders to other documents): organisation, not
  correctness; not in this round.
- G-B04 (moving the sex and reference rules out of `RNASEQ_BULK_GUIDELINES.md`): the bulk guide keeps the decision
  point and links to `SEX_INFERENCE_GUIDELINES.md`.
- G-SC13 (linear scale for τ): withdrawn by the audit; the cited benchmark evaluates the log scale.
- G-X06 (renaming the `XX`/`XY` labels): labels kept for compatibility; `SEX-REP-001` now states that they are
  expression-based screening results.
- G-I06 (one-to-one donor matching), G-D03 (moving the cross-platform rule to SPATIAL), G-M06 (prediction interval
  for $k \ge 3$): no error found.
- G-A09 (confidential review material, `AGT-PRIV-003`): the policy is kept.
- G-H06 (command and output for each observation of `hpc_sites/DIPC_HYPERION.md`): needs a session on the cluster;
  in `TODO.md`.
- C19 (`n_evaluated` in `scrnaseq/library_qc`): the any-flag column is correct for its contract.
- C22 (citation checks for `CODING_GUIDELINES.md` in `tools/check_guides.py`): in `TODO.md`.


## 2026-11-05 (recipes 0.7.0 for single-cell DE power and pseudoreplication; SCRNASEQ 5.2.1, STATISTICS 2.2.1)

Recipes for the rules added in SCRNASEQ 5.1.0 and STATISTICS 2.2.0 (`SC-DES-007`, `SC-DE-002`, `SC-DE-006` to
`SC-DE-010`, `STAT-RES-008`).

### SCRNASEQ_GUIDELINES.md [5.2.1]

#### Changed

- `SC-DES-007`, `SC-DE-002`, `SC-DE-003`, `SC-DE-006` to `SC-DE-010`: *Recipe* lines for the new functions and modules.

### STATISTICS_GUIDELINES.md [2.2.1]

#### Changed

- `STAT-RES-008`: *Recipe* line (`recipes/stats/heldout.py`).

### recipes/ [0.7.0]

#### Added

- `scrnaseq/pseudobulk`: `check_no_pseudo_replicates` and `aggregate_counts(..., sample_keys=...)`, which raise when
  the cells of one sample (of one donor, in pooled captures) fall in several aggregation units (`SC-DE-006`);
  `detectability_report`, status per gene of interest and cell type, with "no change of interest" only from an
  equivalence test (TOST, Holm-adjusted) against a margin fixed in advance (`SC-DE-009`); `null_split_de`, random
  splits of the control units or permuted labels per cell type through `bulk/fdr_calibration` (`SC-DE-007`);
  `min_cells_diagnostic`, principal components of pseudobulk samples against their number of cells, by bins
  (`SC-DE-002`); `power_inputs`, units, cells per unit and UMIs per cell per cell type and group (`SC-DE-008`).
- `scrnaseq/depth_matching`: `match_depth`, cells per unit subsampled and UMIs thinned binomially to a reference cell
  type, for comparisons between cell types (`SC-DE-008`).
- `scrnaseq/empirical_power`: recall and precision per effect-size bin over a grid of donors and cells per donor,
  against a held-out reference (`SC-DES-007`).
- `stats/heldout`: disjoint, stratified, seeded reference and validation splits (`STAT-RES-008`).
- `tests/test_scrnaseq_de_power.py`.

#### Changed

- `scrnaseq/pseudobulk`: `pseudobulk_de` adds `lfc_ci_low`, `lfc_ci_high` (Wald interval of the unshrunken log fold
  change), `rank` (by p-value within the cell type) and `significance_quartile` (`SC-DE-010`), and accepts `alpha` and
  `shrink`.

## 2026-11-04 (pseudobulk aggregation function, detection, distribution and variability; SCRNASEQ 5.2.0)

Which aggregation function to use for pseudobulk (`scanpy.get.aggregate`: `sum`, `mean`, `median`, `count_nonzero`,
`var`) and whether percentiles, per-donor models (ZINB) or Gini and skewness indices are alternatives. Full texts read:
[Crowell 2020], [Zimmerman 2021a], [Squair 2021], [Junttila 2022], [Murphy 2022], [Gilis 2025], [Bouland 2023],
[Hoffman 2026]; the other new references from abstracts.

### SCRNASEQ_GUIDELINES.md [5.2.0]

#### Added

- `SC-DE-011`: `mean`, `median` and `var` are not the default input for DE between conditions; mean of log-normalized
  values only with limma-trend, with log fold changes from summed counts; `median` not for DE.
- `SC-DE-012`: differential detection on binarized pseudobulk counts (`count_nonzero`), with cell numbers as trials and
  a normalization offset, combined with DE by stage-wise testing.
- `SC-DE-013`: changes in variability or distribution shape tested with methods that separate them from mean and depth
  (distinct, IDEAS, memento, BASiCS); no comparison of raw Gini indices, skewness, percentiles or fractions detected.
- `SC-DE-014`: UMI counts modelled without zero inflation; zero-inflated or hurdle models for read counts without UMIs.

#### Changed

- `SC-DE-002`: step 1 sums raw counts from the counts layer, never `X` after normalization (`sc.get.aggregate` uses `X`
  by default), and normalizes after aggregation; *Why* cites the benchmarks that compared sum and mean.
- `SC-DE-004`: precision-weighted pseudobulk (dreamlet) for unequal cell numbers or repeated measures.
- `SC-ANNOT-005`: specificity across cell types summarized with tau.
- `SC-REP-006`: the aggregation function and its layer are reported.
- §16 tools table: dreamlet; new row for differential detection, distribution and variability.

### STATISTICS_REFERENCES.md

#### Added

- [Murphy 2022], [Thurman 2021], [Gilis 2025], [Bouland 2021], [Bouland 2023], [Hoffman 2026], [Kim 2024],
  [Lun 2018] (preprint), [Svensson 2020], [Kim 2020], [Jiang 2022], [Tiberi 2023], [Zhang 2022], [Hafner 2025],
  [Eling 2018], [Jiang 2016]; metadata and BibTeX from Crossref, months as BibTeX macros.

#### Changed

- [Crowell 2020], [Junttila 2022]: notes state the result of the comparison of aggregation functions.

### OMICS_REFERENCES.md

#### Added

- [Kryuchkova-Mostacci 2017]; BibTeX from Crossref, year, month, volume and pages of the journal issue.

### Repository

#### Changed

- `references/SOURCE_REPOS.toml`: the deferred differential-expression chapter of the single-cell best-practices book
  notes that the aggregation function is settled (`SC-DE-002`, `SC-DE-011`).

## 2026-11-04 (single-cell DE: power and pseudoreplication; SCRNASEQ 5.1.0, STATISTICS 2.2.0, RNASEQ_BULK 3.3.0)

Rules from [Crampton 2026] (preprint: empirical power of pseudobulk DE in 1,494 human brain donors, with a held-out
reference set) and from a full reading of [Squair 2021] (why cell-level tests produce false discoveries).

### SCRNASEQ_GUIDELINES.md [5.1.0]

#### Added

- `SC-DES-007`: justify the number of donors against the smallest effect of interest and the expression of the genes of
  interest; simulation tools with parameters from large external data, not from a pilot; cells per donor of the cell
  type of interest before depth per cell; budget in UMIs per donor.
- `SC-DE-006`: no replicates made by partitioning the cells of one sample (pseudo-replicates).
- `SC-DE-007`: global-null diagnostic (random split of control donors, or permuted donor labels) with
  `recipes/bulk/fdr_calibration.py`.
- `SC-DE-008`: the number of DE genes per cell type is not a measure of response; report donors, cells per donor and
  UMIs per cell; compare at matched depth or by effect sizes.
- `SC-DE-009`: a gene absent from a DE list is not evidence of no change; report its expression and the interval of its
  log fold change.
- `SC-DE-010`: DE genes near the FDR cut-off are the least reproducible; ranks and adjusted p-values reported, genes for
  validation chosen from the most significant.

#### Changed

- `SC-DE-001`: names the marker functions that run cell-level tests (`scanpy.tl.rank_genes_groups`, Seurat
  `FindMarkers`); *Why* states the mechanism (variance between donors ignored, underestimated most for highly
  expressed genes).
- `SC-DE-002`: the minimum number of cells per pseudobulk sample is checked on the data (principal components against
  the number of cells), fixed before the results and applied to all groups.
- `SC-DE-004`: *Trade-off* and *Deviate when* for mixed models.
- `SC-DES-002`: points to `SC-DES-007`; cohorts of 3–5 donors are powered only for large effects.
- `SC-REP-006`: donors tested, cells per donor and UMIs per cell reported per cell type.
- Citation key [Zimmerman 2021†] renamed [Zimmerman 2021a†].

### STATISTICS_GUIDELINES.md [2.2.0]

#### Added

- `STAT-RES-008`: empirical power or replication estimated by subsampling defines the reference on disjoint units,
  stratified and repeated; the estimates are upper bounds.
- `STAT-ENR-006`: a coherent enrichment result does not validate the gene list it was computed from.

#### Changed

- `STAT-HIER-002`: citation key [Zimmerman 2021] renamed [Zimmerman 2021a].

### RNASEQ_BULK_GUIDELINES.md [3.3.0]

#### Changed

- `BULK-DE-003`: log fold changes compared across DE tools are shrunk with one common estimator.

### SPATIAL_GUIDELINES.md [3.0.1]

#### Changed

- Citation key [Zimmerman 2021†] renamed [Zimmerman 2021a†].

### STATISTICS_REFERENCES.md

#### Added

- [Crampton 2026] (preprint), [Schmid 2021] (scPower), [Zimmerman 2021b] (hierarchicell) and [Vieth 2017] (powsimR);
  metadata and BibTeX from Crossref, months as BibTeX macros, notes from the abstracts.

#### Changed

- [Squair 2021]: the note states the mechanism and the pseudo-replicate result.
- [Zimmerman 2021] renamed [Zimmerman 2021a] (`.bib` key `Zimmerman_2021a`), to tell it from [Zimmerman 2021b].


## 2026-11-04 (established pipelines: CODING 4.0.0, SCRNASEQ 5.0.0)

### CODING_GUIDELINES.md [4.0.0]

#### Added

- §12 *Established pipelines*: `CODE-PIPE-001` (run a processing stage with the established pipeline the domain guide
  names; what counts as established; unreleased pipelines pinned to a tested commit), `CODE-PIPE-002` (domain rules fix
  what is computed; five implementation levels, from parameters to an external implementation, for pipelines and
  recipes; levels 4 and 5 need confirmation), `CODE-PIPE-003` (a modified step mirrors the original; `ext.args` in a
  `withName` block replaces the pipeline's string), `CODE-PIPE-004` (`pipeline_deviations` YAML block with typed return
  conditions), `CODE-PIPE-005` (check the deviations at each release change).

#### Changed

- `CODE-PROJ-008`: deviations from a pipeline or recipe go in the `pipeline_deviations` block.
- `CODE-RCP-002`: adapting a recipe follows the levels of `CODE-PIPE-002`.

#### Removed

- `CODE-RCP-003` (retired): merged into `CODE-PIPE-002` (level 4) and `CODE-PIPE-004`.

### SCRNASEQ_GUIDELINES.md [5.0.0]

#### Added

- `SC-QC-016`: from matrix to clustered object, `nf-core/scdownstream` pinned to a commit of `dev` until its first
  release, in two passes with the review of the recipes between them.
- §16: *Baseline parameters for `nf-core/scdownstream`* (read at commit `0048567`) and its differences from this guide.
- `SC-QC-003`: minimum scaled MAD of 1.5 percentage points for fraction metrics; a scaled MAD of 0 in log counts or
  log genes is not evaluated.

#### Changed

- `SC-QUANT-001`: STARsolo through `nf-core/scrnaseq`; one gene feature plus `Velocyto` per run (`Gene` for cells,
  `GeneFull_Ex50pAS` for nuclei, through a pinned fork while the schema does not accept it); extra STAR options and
  `EmptyDrops_CR` in `ext.args`; `GeneFull` in a separate run.
- `SC-QC-006`: default ribosomal and haemoglobin lists of Ensembl IDs ship with the recipes; an empty group is not
  evaluated, never 0.
- §16 *Implementation*: quantification and matrix-to-object rows name the pipelines.
- [Curion 2024] is now [Curion 2024a].

#### Removed

- `SC-QC-003`: the absolute threshold as the way out of a MAD of 0 (replaced by the minimum MAD).

### SAMPLE_IDENTITY_GUIDELINES.md [3.0.0]

#### Changed

- `ID-POOL-001`: without donor genotypes, `nf-core/hadge` [Curion 2024b]; with genotypes, Demuxalot and Dropulation
  from the Demuxafy image combined with `Combine_Results.R` (level 5, until hadge includes them); hashtags through
  hadge; demuxlet runs inside hadge.
- §9 *Implementation*: demultiplexing row.

### SPATIAL_GUIDELINES.md [3.0.0]

#### Changed

- `SP-SEG-001`: segmentation through `nf-core/sopa` [Blampey 2024]; Mesmer through sopa's `custom_staining_based`
  (level 3).
- `SP-SEG-004`: SPLIT runs on the SpatialData output of sopa. `SP-SEG-005`: with nf-core/sopa, the release and its
  parameters file record the segmentation.
- §13 *Implementation*: segmentation row.

### META_ANALYSIS_GUIDELINES.md [2.2.0]

#### Changed

- `META-DATA-001`: propose the reprocessing pipeline to the user, checking at that moment the latest release, other
  nf-core pipelines and uniformly processed resources.

### HPC_GUIDELINES.md [1.4.0]

#### Changed

- `HPC-WF-003`: three tracked configuration files (site, parameters, project configuration of each pipeline); a
  patched pipeline runs from a pinned fork, never from an edited copy in `$NXF_HOME/assets`.

### recipes/ [0.6.0]

#### Added

- `common/gene_groups`: reader of the default gene lists (`recipes/common/data/gene_groups/`, human and mouse,
  ribosomal and haemoglobin; Ensembl ID, symbol, source, download date, Ensembl release, SHA-256 of the HGNC file) and
  of the symbols the guide excludes.
- `common/build_gene_groups`: builds the lists from the HGNC REST API (human gene groups) and, for mouse, from the MGI
  orthologues that HGNC records, mapped to Ensembl protein-coding genes with BioMart (Ensembl Compara lacks one-to-one
  orthologues for several core ribosomal proteins); fails when a group is empty or an excluded symbol remains.

#### Changed

- `scrnaseq/qc`: minimum scaled MAD for fraction metrics (`MIN_SCALED_MAD` = 0.015, `min_scaled_mad`); report
  statuses `mad_floor_applied` and `not_evaluated_no_values`; `absolute_threshold_only` removed.
- `scrnaseq/qc`: `flag_gene_groups(..., species=...)` uses the default lists and reports the genes of the list absent
  from the matrix; `qc_metrics` adds `ribo_fraction` and `hb_fraction`, missing when the group has no gene in the matrix.

### Repository

#### Added

- `references/OMICS_REFERENCES.md` and `.bib`: [Curion 2024b] (hadge) and [Blampey 2024] (sopa).
- `RULE_IDS.tsv`: `CODE-PIPE-001` to `CODE-PIPE-005`, `SC-QC-016`; `CODE-RCP-003` retired.
- `tools/rule_ids.py`: subtopic `PIPE` for *Established pipelines*.
- `TODO.md`: script to check the `pipeline_deviations` block; items for the next round.

## 2026-11-03 (SCRNASEQ 4.1.0: library QC and cell filters)

### SCRNASEQ_GUIDELINES.md [4.1.0]

#### Added

- `SC-QUANT-006`: check every library before its cells enter QC: FastQC and MultiQC; from STARsolo `Summary.csv`
  and `Barcodes.stats`, reads, valid barcodes, Q30, saturation, mapping, estimated cells, reads in cells, UMIs and
  genes per cell; libraries compared with each other and with the cells loaded.
- `SC-QUANT-007`: recipe `recipes/scrnaseq/library_qc.py`.
- `SC-DATA-011`: library-level metrics in `adata.uns["library_qc"]`, one row per `sample_id`, added after the
  captures are concatenated.
- `SC-QC-015`: check what the filters remove from each population: flagged fraction per cluster after the first
  clustering, inspection of clusters that lose much more than the others [Germain 2020].
- §0: upstream sources (single-cell best-practices book, panpipes [Curion 2024]).

#### Changed

- `SC-QC-003`: log total counts and log genes, both tails; mitochondrial fraction upper tail only, on the logit
  scale, flagged only above a floor stated by the project [Germain 2020]; fraction of counts in the 20 most expressed
  genes, both tails.
- `SC-QC-006`: ribosomal and haemoglobin fractions are diagnostics, not filters.
- `SC-QC-008`: the recipe description lists the logit mitochondrial rule with a floor, the top-20 fraction and the
  flagged fraction per cluster.
- §0 scope: pathway and transcription-factor activity listed; multimodal assays named. Pooled CRISPR screens, which
  the draft named with a reference to a section that does not exist, are moved to `TODO.md`.

### recipes/ [0.5.0]

#### Added

- `scrnaseq/library_qc`: reads STARsolo `Summary.csv` (feature name detected in the rows; `NoMulti` kept missing) and
  `Barcodes.stats` (STAR 2.7.11b names) in the nf-core/scrnaseq output layout; one row per library with the STAR
  version and source files; flags libraries more than 3 scaled MADs from the other libraries in the direction of a
  problem (not evaluated with fewer than 3 libraries or MAD = 0); stores the table in `uns["library_qc"]` with nullable
  booleans and categorical strings, which `write_h5ad` accepts in current and older anndata versions. Tests on
  synthetic outputs.
- `scrnaseq/qc`: `qc_metrics` adds `top20_fraction`; `mad_outlier_flags` flags it on both tails (`n_mads_top20`);
  new `flagged_fraction_by_cluster` (`SC-QC-015`), with clusters marked for inspection at twice the median flagged
  fraction and at least 5 points above it (project defaults).

#### Changed

- `scrnaseq/qc`: the mitochondrial MAD rule is computed on the logit scale (`MITO_LOGIT_EPS`) and, with the new
  `mito_floor`, flags a cell only above the floor; without a floor the report status is `evaluated_no_floor`. The
  report gains `scale` and `floor`; `median` and `upper` of the mitochondrial row are on the fraction scale.

### Repository

#### Added

- `references/OMICS_REFERENCES.md` and `.bib`: [Curion 2024] (panpipes) and [Germain 2020] (pipeComp), cited by
  SCRNASEQ 4.1.0.
- `RULE_IDS.tsv`: `SC-DATA-011`, `SC-QUANT-006`, `SC-QUANT-007`, `SC-QC-015`.
- `TODO.md`: planned work not yet in the guides.

## 2026-10-26 (single-cell sources)

### Repository

#### Added

- `references/SOURCE_REPOS.toml`: three single-cell sources, reviewed against `SCRNASEQ_GUIDELINES.md` and nothing
  adapted yet: the single-cell best-practices book (Theis lab, Apache-2.0, `dd6eb86`), panpipes (Dendrou lab,
  BSD-3-Clause, `81721cf`) and its inactive community edition (`4a4d914`, no licence stated). Chapters and files
  with proposed changes are `deferred` to a SCRNASEQ round or a multimodal round; the spatial and deconvolution
  chapters are `watch`, not yet compared with their guides.

## 2026-10-26 (SCRNASEQ citation fixes)

### SCRNASEQ_GUIDELINES.md [4.0.1]

#### Fixed

- `SC-QC-009`: DoubletDetection cites [Gayoso 2025], the key of the DoubletDetection entry since the BibTeX fixes of
  the same day (the rule cited the former key [Gayoso 2020]); Solo cites [Bernstein 2020] (Solo, *Cell Systems*
  2020), not [Bernstein 2025], which is in neither reference file.

## 2026-10-26 (agent behaviour from superpowers)

### AGENTIC_GUIDELINES.md [1.1.0]

#### Added

- §13 *Eliciting intent* (`AGT-INTENT-001` to `AGT-INTENT-010`): a private check of what is known about what the
  user wants and why; look before asking; a first message that restates the request and asks the one question that
  would most change the result; one open question per message; play-back in parts, with the agent's proposals and
  defaults marked as such; two or three approaches with a recommendation; sizing and a written design; a check of
  the design by a fresh reader playing the implementer; no building of a project before its design is approved,
  except after an opt-out or for an agreed throwaway spike.
- §14 *Plans* (`AGT-PLAN-001` to `AGT-PLAN-005`): what a plan records, task size, a specification's silence is not
  permission, self-review against the specification, execution from the plan text.
- §15 *Reviews* (`AGT-REV-001` to `AGT-REV-006`): fresh-context, read-only review from files; findings by severity
  with a verdict and a list of what was set aside; no pre-judging in the reviewer's brief; receiving feedback by
  checking it; no performative agreement; external suggestions checked before adoption.
- §16 *Writing instructions for agents* (`AGT-INSTR-001` to `AGT-INSTR-008`): instructions written for observed
  failures, in the form that fits the failure; no nuance or exemption clauses; wording tested against a
  no-guidance control; descriptions say when, not what; mechanical checks automated; persuasive framing only in the
  user's interest; proposals upstream state their motivating case and who drafted them.
- `AGT-EVID-007` (read the current text of an instruction), `AGT-VER-007` to `AGT-VER-009` (the check that proves a
  claim, completion item by item, checks on what is delivered), `AGT-CLAIM-008` (every observed failure reported),
  `AGT-BATCH-007` to `AGT-BATCH-009` (rulings recorded and reported, no check-ins within a batch, the ledger
  outranks memory), `AGT-DEL-007` to `AGT-DEL-011` (context constructed for subagents, report contract, workers do
  not dispatch agents, parallel work only on independent problems, models chosen by turns), `AGT-LOOP-006` (three
  failed attempts: question the approach), `AGT-REP-005`.

#### Changed

- `AGT-SCOPE-001`: points to §13 for open-ended work. `AGT-BATCH-002`: irreversible, security-sensitive and unnamed
  external actions, and a broken plan, also stop a batch; ambiguities of implementation do not.
- *What to record in `PROJECT_CONTEXT.md`* moves from §13 to §17; identifiers unchanged.
- Adapted in part from superpowers (Jesse Vincent and Prime Radiant, <https://github.com/obra/superpowers>, MIT
  licence, commit `2ce8aa1`): skills `brainstorming`, `writing-plans`, `executing-plans`, `requesting-code-review`,
  `receiving-code-review`, `verification-before-completion`, `subagent-driven-development`,
  `dispatching-parallel-agents`, `systematic-debugging` (one rule) and `writing-skills` with its references, and the
  design notes on brainstorming and on positive instructions. Test-driven development, test quality and debugging
  techniques are deferred to a later round of `CODING_GUIDELINES.md`.

### STATISTICS_REFERENCES.md

- [Meincke 2026] (persuasion principles and LLM compliance, PNAS), section L; metadata checked against Crossref,
  figures against the abstract (Europe PMC). Cited by `AGENTIC_GUIDELINES.md` §16.

### Repository

#### Changed

- `tools/rule_ids.py`: topics of `AGENTIC_GUIDELINES.md` §13 to §17.
- `README.md`: licence note with the attribution of the text adapted from superpowers.

## 2026-10-26 (upstream sources: registry and monthly check)

### Repository

#### Added

- `references/SOURCE_REPOS.toml`: registry of the upstream repositories the guides adapt (Co-Scientist toolkit at
  `d1d35f5`, superpowers at `2ce8aa1`), with the commit last reviewed and the files followed in each, by status
  (`integrated`, `deferred`, `watch`, `not-integrated`) and destination.
- `tools/check_sources.py`: compares each repository with its reviewed commit through the GitHub compare API and
  reports the followed files that changed; `mark-reviewed` records the commit a review covered. Tests in
  `tools/tests/test_check_sources.py` (offline, with compare responses written by hand).
- `.github/workflows/sources.yml`: runs the check on the first day of each month (and on demand) and opens, or
  comments on, an issue labelled `source-review` when a followed file with status `integrated`, `deferred` or
  `watch` changed.

#### Changed

- `README.md`: *Maintenance: upstream sources*; the copy example copies only the reference files
  (`references/*_REFERENCES.*`).

## 2026-10-26 (doublets and ambient RNA correction: [Meier 2026], [Neavin 2024])

### SCRNASEQ_GUIDELINES.md [4.0.0]
#### Changed (breaking)

- `SC-QC-009`: the two default detectors are Scrublet and scDblFinder (R, through a script); DoubletDetection or Solo
  MAY be added as a third detector in large captures. DoubletFinder is no longer listed as an alternative: on in silico
  pools with known doublets it had one of the lowest MCC values and flagged more singlets as doublets [Neavin 2024].
  New columns `doublet_n_evaluated` and `doublet_n_calls`; `doublet_consensus` requires every evaluated detector and at
  least two.

#### Added

- `SC-QC-012`: doublets are detected on counts without ambient correction; SoupX- or decontX-corrected counts MUST
  NOT be the input of the detectors or of the doublet review; with these methods the whole doublet procedure, first
  clustering included, runs on `counts` and the correction is applied afterwards; CellBender-corrected counts MAY be
  used as a recorded deviation [Meier 2026].
- `SC-QC-013`: the Scrublet threshold is checked per capture and set by hand when the histogram of simulated scores
  is not bimodal; a failed automatic threshold MUST NOT be read as a capture without doublets.
- `SC-QC-014`: in pooled captures, genotype-demultiplexing doublets are removed in addition to `SC-QC-010`, and
  transcriptional detection is still run (up to 20 donors per capture) [Neavin 2024].

#### Changed

- `SC-DATA-001`: `adata.uns["ambient_correction"]` records the method and version behind `counts_ambient_corrected`.
- `SC-DATA-004`: the `counts` row covers the co-expression review; *Why* cites [Meier 2026] and states that, with SoupX
 or decontX, the corrected layer is created after doublet removal.
- §4 introduction: order of the QC steps with CellBender and with SoupX or decontX.
- `SC-QC-001`: *Why* adds that CellBender is the only compared method that models doublets; *Deviate when* adds decontX
  for data without the raw matrix, and both SoupX and decontX run after doublet removal.
- `SC-QC-010`: step 1 on `counts` with SoupX or decontX; step 3, co-expression measured on `counts`; *Note* corrected:
  [Neavin 2024] compared both combination rules.
 `SC-QC-011`: the recipe runs scDblFinder through a script, handles Scrublet thresholds and checks the input layer.
- `SC-REP-003`: report the ambient-correction method, the layer read by doublet detection and the Scrublet thresholds.
- §16: doublet tools updated.



## 2026-10-26 (reference files: verification and BibTeX fixes)

Every entry of both `.bib` files was checked against Crossref, OpenAlex, Semantic Scholar and arXiv with the
`reference-verifier` skill of the Co-Scientist toolkit (Shocklab, University of Cape Town,
<https://github.com/shocklab/co-scientist-toolkit>), and Zenodo DOIs against DataCite: all 347 references exist and
match their titles and DOIs. Years differ from the databases' print dates in 39 entries only because the files
use the year of first publication; this is now stated in both headers.

### SCRNASEQ_GUIDELINES.md [3.2.1]

#### Changed

- `SC-QC-009` (doublets): cites [Gayoso 2025] (DoubletDetection 4.3.0.post1, the 4.x defaults the recipes use)
  instead of [Gayoso 2020].

### STATISTICS_REFERENCES.md

#### Fixed

- `.bib`: six Krzywinski & Altman columns shared two keys; they now use the keys of the Markdown list
  (`Krzywinski_2013a` to `Krzywinski_2014c`).
- `.bib`: month values `Sept`, `June` and `July`, which are not BibTeX month macros and stop some parsers, replaced
  by `sep`, `jun` and `jul`.
- Header: years are those of first publication, online or in print (Crossref's *issued* date).

### OMICS_REFERENCES.md

#### Fixed

- `.bib`: duplicated keys `Love_2016`, `Soneson_2016`, `Palla_2022` and `Zhao_2021` split into the `a`/`b` keys of the
  Markdown list; keys `2019` (two entries), `2024` and `2017` renamed `Lun_2019`, `Thompson_2019`, `CZI_2024` and `Tukiainen_2017`.
- `.bib`: four entries had an empty first author where Crossref lists a group author; the group is kept as first
  author for `CZI_2024` (cited as such in the Markdown list) and dropped from the author lists of `Lun_2019`,
  `Thompson_2019` and `Tukiainen_2017`.
- `.bib`: month values `Sept`, `June` and `July` replaced by `sep`, `jun` and `jul`.
- [Gayoso 2020] replaced by [Gayoso 2025]: the entry cited version 3.0 with five authors under the concept DOI of
  all releases, which resolves to the latest one; it now cites version 4.3.0.post1 (the 4.x defaults the recipes
  use) with its version DOI and the two authors of its DataCite record.
- [Fortmann 2023]: "version 0.1" is the package version; the entry now gives the commit the recipes pin (62292a0,
  five commits after release v1.1) and states that the DOI is the concept DOI.
- Header: software DOIs are checked against DataCite; years are those of first publication, online or in print.

### Repository

#### Added

- `tools/check_guides.py`: checks of the `.bib` files: unique keys, no empty author names, months as BibTeX macros,
  and the same DOIs as the Markdown list, one entry per DOI on each side. Run on the files before the fixes above,
  it reports every problem fixed here.
- `tools/tests/test_check_guides.py`: tests of these checks (`CODE-TEST-009`); `tools/tests` added to the pytest
  paths.

#### Changed

- `tools/ci_scope.py`: a change under `tools/` also runs the Python test job, which now includes the tool tests;
  `README.md` CI table updated.

## 2026-10-26 (pre-registration)

### STATISTICS_GUIDELINES.md [2.1.0]

#### Added

- `STAT-DES-009`: the analysis plan of a confirmatory claim (hypotheses with direction and rough size, primary
  outcome, model, inclusion and QC rules, multiple-testing family, decision rule) is fixed, dated and committed
  before the analyses that produce the outcome run; with existing data, state what had already been seen.
- `STAT-DES-010`: forking-paths audit of the choices that could be tuned on the outcome; choices made afterwards are
  justified independently or analysed under each alternative.
- `STAT-DES-011`: departures from the plan are appended with date and reason, never edited in; no hypothesis formed
  after the results presented as stated in advance.
- `STAT-DES-012`: pilots decide feasibility under a rule written beforehand; sample size is not based on the
  pilot's effect size.
- `STAT-REP-008`: report whether each analysis was planned or exploratory, the date of the plan and its departures.
- `STAT-DES-010` to `STAT-DES-012` adapt the `pre-register` skill of the Co-Scientist toolkit (Shocklab, University of
  Cape Town, <https://github.com/shocklab/co-scientist-toolkit>, CC BY 4.0).

### STATISTICS_REFERENCES.md

- [Nosek 2018], [Gelman & Loken 2014], [Kerr 1998] and [Albers 2018], section B; metadata checked against Crossref,
  content against the abstracts (Gelman & Loken 2014 against the authors' copy of the article).

### Repository

#### Changed

- `README.md`: licence note lists the `STATISTICS_GUIDELINES.md` rules adapted from the Co-Scientist toolkit.

## 2026-10-26 (verification, tests and shell rules)

### CODING_GUIDELINES.md [3.7.0]

#### Added

- `CODE-NUM-013`: round only when presenting; computations, bounds and stored tables use full precision, and rounded
  values are never read back as inputs.
- `CODE-PROV-006`: broken or superseded runs go to `results/_superseded/<run>/` with a `DO_NOT_USE.md`; loaders
  raise when given one, unless an explicit, logged argument allows it.
- `CODE-TEST-009`: every input validation has a test that triggers it; a pipeline's end-to-end test has a negative
  counterpart on a corrupted fixture.
- `CODE-TEST-010`: expected values are established independently of the code under test; a failing test's
  expectation is not changed to the observed value until it is established which is right; snapshot tests are
  marked as such.
- `CODE-VAL-004`: run the changed entry point and inspect its output where the next step reads it, not only the
  tests.

#### Changed

- `CODE-LANG-004`: quoted heredocs; waiting on background jobs by PID, not `pgrep -f`; `timeout` checked to exist
  (`timeout=120 command` is an environment assignment); background processes stopped on exit.
- `CODE-DOC-005`: labels coined during development are replaced by what they name.
- Adapted in part from `guidance/CLAUDE-starter.md` (*Shell commands*, *Verifying work*, *Writing*) and
  `guidance/paper-CLAUDE.md` of the Co-Scientist toolkit (Shocklab, University of Cape Town,
  <https://github.com/shocklab/co-scientist-toolkit>, CC BY 4.0).

### MANUSCRIPT_GUIDELINES.md [1.1.0]

#### Changed

- `MS-TRACE-003`: superseded runs go to `results/_superseded/<run>/` as `CODE-PROV-006` requires (previously
  `results/_ARCHIVE/`, a name easily confused with the `ARCHIVE` storage role of `HPC_GUIDELINES.md`, which holds
  promoted results).

### Repository

#### Changed

- `README.md`: licence note lists the `CODING_GUIDELINES.md` rules adapted from the Co-Scientist toolkit.

## 2026-10-26 (manuscript guidelines)

### MANUSCRIPT_GUIDELINES.md [1.0.0]

#### Added

- New guide (prefix `MS`) for manuscripts built on the project's analyses. Layout and inputs: manuscript in `paper/`
  in a text format, cited papers as read-only inputs with their converted text, one vocabulary for text, figures
  and code (§1); traceability: figures and tables from scripts with a sidecar naming run and commit, numbers in the
  text from a generated values file, superseded runs archived and refused by figure scripts, regeneration and tag
  before each submission, availability statements (§2); claims: a claims table tying load-bearing claims to
  results, scope matching the design, exploratory analyses labelled, limitations, reporting standards (§3);
  citations: no reference without its record, automated bibliography check, support of each load-bearing citation
  checked in the cited text, primary sources, reading limits of `AGENTIC_GUIDELINES.md` §10 (§4); pre-submission
  review along independent dimensions, findings with location and severity, venue criteria looked up, changes only
  with the author's approval and verified afterwards (§5); revisions and response letters (§6); writing (§7); what
  to record in `PROJECT_CONTEXT.md` (§8).
- Adapted in part from the Co-Scientist toolkit (Shocklab, University of Cape Town,
  <https://github.com/shocklab/co-scientist-toolkit>, CC BY 4.0): `guidance/paper-CLAUDE.md` (adapted there from
  Dominik Lukeš's agents-for-reproducibility course), `guidance/CLAUDE-starter.md` (*Writing*, *Research papers*)
  and the skills `paper-review` (templates adapted from Dominik Lukeš's paper-reviewer skill, MIT),
  `claim-fact-checker` (adapted from Dominik Lukeš's agent skills, MIT), `reference-verifier` and
  `convergence-check`.

### CODING_GUIDELINES.md [3.6.0]

#### Changed

- `CODE-USE-008`: prefix `MS` added to the list of guide prefixes.
- §2 (documentation set): the manuscript and its claims table in `paper/` added to the optional documents.
- §26 (related guidelines): lists `MANUSCRIPT_GUIDELINES.md`.

### STATISTICS_REFERENCES.md

- [Jergas 2015] (quotation accuracy) and [Walters 2023] (fabricated references generated by ChatGPT), section L;
  metadata checked against Crossref. Cited by `MANUSCRIPT_GUIDELINES.md` §4.

### Repository

#### Changed

- `tools/rule_ids.py`: prefix `MS` and its topics.
- `README.md`: contents table and licence note with the attribution of the adapted text.
## 2026-10-26 (doublets and ambient RNA correction: [Meier 2026], [Neavin 2024])

### SCRNASEQ_GUIDELINES.md [4.0.0]

#### Changed (breaking)

- `SC-QC-009`: the two default detectors are Scrublet and scDblFinder (R, through a script); DoubletDetection or Solo
  MAY be added as a third detector in large captures. DoubletFinder is no longer listed as an alternative: on in silico
  pools with known doublets it had one of the lowest MCC values and flagged more singlets as doublets [Neavin 2024].
  New columns `doublet_n_evaluated` and `doublet_n_calls`; `doublet_consensus` requires every evaluated detector and at
  least two.

#### Added

- `SC-QC-012`: doublets are detected on counts without ambient correction; SoupX- or decontX-corrected counts MUST
  NOT be the input of the detectors or of the doublet review; with these methods the whole doublet procedure, first
  clustering included, runs on `counts` and the correction is applied afterwards; CellBender-corrected counts MAY be
  used as a recorded deviation [Meier 2026].
- `SC-QC-013`: the Scrublet threshold is checked per capture and set by hand when the histogram of simulated scores
  is not bimodal; a failed automatic threshold MUST NOT be read as a capture without doublets.
- `SC-QC-014`: in pooled captures, genotype-demultiplexing doublets are removed in addition to `SC-QC-010`, and
  transcriptional detection is still run (up to 20 donors per capture) [Neavin 2024].

#### Changed

- `SC-DATA-001`: `adata.uns["ambient_correction"]` records the method and version behind `counts_ambient_corrected`.
- `SC-DATA-004`: the `counts` row covers the co-expression review; *Why* cites [Meier 2026] and states that, with SoupX
  or decontX, the corrected layer is created after doublet removal.
- §4 introduction: order of the QC steps with CellBender and with SoupX or decontX.
- `SC-QC-001`: *Why* adds that CellBender is the only compared method that models doublets; *Deviate when* adds decontX
  for data without the raw matrix, and both SoupX and decontX run after doublet removal.
- `SC-QC-010`: step 1 on `counts` with SoupX or decontX; step 3, co-expression measured on `counts`; *Note* corrected:
  [Neavin 2024] compared both combination rules.
- `SC-QC-011`: the recipe runs scDblFinder through a script, handles Scrublet thresholds and checks the input layer.
- `SC-REP-003`: report the ambient-correction method, the layer read by doublet detection and the Scrublet thresholds.
- §16: doublet tools updated.

### SAMPLE_IDENTITY_GUIDELINES.md [2.3.0]

#### Changed

- `ID-POOL-001`: with genotypes, Demuxalot with refined genotypes (combined with Dropulation when more than one tool can
  be run); without genotypes, vireo above 20 donors or as the only tool, souporcell with vireo otherwise; combined
  calls require more than half of the tools to call a singlet [Neavin 2024]; demuxlet as a deviation.
- `ID-POOL-009`: genotype-free demultiplexers are interchangeable for labelling, not for singlet and doublet calls.
- §9: demultiplexing tools updated.

### OMICS_REFERENCES.md

- Two references: [Meier 2026] (preprint) and [Yang 2020] (DecontX).

### recipes/ [0.4.0]

#### Changed

- `doublets`: `detect_doublets` runs the detectors named in `detectors` (default Scrublet and scDblFinder, the latter
  through the new `scdblfinder.R`; DoubletDetection optional, imported only when used); manual Scrublet thresholds per
  capture (`scrublet_thresholds`); a failed automatic threshold raises, or marks Scrublet as not evaluated for that
  capture (`on_scrublet_failure`), instead of being recorded as zero doublets; simulated Scrublet scores stored in
  `uns["doublets"]["scrublet"]`; new columns `doublet_n_evaluated` and `doublet_n_calls`; `combine_calls` takes two or
  more call vectors; `doublet_removal_mask` adds genotype doublets (`genotype_key`).
- `doublets`: new `ambient_method_of_layer`; `detect_doublets` and `doublet_cluster_review` reject
  `counts_ambient_corrected` when `uns["ambient_correction"]` names SoupX or decontX or names no method, and warn on
  layers other than `counts` and `counts_ambient_corrected`; `doublet_cluster_review` warns when a SoupX or decontX
  layer already exists (the first clustering must not use it). The per-capture summary reports `input_layer` and
  `ambient_method`.
- CI: R-backed job installs scDblFinder and SingleCellExperiment; the wheel check includes `scdblfinder.R`.
- `pyproject.toml`: R requirements list scDblFinder and SingleCellExperiment.

## 2026-10-26 (agentic guidelines)

### AGENTIC_GUIDELINES.md [1.0.0]

#### Added

- New guide (prefix `AGT`): how agents scope, verify, report, delegate and hand over work. Proportionality (§1);
  scope and main risks before work (§2); evidence before reasoning: read rather than recall, look up what cannot be
  placed, trace derived material to primary sources (§3); one honest refutation attempt before committing (§4);
  verification against the intended outcome, finished runs are not results, no loosening of criteria (§5); bounded
  universal and negative claims, regenerated numbers, kinds of evidence (§6); questions are not change requests,
  decisions put so they can be answered, corrections recorded at the narrowest scope (§7); unattended batches
  under a written brief (§8); delegation to subagents (§9); confidential and licensed material (§10); handoffs
  between sessions (§11); convergence of revision loops and idea triage (§12); what to record in
  `PROJECT_CONTEXT.md` (§13).
- Adapted in part from the Co-Scientist toolkit (Shocklab, University of Cape Town,
  <https://github.com/shocklab/co-scientist-toolkit>, CC BY 4.0): `guidance/CLAUDE-starter.md`,
  `guidance/paper-CLAUDE.md`, `guidance/handoff-CURRENT.md` and the skills `fable-mode`, `pre-register`,
  `convergence-check`, `decision-page` and `claim-fact-checker`.
- The working-process rules `CODE-AGENT-001` to `CODE-AGENT-007` stay in `CODING_GUIDELINES.md` §25; the new guide
  refers to them and does not repeat them.

### CODING_GUIDELINES.md [3.5.0]

#### Changed

- §2 (documentation set): the `AGENTS.md` template lists `guidelines/AGENTIC_GUIDELINES.md` after this file;
  handoff files in `handoffs/` added to the optional documents.
- `CODE-USE-008`: prefix `AGT` added to the list of guide prefixes.
- §25 (working process): points to `AGENTIC_GUIDELINES.md`. §26 (related guidelines): lists it, to be copied into
  every project developed with agents.

### STATISTICS_REFERENCES.md

- [Si 2025] (ideation-execution gap; arXiv preprint), section L; cited by `AGENTIC_GUIDELINES.md` §12.

### Repository

#### Changed

- `tools/rule_ids.py`: prefix `AGT` and its topics.
- `README.md`: contents table, copy example and licence note with the attribution of the adapted text.

## 2026-10-24 (repository layout)

### CODING_GUIDELINES.md [3.4.0]

#### Changed

- `CODE-USE-001`: in a project, the reference files the guides cite go to `guidelines/references/` (previously next
  to the guides in `guidelines/`); upstream, guides and site profiles are under `guidelines/` and reference files
  under `references/`. §2 (documentation set) and §26 (related guidelines) updated accordingly.

#### Fixed

- `CODE-DL-010` *Why*: line wrapping.

### Repository

#### Changed

- Guides moved to `guidelines/`, site profiles to `guidelines/hpc_sites/`, reference files (`.md`, `.bib`) to
  `references/`; contents unchanged, so their versions do not change. `README.md`, `CHANGELOG.md`,
  `RULE_IDS.tsv`, `tools/` and `recipes/` stay at the root; `RULE_IDS.tsv` still names guides by file name.
- `tools/rule_ids.py`, `tools/check_guides.py`, `tools/check_versions.py` read the new folders;
  `tools/check_versions.py` treats a guide moved without changes as unchanged.
- `README.md`: contents table and *Use in a project* (with a copy example) follow the new layout.

## 2026-10-24 (continuous integration; agent working process)

### CODING_GUIDELINES.md [3.3.0]

#### Changed

- `CODE-AGENT-001`: what counts as an ambiguous request (vague instruction, a term naming more than one thing,
  unstated scope); resolve first what the project answers; one focused question per decision, with options and a
  recommendation; a clear assumption is stated in the reply next to the result it affects, and in the decisions log
  if it outlives the task; no irreversible work under an unconfirmed assumption; *Why*, *Trade-off* and *Deviate
  when* (unattended runs) added.
- `CODE-AGENT-002`: refers to `CODE-AGENT-001`.

### Repository

#### Added

- CI (`.github/workflows/ci.yml`): pre-commit hooks and version check on every push and pull request; Python recipe
  tests (3.11, 3.12), installation from the built wheel and R-backed tests, each only when the change needs it
  (`tools/ci_scope.py`); every job weekly and on demand.
- `.pre-commit-config.yaml`: line endings, YAML/TOML, large files (`CODE-PROV-002`), private keys, ruff, shellcheck,
  rule identifiers, guide checks and `tools/check_versions.py`.
- `tools/check_versions.py`: a changed guide MUST bump its version and have a `### <file> [<version>]` entry here
  (`CODE-USE-007`). `tools/ci_scope.py`: selects the test suites a change needs.
- `.gitattributes`: LF line endings on every platform.
- Pytest marker `r` for R-backed tests; with `RECIPES_REQUIRE_R=1` a skipped R-backed test fails.

#### Fixed

- `tools/rule_ids.py`, `tools/check_guides.py`: read and write UTF-8 with LF line endings on every platform (on
  Windows they wrote CRLF and depended on the locale encoding).
- Recipes 0.3.1: `pyarrow` is a dependency (`polars.DataFrame.to_pandas()` needs it; two bulk tests failed in a clean
  environment).
- `README.md`, *Development*: describes the CI and pre-commit that now exist.

## 2026-10-23 (proposals from the snRNA-seq reprocessing project on DIPC Hyperion)

### CODING_GUIDELINES.md [3.2.0]

#### Added

- `CODE-DL-009`: waits inside download jobs are bounded and counted in the time request; the transfer time is sized
  from throughput measured on the nodes that run the jobs, plus the back-off of `CODE-DL-005`, and grows with the
  attempt number.
- `CODE-DL-010`: order of transfer methods per repository (ENA, SRA-only runs, Synapse, EGA, other HTTPS sources) and
  how each is verified.

#### Changed

- `CODE-DL-001`: now an explicit MUST that covers every code path yielding a file (resume, retry, multi-connection
  transfer, file already present); the pipeline compares checksums itself and records observed and expected values
  and the method; a file without a published checksum fails unless a container integrity check (SRA) is run or the
  acceptance is recorded with its reason; URL and checksum tables are matched one to one.
- `CODE-DL-006`: the connection budget counts files in parallel times connections per file, per archive and source
  address (3–4 by default, up to about 8 with measured low per-connection throughput); *Why* added.

### HPC_GUIDELINES.md [1.3.0]

#### Changed

- `HPC-FLOW-006`: CRAM version and profile are set explicitly and chosen by the project's priority: CRAM 3.0 for
  compatibility with readers without CRAM 3.1 support (htsjdk before 4.3.0, GATK before 4.7.0.0); CRAM 3.1 `normal`
  as the default once every reader is known to read 3.1; CRAM 3.1 `archive` to minimise volume, after measuring
  region extraction. A converted file is read once with the oldest reader in use; profile and writing tool are
  recorded in provenance. *Why* notes that the default output version depends on the writer (samtools/htslib 1.22,
  htsjdk 5.0.0) and cites [Bonfield 2022].

### OMICS_REFERENCES.md

- [Bonfield 2022] (CRAM 3.1), new subsection *File formats*; `HPC_GUIDELINES.md` listed among the guides it serves.

### hpc_sites/DIPC_HYPERION.md

- §8: download throughput from compute nodes (ENA with `aria2c` and `wget`, SRA `prefetch`), one size-correct file
  with a wrong MD5, and download jobs timing out while waiting inside the job.

## 2026-10-18 (proposals from the snRNA-seq project on DIPC Hyperion)

### HPC_GUIDELINES.md [1.2.0]

#### Added

- `HPC-FLOW-006`: alignments that later questions may need are archived as CRAM 3.0 against the exact mapping
  reference (record count checked, reference and removed tags in provenance) instead of being deleted; region BAMs
  are re-extracted from the CRAMs when the list of regions changes.

#### Changed

- `HPC-BATCH-005`: "before BAMs are deleted" now covers conversion to CRAM (`HPC-FLOW-006`).

### SCRNASEQ_GUIDELINES.md [3.2.0]

#### Added

- `SC-QUANT-005`: archived droplet alignments keep `CB`/`UB` and the gene and mapping tags; the raw barcode tags
  (`sS`, `sQ`, `CR`, `UR`) MAY be dropped when the FASTQs stay retrievable (pilot: 3.63 → 1.99 GB per library).

### RNASEQ_BULK_GUIDELINES.md [3.2.0]

#### Added

- `BULK-QUANT-005`: archived genome alignments keep the tags downstream steps read (`NH`, `HI`, `AS`, `nM`, `XS`,
  `RG`; `RX`/`MI` with UMIs) and MAY drop raw UMI tags (`OX`, `QX`); the transcriptome-projected BAM is not archived.

### SAMPLE_IDENTITY_GUIDELINES.md [2.2.2]

#### Fixed

- `ID-GENO-003`: IBS0 and IBS2 are numbers of sites (somalier `ibs0`, `ibs2`, out of `n`), not proportions; divide by
  `n` to compare pairs.

### SAMPLE_IDENTITY_GUIDELINES.md [2.2.1]

#### Changed

- `ID-GENO-001` *Trade-off*: fingerprints can also be extracted later from archived CRAMs (`HPC-FLOW-006`).

## 2026-10-17 (proposals from a bulk RNA-seq project on DIPC Hyperion)

### CODING_GUIDELINES.md [3.1.0]

#### Added

- §13, new subsection *Downloads from public archives* (`CODE-DL-001`–`008`): checksum verification; whole-unit
  retries, never client retries into a pipe; record-by-record validation of streamed reads; redirects treated as
  failures for archives that do not redirect; back-off over minutes; few concurrent connections per archive; a
  validated, tracked run table; testing downloads from the nodes that run them.
- `CODE-LANG-004`: `set -E` and an `ERR` trap reporting line, command and exit code; no discarded STDERR on commands
  whose failure aborts the script.
- `CODE-PROV-002`: *Deviate when* for small derived tables tracked in git, with their regeneration script.

#### Changed

- `CODE-USE-001`, §2 (documentation set and `AGENTS.md` template): copied guidelines live in `guidelines/` at the
  project root (harmonizes the unversioned edit of commit `3585824` with the template and `README.md`);
  `AGENTS.md`, `PROJECT_CONTEXT.md` and `README.md` stay in the root.
- `CODE-USE-008`: prefix list includes `HPC`.

### HPC_GUIDELINES.md [1.1.0]

#### Added

- §2, subsection *Datasets larger than the work area* (`HPC-BATCH-001`–`006`): batches sized to a space budget,
  footprint calibrated on a pilot, stage markers, validation before deletion (MUST), extraction of what needs an
  intermediate before deleting it, `--dependency=singleton`.
- `HPC-WF-005` parameters in a tracked `-params-file`; `HPC-WF-006` prebuilt images with Apptainer
  (`-profile singularity` for nf-core).
- `HPC-FLOW-001`: *Deviate when* for large read-only references read from `ARCHIVE`, after measurement.

#### Changed

- `HPC-ENV-003`: `NXF_HOME` among the caches; caches written by jobs must be writable from compute nodes.
- `HPC-JOB-001`: `set -Eeuo pipefail` and `ERR` trap. `recipes/hpc/job.slurm` updated; `recipes/hpc/sites/hyperion.env`
  falls back to `WORK` when `/lscratch` is absent and sets `NXF_HOME`.
- `hpc_sites/DIPC_HYPERION.md`: §8, observations on the cluster (Nextflow version and Java, `NXF_HOME`, nf-core
  profile, `/data` read times, quota commands, network address of compute nodes, `/lscratch`, group partitions,
  `/dipc` → `/home`).

### SEX_INFERENCE_GUIDELINES.md [2.1.0]

- `SEX-MARK-001`: *TSIX* no longer an optional marker (barely detected in adult tissue; antisense to *XIST*).
- `SEX-MARK-002`, `SEX-MARK-003`: *TXLNGY* among brain MSY genes; *TXLNG/TXLNGY* among homolog pairs.
- `SEX-COUNT-003`: expected informative reads with gene-body counting (hundreds to thousands); screening reads
  MAY be streamed, with validation and the caveat that the first reads are not a random sample.
- `SEX-COUNT-005` (new): marker counting MUST use the library's strandedness.
- `SEX-LOY-001`: comparison across a donor's samples.

### RNASEQ_BULK_GUIDELINES.md [3.1.0]

- `BULK-RQC-004` (new): per-sample strandedness from a screening alignment (STAR `GeneCounts`), with the caveat that
  its fraction is lower than Salmon's and tissue-dependent, so Salmon cut-offs are not transferable.

### SAMPLE_IDENTITY_GUIDELINES.md [2.2.0]

- `ID-DUP-004` (new): re-deposited libraries, processed once, with a few pairs kept as positive controls.
- `ID-DUP-005` (new): metadata discordance within duplicate pairs is flagged and resolved in the decisions log.

### Not adopted

- Reference ranges of sex markers from a single cohort (one depth, tissue and protocol) as guide content: thresholds
  stay data-driven (`SEX-THR-001`); the values can serve as an example in the future `recipes/sex/` documentation.
- "MUST NOT follow redirects" for every download: adopted only for archives that serve files without redirection,
  because several services (signed cloud-storage URLs, data repositories) redirect by design.
- `SAMPLE_IDENTITY`: re-deposits as duplicates "by default" without confirmation; adopted as nomination plus
  positive controls.

## 2026-10-16

### HPC_GUIDELINES.md [1.0.0]

#### Added

- New guide for shared clusters with Slurm (40 rules, prefix `HPC`): storage roles (`CODE`, `WORK`, `ARCHIVE`,
  `NODE`) with the same path `<root>/$USER/<repo>` on every filesystem, role variables from a tracked site file,
  repository links; staging and promotion with manifests; no-backup assumption; Apptainer images from tracked
  definitions; job conventions (`--export=NONE`, `--no-requeue`, measured resources, arrays with throttle,
  idempotent tasks); workflow managers; small files and node-local scratch; provenance; rules for agents on
  login nodes and for mass submission or deletion.
- Site profile `hpc_sites/DIPC_HYPERION.md` (checked against the DIPC documentation on 2026-10-16): filesystems and
  quotas, general partitions and QoS (further ones can be granted per group), GPU constraints, modules.
- Recipes `recipes/hpc/` (`setup_storage.sh`, `stage.sh`, `promote.sh`, `load_site.sh`, `job.slurm`,
  `sites/local.env`, `sites/hyperion.env`) with tests in `recipes/tests/test_hpc_scripts.py`.

### CODING_GUIDELINES.md [3.0.1]

#### Changed

- §26 (related guidelines) lists `HPC_GUIDELINES.md`.

### Tools

- `tools/rule_ids.py`: prefix `HPC` and its topics. `tools/check_guides.py`: also checks cross-references and
  recipe paths in `hpc_sites/*.md`, and recipe paths ending in `.sh`, `.slurm`, `.env`.

### SCRNASEQ_GUIDELINES.md [3.1.0]

#### Changed

- `SC-QUANT-001`: the main matrix for nuclei (and for cells when introns are counted) is `GeneFull_Ex50pAS`
  instead of `GeneFull` (`--soloFeatures Gene GeneFull_Ex50pAS Velocyto`, STAR ≥ 2.7.10a). `GeneFull` treats any
  overlap with another gene's locus as ambiguity, so genes nested in introns of other genes on the same strand lose
  their counts; `GeneFull_Ex50pAS` assigns reads that are more than 50% exonic in one gene to that gene. `GeneFull`
  remains an optional comparison layer. MINOR: the rule keeps its scope (full-gene counting for nuclei) and
  refines the counting option.
## 2026-10-17 (labelling of single-cell pools)

Prompted by reprocessing public pooled snRNA-seq (Masrori et al. 2025, Nat Neurosci,
doi:10.1038/s41593-025-02075-1), where donors were assigned to freemuxlet clusters by matching to
per-patient bulk RNA-seq, and per-cell labels were only available in a SCope loom.

### SAMPLE_IDENTITY_GUIDELINES.md [2.1.0]

#### Added

- §6: order of evidence for labelling clusters (author labels, genotype references of the same donors from
  other data, sex in XX+XY pools, unnamed individuals); per-cluster fingerprints MUST be stored before BAM
  deletion; acceptance conditions for cluster-to-donor matches; unlabelled clusters of mixed-condition pools
  MUST NOT enter condition comparisons; genotype-free demultiplexers interchangeable on common transcribed variants.

### META_ANALYSIS_GUIDELINES.md [2.1.0]

#### Added

- §10: when reprocessing public pools, re-run demultiplexing, compare with author assignments, look for labels in
  processed objects and browser exports, and record dependence on undeposited reference data.

## 2026-10-15 (external review integrated; rule identifiers)

Changes after an external review of commit `97ae0ce`. Each code finding has a regression test in
`recipes/tests/test_review_regressions.py`.

### All guidelines [MAJOR]

- **Stable rule identifiers** (`PREFIX-TOPIC-NNN`, e.g. `SC-QC-004`) on every rule, with the registry
  `RULE_IDS.tsv` (563 active rules) and `tools/rule_ids.py` (`assign`, `check`). Overrides now refer to rules by
  identifier (`CODE-USE-008`, `CODE-PROJ-008`); existing overrides that point to section numbers should be rewritten
  with identifiers. Versioning redefined (`CODE-USE-007`): renumbering sections is no longer MAJOR.
- Key words: MUST reserved for checkable validity conditions; a rule without a key word has the force of SHOULD
  (header of every guide). MUST rules whose *Deviate when* described cases outside their scope now say *Scope*
  (`SEX-WHY-001`, `STAT-DES-004`, `STAT-MOD-007`); `CODE-LANG-004` (shellcheck) is SHOULD; `ID-POOL-001` covers
  hashtag pools.
- `LICENSE` (MIT) for the whole repository.

### SEX_INFERENCE_GUIDELINES.md [2.0.0]

#### Changed (MAJOR: a rule reversed)

- §6 "within a donor, all samples MUST agree; discordance indicates a swap" replaced by: discordance MUST trigger
  review and MUST NOT by itself trigger reassignment; other explanations (mosaic loss of Y, pathology, quality,
  transplantation) listed. Expression calls are screening results; a complement is confirmed only with DNA.
- §2 *XIST* limits (XXY, some tumours of male patients); the homolog ratio cancels shared scale factors, not
  differential effects of tissue or quality.
- §3, §5 depth, minimum reads and ratio thresholds are starting values that MUST be calibrated.
- §4 single routing rule (SHOULD when sex-chromosome or PAR genes are analysed or sex is a variable; uncertain calls to
  the XY reference), shared with RNASEQ_BULK §2.

### DECONVOLUTION_GUIDELINES.md [2.0.0]

#### Changed (MAJOR: a rule reversed)

- §3 "linear scale, not log" replaced by "use the input scale each method documents" (hspe takes log-scale input);
  normalization only as each method requires (Bisque and BayesPrism take raw counts).
- §1 the estimand depends on the method (RNA fraction, cell proportion, fraction of reads); method contract table.
- §4 agreement between methods is necessary, not sufficient (shared biases); §5 validation adds bias per cell type,
  abundance range and an incomplete reference; §8 aligned.

### STATISTICS_GUIDELINES.md [2.0.0]

- §10 exchangeability is a property of the design; permuting within strata does not preserve associations with
  other covariates; two-sided permutation p-values with the SciPy convention; Monte Carlo uncertainty of permutation
  frequencies.
- §7 Bonferroni is valid under any dependence (union bound); FDR is an expectation; p-value histograms: a peak near 1
  can come from conservative or discrete tests.
- §3 Student vs Welch as models; Mann-Whitney as the score test of the proportional-odds model; rank tests stated as
  $P(X>Y)$ hypotheses; ANCOVA limited to randomized before/after comparisons; Wald/LRT/score disagreement needs a
  method for the cause (Firth, parametric bootstrap, exact), not a switch to the LRT; beta regression support (0, 1).
- §1 low power and false positives qualified by significance level and proportion of true effects.

### SCRNASEQ_GUIDELINES.md [3.0.0]

- §1.1 table of the layer each step reads (`counts` for QC and doublets; ambient-corrected counts downstream).
- §2 donor minimums are planning minimums; aggregate to the donor only when it contributes to one level of every
  compared factor; §10 aggregation unit defined by the design.
- §4.2 scaled MAD defined (5 scaled = 7.41 unscaled); non-finite metrics and MAD = 0 handled explicitly; panels.
- §6 PCA recomputed instead of truncating the proposal; "no reproducible partition" as an outcome; check runs on the
  embedding used for clustering; removed "extra PCs add little noise"; stability is not biological validity.
- §7 the Harmony benchmark described with its scope.

### RNASEQ_BULK_GUIDELINES.md [3.0.0]

- §8 permutation check renamed global-null diagnostic, with exchangeability and Monte Carlo uncertainty; it does not
  establish FDR control under alternatives.
- §7 residual PCs described as exploratory, not qSVA/RUV/SVA; §2 routing deferred to SEX_INFERENCE §4; §1 replicate
  minimum is a planning default.

### META_ANALYSIS_GUIDELINES.md [2.0.0]

- §2 independence between studies (shared donors, reused controls, re-deposited data) checked before combining.
- §3 unshrunken log fold changes and their SE; harmonized estimands.
- §5 prediction interval only for $k \ge 3$, imprecise with few studies.
- §9 harmonic mean p-value: asymptotically exact procedure, approximate FWER control.

### SPATIAL_GUIDELINES.md [2.0.0]

- §1 standard Visium vs Visium HD geometry; enrichment universe = eligible panel genes. §4 scRNA-seq defaults that
  do not apply to panels (mitochondrial and nuclear filters, 2,000 HVGs).

### SAMPLE_IDENTITY_GUIDELINES.md [2.0.0]

- §7 sex mismatch with matching genotype: review; correct the annotation only with independent evidence.

### CODING_GUIDELINES.md [3.0.0]

- Header: MUST reserved for checkable validity conditions; SHOULD for defaults; scope of *Deviate when*.
- §0 precedence between domain guidelines; adopted guides and versions listed in *Overrides*.
- §7 aggregates may combine disjoint groups of decomposable statistics; §14 installed library code locates its data
  with `importlib.resources`; §15 bit-identical results not required, random draws identical and floating-point
  results within a stated tolerance; §21 and §26 vendoring of recipes allowed with dependencies, tests, license and
  commit; §26 recipes MAY exist, coverage in `recipes/README.md`; FIGURE_GUIDELINES marked as planned.

### STATISTICS_REFERENCES.md

- Explicit bold keys (`[Author Year]`) for all 88 references, as in OMICS_REFERENCES.md.

### recipes/ [0.2.0]

#### Fixed

- `pseudobulk`, `abundance`: covariates keep their dtype (numeric covariates are slopes); missing values rejected;
  report lists absent and below-threshold combinations; empty results keep the schema; abundance accepts a sample
  manifest (samples without cells flagged, not analysed).
- `stats.permutation`: non-finite statistics rejected; SciPy two-sided convention; Clopper-Pearson bound.
- `doublets`: co-expression measured per cell (a cluster of mixed singlets is no longer removed); enrichment against
  capture-specific call rates; DoubletDetection ambiguous calls kept as `ambiguous`; detector parameters reported.
- `qc`: MAD = 0 and non-finite values reported (`not_evaluated_mad_zero`, `qc_invalid`, `qc_fail`); optional
  absolute mitochondrial limit; panels without mitochondrial genes.
- `normalization`: size factors validated (finite, positive, one per cell); median factors no longer re-centred to
  the mean (now equal to `normalize_total(target_sum=None)`); R script located as package data; unique run
  directories.
- `pc_robustness`: proposal not truncated; status `recompute_pca`.
- `deseq2`: filter ignores unused categories; exact coefficient names; designs with interactions rejected for
  shrinkage; count validation (`allow_non_integer` only for lengthScaledTPM).
- `hidden_factors`: rank checks with tolerance; aligned factors; k range validated; documented as exploratory.
- `fdr_calibration`: global-null diagnostic with exchangeability caveats, adjusted p-values validated, Monte Carlo
  bound, distinct permutations counted.
- `marker_annotation`: contradictory signs rejected; ties and unscored cells labelled; index alignment checked.
- `gene_ids`: rule names validated; deterministic choice among duplicated IDs; warning for non-Ensembl IDs.
- `_clustering`: Jaccard from the contingency table; stability reports `n_present` and `not_assessed`.
- R scripts: `--overwrite` required to replace outputs, atomic writes, provenance file.

#### Added

- Packaging: setuptools build with R scripts as package data; extras `scrnaseq`, `bulk`, `dev`; line length 99 as in
  CODING §17.
- Test of pydeseq2 against R DESeq2 (`recipes/tests/r/deseq2_reference.R`); `recipes/README.md` coverage table.
- `tools/check_guides.py` (citation keys, cross-references, recipe paths, versions); CI workflow with Python, R and
  wheel-installation jobs; repository `README.md`.

## 2026-10-14 (third release of the day)

### SCRNASEQ_GUIDELINES.md [2.1.0]

#### Added

- §3 STARsolo as the default mapper and gene-level quantifier, with parameters to reproduce Cell Ranger (≥ 4)
  cell calling (`EmptyDrops_CR`), `Gene` for cells and `GeneFull` for nuclei, and `Velocyto` output for the
  spliced/unspliced/ambiguous layers. Isoform-level work: Salmon preferred over alevin, and only with full-length or
  long-read data.
- §6 detailed procedure to test the robustness of the number of PCs ($p \pm 5$, ARI and per-cluster Jaccard), with
  the reference implementation `recipes/scrnaseq/pc_robustness.py`.
- §8 number of subsampling iterations by dataset size (10 / 5 / 1) and reference implementation
  `recipes/scrnaseq/clustering_stability.py`.

#### Changed

- §1.3 the `var` index is the stable Ensembl ID without version; the versioned ID is kept in
  `var["gene_id_version"]`.
- §4.1 CellBender runs on the raw STARsolo matrix and its calls are compared with `EmptyDrops_CR`; the nuclear
  fraction is computed from the STARsolo `Velocyto` layers.
- §8 resolution grid 0.1–2.0; stability reading made explicit for the interval [0.5, 0.75).
- §5 pooled size factors in Python with `scranPY` (sfortma2/scranPY, pinned commit) instead of the Bioconductor
  `scranpy`, which has no pooled size factors; R scran kept as cross-check.
- §4.3 citation fixed: DoubletDetection is [Gayoso 2020]; [Wolock 2019] is Scrublet.
- Links to the recipes of §1.3, §4, §5, §9, §10 and §11.

### RNASEQ_BULK_GUIDELINES.md [2.1.0]

#### Added

- Links to the recipes of §4 (count import), §5 (filter, length bias), §7 (hidden factors and $k$ sensitivity) and §8
  (pydeseq2 wrapper, FDR calibration by permutation).
- §8 note: `pydeseq2` 0.5 has no likelihood-ratio test; use DESeq2 in R.

### CODING_GUIDELINES.md [2.3.0]

#### Added

- §26 *Recipes*: use the linked reference implementation instead of re-implementing; adapt through parameters;
  changes of logic are recorded as overrides.

### All other guidelines [PATCH]

STATISTICS_GUIDELINES.md [1.1.1],
SPATIAL_GUIDELINES.md [1.1.1], META_ANALYSIS_GUIDELINES.md [1.1.1], SEX_INFERENCE_GUIDELINES.md [1.0.1],
SAMPLE_IDENTITY_GUIDELINES.md [1.0.1], DECONVOLUTION_GUIDELINES.md [1.0.1].

#### Changed

- Acronyms expanded at their first occurrence in every guideline, including those listed above (e.g. RUV, RIN, qSVA, LOY, VST, TMM). No rule changed.

### recipes/ [0.1.0]

#### Added

- Reference implementations with tests on synthetic data (`pytest`, 42 tests; R-dependent tests are skipped
  without R):
  - `recipes/common/gene_ids.py`;
  - `recipes/scrnaseq/`: `pc_robustness.py`, `clustering_stability.py`, `qc.py`, `doublets.py`,
    `normalization.py` (+ `scran_size_factors.R`), `marker_annotation.py`, `pseudobulk.py`, `abundance.py`;
  - `recipes/bulk/`: `counts_io.py`, `tximport_lengthscaled.R`, `deseq2.py`, `length_bias.py`,
    `hidden_factors.py`, `fdr_calibration.py`;
  - `recipes/stats/permutation.py`.
- `pyproject.toml` with dependencies, pytest and ruff configuration.
- STATISTICS_GUIDELINES.md §10 links `recipes/stats/permutation.py` (PATCH).
- OMICS_REFERENCES.md: two software records, [Fortmann 2023] (scranPY) and [Gayoso 2020] (DoubletDetection).

## 2026-10-14 (second release of the day)

### SEX_INFERENCE_GUIDELINES.md, SAMPLE_IDENTITY_GUIDELINES.md, DECONVOLUTION_GUIDELINES.md [1.0.0]

#### Added

- Three new guidelines, based on a literature review summarized in `REVIEW_DECISIONS.md`.

### SCRNASEQ_GUIDELINES.md [2.0.0]

#### Added

- Rationale blocks (*Why*, *Trade-off*, *Deviate when*) for every non-obvious rule.
- §1.1 named layers instead of `adata.raw`; §1.3 handling of Ensembl IDs and symbols in marker dictionaries.
- §2 single-donor designs and several samples per donor.
- §3 gene-level quantification with spliced/unspliced/ambiguous layers.
- §4.1 nuclear fraction from USA layers; §4.3 two doublet detectors (Scrublet and DoubletDetection) with consensus
  and union columns, flagged first and removed after a first clustering.
- §6 procedure to choose the number of PCs; §8 stability-based choice of clustering resolution.
- §9 annotation with marker dictionaries (CellAssign, decoupler); §11 differential abundance in detail.
- §12 cell-cell communication as its own section; §13 trajectories, CellRank 2 kernels, PAGA and velocity caveats.

#### Changed

- §4.1 CellBender is the default for cell calling and ambient RNA (SoupX as alternative).
- §4.2 mitochondrial genes identified by chromosome, not by prefix.
- §5 scran pooled size factors (or median-based `normalize_total`) instead of a fixed target sum.
- §7 Harmony as default, scVI/scANVI as second opinion.
- Sections renumbered (MAJOR).

### RNASEQ_BULK_GUIDELINES.md [2.0.0]

#### Added

- Rationale blocks for every non-obvious rule.
- §4 quantification in detail: `star_salmon`, Salmon `--seqBias --gcBias --numGibbsSamples 20`, tximport modes
  (`lengthScaledTPM` for `pydeseq2`).
- §5 sample-specific gene length bias; §6 VST as default transformation.
- §7 known and hidden factors: qSVA, RUV, SVA and PCA with criteria and number of factors.
- §9 transcript-level analyses with inferential replicates; §10 enrichment biases, camera and decoupler footprints.

#### Removed

- Sex check (moved to `SEX_INFERENCE_GUIDELINES.md`) and deconvolution (moved to `DECONVOLUTION_GUIDELINES.md`).

### CODING_GUIDELINES.md [2.2.0], STATISTICS_GUIDELINES.md [1.1.0], SPATIAL_GUIDELINES.md [1.1.0], META_ANALYSIS_GUIDELINES.md [1.1.0]

#### Added

- Expanded rationale for rules whose justification was implicit or terse; no rule changed and no section renumbered.
- CODING §9: rule documents give each non-obvious rule its rationale; §26 lists the new guidelines.
- SPATIAL §7 links to `DECONVOLUTION_GUIDELINES.md`.

### OMICS_REFERENCES.md

#### Added

- 112 new Crossref-verified references (249 in total).

#### Changed

- Keys renamed to resolve collisions: `Love 2016` → `Love 2016a`, `Zhao 2021` → `Zhao 2021a`.

## RNASEQ_BULK_GUIDELINES.md, SCRNASEQ_GUIDELINES.md, SPATIAL_GUIDELINES.md, META_ANALYSIS_GUIDELINES.md

### [1.0.0] - 2026-10-14

#### Added

- First versions of the four omics guidelines (bulk RNA-seq; single-cell and single-nucleus RNA-seq; spatial
  transcriptomics for Visium, Xenium and MERFISH; general and omics meta-analysis).
- Companion `OMICS_REFERENCES.md` (137 Crossref-verified references with notes from their abstracts) and
  `OMICS_REFERENCES.bib`.

## STATISTICS_GUIDELINES.md (patch)

### [1.0.1] - 2026-10-14

#### Changed

- References to `RNASEQ_GUIDELINES.md` replaced by the new guideline names (§0, §3.2, §13).

## CODING_GUIDELINES.md (patch)

### [2.1.1] - 2026-10-14

#### Changed

- §2 (documentation set) and §26 (related guidelines) list the new guideline and reference files.

## STATISTICS_GUIDELINES.md

### [1.0.0] - 2026-10-13

#### Added

- First version: design, exploration, model choice, hierarchical data, batch effects, circular
  analysis and leakage, multiple testing, effect sizes, enrichment, resampling, optional
  Bayesian analysis, reporting checklist, Python implementations and glossary.
- Companion `STATISTICS_REFERENCES.md` (88 Crossref-verified references and practitioner
  sources) and `STATISTICS_REFERENCES.bib`.

## CODING_GUIDELINES.md

### [2.1.0] - 2026-10-13

#### Added

- `AGENTS.md` as a required entry-point file, with template; `CLAUDE.md` bridge for agents
  that do not read `AGENTS.md` (§2, documentation set).
- Optional `LICENSE`, `CITATION.cff` and `CHANGELOG.md` for published repositories (§2).
- *Overrides* section of `PROJECT_CONTEXT.md` records the adopted guideline versions (§2).
- Semantic versioning rules for guideline files (§0, versioning).
- Bash rules: 100-line limit before rewriting in Python, `$(…)`, `[[ … ]]`, `main` function,
  mandatory `shellcheck` (§3, languages and tooling).
- R style: tidyverse style guide, `styler`, `lintr` (§3).
- Function-length signal (~40 lines) and comprehension complexity limit (§4, principles).
- Short names allowed for notation from a cited reference paper (§6, naming).
- Self-contained comments and documents: state the reason, not the development history; no
  commented-out code; `TODO` format; minimal and current documentation (§9, documentation).
- Markdown rules: single H1, unique ATX headings, fenced code with language, `$...$` and
  `$$...$$` for equations, descriptive cross-references (§9).
- No `assert` for input validation, no mutable default arguments, `with` for resources,
  avoid power features, precise error messages with `{value=}` (§10, robustness).
- `is None` checks instead of truthiness (§11, numerical code).
- Runnable-from-fresh-clone requirement; scripts use `main()` with `__name__` guard (§14,
  configuration and paths).
- Avoid mutable global state (§20, side effects).
- Commit message format (50/72), one logical change per commit, user approval before
  committing and pushing (§23, version control).
- `shellcheck` in pre-commit and validation (§17, §24).

#### Changed

- f-strings are used for all interpolation, including `logging` calls; ruff `G004` is
  disabled (§17, style).
- Project root resolved from `pyproject.toml`, with `PROJECT_ROOT` as optional override;
  external data is linked into `data/` (§14).
- "Preserve existing behaviour" moved from §4 (principles) to §5 (changes to existing code).

#### Removed

- Untracked local configuration file for machine-specific settings (§14, §22, §23).

### [2.0.0] - 2026-10-13

#### Added

- First project-agnostic version: project-specific content moved to `PROJECT_CONTEXT.md`, with
  a required nine-section structure.
