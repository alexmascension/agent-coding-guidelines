# Code map: agent-coding-guidelines

This repository contains reusable instructions for agents, scientific reference implementations and tools that
check the instructions. Start with the part you want to change; there is no single application entry point.
Installation, supported domains and CI are described in [README.md](README.md).

## Start reading here

1. [Coding guidelines](guidelines/CODING_GUIDELINES.md): §0 explains adoption, precedence and stable rule IDs;
   §2 defines project documents; §4 and §22 cover readable Python and notebooks.
2. [Agentic guidelines](guidelines/AGENTIC_GUIDELINES.md): working scope, evidence and review, separate from
   code organization. Read a domain guide when modifying a scientific rule.
3. [Recipe index](recipes/README.md): locate the implementation of a procedure before editing it.
   For example, `recipes/scrnaseq/normalization.py` explains its public normalization functions in its
   opening docstring; `recipes/scrnaseq/layers.py` owns input-layer selection and output-layer protection.
   `recipes/common/workspace/` holds the exploration, notebook and run workflow: one module per command group
   (`research.py`, `notebooks.py`, `runs.py`, `data.py`, `project.py`, `session.py`) on top of `core.py`; `provenance.py`
   holds what runs record (environment, inputs, Slurm, external tools), `cli.py` the command line, and
   `__init__.py` re-exports the public names.
4. [Guide checker](tools/check_guides.py): start at `main`, then follow the relevant check.
   [Rule registry tool](tools/rule_ids.py): start at `main` for assignment versus validation.
5. [Tool tests](tools/tests/) and [recipe tests](recipes/tests/): locate the behaviour you are changing.

### Notebook project

For the [standalone example](recipes/notebook_project/README.md), edit the question and declared file edges
in `recipes/notebook_project/dvc.yaml`. The stage IDs survive notebook moves. Run
`python -m recipes.common.workspace notebooks index --write` from the example directory and review the generated
table. The checker reads declarations and local Markdown links; it does not execute notebooks. Use the clean clone
exercise for that and [the unit tests](recipes/tests/test_notebook_project.py) for structural and input failures.

## Responsibilities and dependency boundaries

| Location | Responsibility | Inputs / outputs |
|---|---|---|
| `AGENTS.md`, `PROJECT_CONTEXT.md` | Agent entry point and repo-level conventions/overrides | Read first by agents (`CLAUDE.md`/`GEMINI.md` point to `AGENTS.md`) |
| `guidelines/` | Normative rules, identified and versioned per guide | Copied verbatim into downstream projects |
| `references/` | Literature, adaptation notes and upstream tracking | Read by people and applicable validation tools |
| `templates/` | Starting points for project-specific documents | Adapted by the adopting project |
| `tools/rule_ids.py` | Assign/check identifiers | Reads guides; assignment rewrites guides and `RULE_IDS.tsv` |
| `tools/check_guides.py` | Check citations, cross-references, links, rule IDs, paths and metadata | Reads guides, docs, references and `RULE_IDS.tsv`; reports problems |
| `tools/check_versions.py` | Check guide version/changelog changes | Reads working tree and a Git base; reports problems |
| `tools/build_core.py` | Generate 2-level reading tiers: `CORE.md`, `ROUTER.md`, `<GUIDE>.router.md`, `<GUIDE>.compact.md` | Reads adopted guides and *Overrides*; writes `guidelines/routing/` (or `--check`) |
| `tools/lookup_rule.py` | Fetch one rule ID or guide section with line range | Reads `guidelines/*_GUIDELINES.md`; prints exact lines |
| `tools/ci_scope.py` | Select Python/wheel and R CI suites from changed files | Reads git diff and `recipes/` AST; prints `python=` / `r=` |
| `tools/check_sources.py` | Track upstream source repositories | Reads `references/SOURCE_REPOS.toml` and GitHub compare API |
| `recipes/` | Scientific implementations organized by domain | Typed data structures or documented file interfaces |
| `recipes/tests/` | Behavioural examples and regression checks | Synthetic fixtures; some tests require R |

The diagram is **tool → file it reads**, not execution order. Dotted arrows mark writes.
It covers guide maintenance only; it is not a complete graph of recipe imports.

```mermaid
flowchart LR
    R["tools/rule_ids.py"] --> G["guidelines/*.md"]
    R --> I["RULE_IDS.tsv (generated registry)"]
    R -. "assign writes" .-> G
    R -. "assign writes" .-> I
    C["tools/check_guides.py"] --> G
    C --> F["references/"]
    C --> I
    B["tools/build_core.py"] --> G
    B --> P["PROJECT_CONTEXT.md"]
    B -. "writes" .-> T["guidelines/routing/"]
    V["tools/check_versions.py"] --> G
    V --> L["CHANGELOG.md"]
    V --> H["Git base commit"]
    S["tools/check_sources.py"] --> SR["references/SOURCE_REPOS.toml"]
```

In words: rules are authored in the guides, the registry is generated from them, and the checkers independently
validate identifiers, references and version history. Do not edit the registry as an independent source of rules.

## A rule from edit to validation

`CODE-PROJ-010` in the coding guide defines the human reading route. `tools/rule_ids.py assign` records it as
an active rule associated with `CODING_GUIDELINES.md` in `RULE_IDS.tsv`. `check` verifies the registry agrees
with the guides. The version check compares the updated guide with Git and looks for its changelog heading.

From the repository root with Python 3.12+ and Git available:

```bash
python tools/rule_ids.py assign
python tools/rule_ids.py check
python tools/check_guides.py
python tools/check_versions.py --base HEAD
```

These checks return zero when valid; a successful run may print nothing. Assignment can modify files, so
inspect the diff afterwards. They verify document structure, not whether a scientific rule is correct or a
person understands it.

## Where to make common changes

| I want to… | Edit here | Check with | Hits (update / downstream) | Does not hit |
|---|---|---|---|---|
| Improve a guideline rule | `guidelines/<GUIDE>.md` | Four commands above | Guide version, `CHANGELOG.md`, `RULE_IDS.tsv`; downstream projects regenerate `guidelines/routing/` | Recipe code (unless procedure changed) |
| Adapt the reader's map template | `templates/CODE_MAP.template.md` | Inspect placeholders and links | New projects adapting the template | Existing projects' `CODE_MAP.md` |
| Change a scientific procedure | Domain guide and matching module from `recipes/README.md` | Targeted `pytest`, `ruff`, tiny run | `recipes/README.md`, consumers and tests | Unrelated domain guides |
| Change routing-tier generation | `tools/build_core.py` | `pytest tools/tests/test_build_core.py` | Projects that copy `tools/build_core.py` verbatim | Canonical guide text |
| Change a guide checker | `tools/check_guides.py` | `pytest tools/tests/test_check_guides.py` | CI validation behaviour; add a regression test | Recipe runtime |
| Track an upstream source | `references/SOURCE_REPOS.toml` | `pytest tools/tests/test_check_sources.py` | Monthly source-review workflow | Downstream projects |

External consumers: downstream projects pin this repo for `recipes/` and copy `guidelines/*.md`,
`references/*_REFERENCES.md` and `tools/build_core.py` verbatim (`CODE-USE-001`, `CODE-USE-009`).

## Environments and notebooks

Guide-maintenance scripts above use Python's standard library; the version checker and CI scope script invoke Git.
Recipe runtime libraries and optional groups are declared in [pyproject.toml](pyproject.toml); installation and
R requirements are described in [recipes/README.md](recipes/README.md). Those declarations are the authoritative
inventory. They are not a resolved environment lockfile.

No analysis `.ipynb` files are currently tracked here. The notebook rules apply to adopting projects; the code-map
template includes a notebook route to fill with real headings, functions and file dependencies.
