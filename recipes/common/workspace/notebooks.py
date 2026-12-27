"""Maintained notebooks: discovery, declarations, README route and checks.

Rules ``CODE-NB-010`` to ``CODE-NB-014``.
"""

from __future__ import annotations

import ast
import json
from dataclasses import dataclass, field
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from .core import (
    BACKTICK,
    DEFAULT_MAX_CELL_LINES,
    EXPLORATORY_ROOTS,
    HEADER_FIELD,
    LEGACY_PART,
    MD_LINK,
    NOTEBOOK_DIR,
    NOTEBOOK_PART,
    NUMBER_UNIT,
    README_END,
    README_START,
    RESULTS,
    UPPER_NAME,
    WORK_LINKS,
    WORKFLOW_PARAMETERS,
    Finding,
    _atomic_write_text,
    _dvc_stages,
    _error,
    _is_data_path,
    _notebook_cells,
    _rel,
    _source,
    _tags,
    _warning,
)


@dataclass
class Notebook:
    """A maintained notebook with its position and declared inputs and outputs."""

    path: Path
    rel: str
    order: tuple[int, ...]
    transversal: bool
    question: str = ""
    inputs: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    declared_in: str = ""  # "dvc.yaml", "header" or ""
    header_inputs: list[str] | None = None
    header_outputs: list[str] | None = None
    runtime_min: float | None = None
    memory_gb: float | None = None


def parameter_defaults(path: Path) -> tuple[dict[str, object], dict[str, str]]:
    """Return the values assigned in the cell tagged ``parameters``.

    Literal values (numbers, strings, lists, dictionaries) come back as values; any other
    expression comes back as its source text, because evaluating it would run notebook code.

    Returns
    -------
    tuple[dict[str, object], dict[str, str]]
        Literal defaults by name, and the source of the other defaults by name.
    """
    literal: dict[str, object] = {}
    other: dict[str, str] = {}
    for cell in _notebook_cells(path):
        if cell.get("cell_type") != "code" or "parameters" not in _tags(cell):
            continue
        source = _source(cell)
        try:
            tree = ast.parse(source)
        except SyntaxError:
            return literal, other
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1:
                target, value = node.targets[0], node.value
            elif isinstance(node, ast.AnnAssign) and node.value is not None:
                target, value = node.target, node.value
            else:
                continue
            if not isinstance(target, ast.Name):
                continue
            try:
                parsed = ast.literal_eval(value)
                json.dumps(parsed)
            except (ValueError, TypeError, SyntaxError):
                other[target.id] = ast.get_source_segment(source, value) or ""
            else:
                literal[target.id] = parsed
        break
    return literal, other


def _paths_in(value: str) -> list[str]:
    if value.strip().lower() in {"none", "-", "—", "n/a"}:
        return []
    found = BACKTICK.findall(value) or [part.strip() for part in value.split(",")]
    return [p.strip() for p in found if p.strip()]


def _header(path: Path) -> dict[str, str]:
    cells = [c for c in _notebook_cells(path) if c.get("cell_type") == "markdown"]
    fields: dict[str, str] = {}
    if not cells:
        return fields
    text = _source(cells[0])
    for line in text.splitlines():
        match = HEADER_FIELD.match(line)
        if match:
            key = match.group("key").lower()
            if key.startswith(("input", "output")):
                key = key.rstrip("s")
            fields[key] = match.group("value")
        elif line.startswith("# ") and "title" not in fields:
            fields["title"] = line[2:].strip()
    return fields


def _quantity(value: str | None, *, minutes: bool) -> float | None:
    if not value:
        return None
    total = None
    for number, unit in NUMBER_UNIT.findall(value):
        unit = unit.lower()
        if minutes and unit.startswith(("m", "h")):
            total = float(number) * (60 if unit.startswith("h") else 1)
        if not minutes and unit.startswith("g"):
            total = float(number)
    return total


def discover_notebooks(
    root: Path, *, allow_two_digit: bool = False
) -> tuple[list[Notebook], list[Finding]]:
    """Return the maintained notebooks under ``src/notebooks/`` and their naming findings.

    Names are ``NNN_<description>.ipynb``, flat or inside one level of ``NNN_<topic>/``
    folders, with positions unique among siblings (``CODE-NB-011``). Positions ``000`` to
    ``009`` at the top level are transversal (introduction, final summary) and are exempt from
    the order check. Two-digit legacy names are warnings with ``allow_two_digit``.
    """
    base = root / NOTEBOOK_DIR
    notebooks: list[Notebook] = []
    findings: list[Finding] = []
    if not base.is_dir():
        return notebooks, findings
    slots: dict[tuple[str, int], str] = {}
    for path in sorted(base.rglob("*.ipynb")):
        if ".ipynb_checkpoints" in path.parts:
            continue
        rel = _rel(root, path)
        parts = path.relative_to(base).with_suffix("").parts
        if len(parts) > 2:
            findings.append(
                _error("CODE-NB-011", rel, "use a flat series or one level of NNN_topic/ folders")
            )
            continue
        order: list[int] = []
        ok = True
        for depth, part in enumerate(parts):
            match = NOTEBOOK_PART.fullmatch(part)
            if not match and allow_two_digit:
                match = LEGACY_PART.fullmatch(part)
                if match:
                    findings.append(
                        _warning(
                            "CODE-NB-011",
                            rel,
                            f"legacy two-digit name '{part}'; keep it or migrate to NNN_",
                        )
                    )
            if not match:
                findings.append(
                    _error(
                        "CODE-NB-011", rel, f"'{part}' does not match NNN_<lowercase-description>"
                    )
                )
                ok = False
                break
            position = int(match.group("pos"))
            parent = "/".join(parts[:depth])
            previous = slots.setdefault((parent, position), part)
            if previous != part:
                findings.append(
                    _error(
                        "CODE-NB-011",
                        rel,
                        f"position {position:03d} also used by '{previous}' in the same folder",
                    )
                )
            order.append(position)
        if not ok:
            continue
        header = _header(path)
        notebook = Notebook(
            path=path,
            rel=rel,
            order=tuple(order),
            transversal=order[0] < 10,
            question=header.get("question") or header.get("title", ""),
            runtime_min=_quantity(header.get("estimated runtime"), minutes=True),
            memory_gb=_quantity(header.get("estimated memory"), minutes=False),
        )
        if "input" in header or "output" in header:
            notebook.header_inputs = _paths_in(header.get("input", "none"))
            notebook.header_outputs = _paths_in(header.get("output", "none"))
        notebooks.append(notebook)
    return notebooks, findings


def resolve_declarations(root: Path, notebooks: list[Notebook]) -> list[Finding]:
    """Fill inputs and outputs from ``dvc.yaml`` when present, else from notebook headers.

    When both declare a notebook and disagree, the result is an error: neither wins, and the
    agent reads the notebook's code to see which declaration is stale (``CODE-NB-012``).
    """
    findings: list[Finding] = []
    stages, dvc_problems = _dvc_stages(root)
    findings.extend(dvc_problems)
    by_rel = {nb.rel: nb for nb in notebooks}
    covered: set[str] = set()
    for name, stage in stages.items():
        deps = [
            str(d if not isinstance(d, dict) else next(iter(d))) for d in stage.get("deps", [])
        ]
        outs = [
            str(o if not isinstance(o, dict) else next(iter(o))) for o in stage.get("outs", [])
        ]
        books = [d for d in deps if d.endswith(".ipynb")]
        if len(books) != 1:
            continue  # a stage that is not one notebook (a script or a pipeline)
        nb = by_rel.get(books[0])
        if nb is None:
            findings.append(
                _error(
                    "CODE-NB-012", f"dvc.yaml:{name}", f"declares a missing notebook {books[0]}"
                )
            )
            continue
        covered.add(nb.rel)
        nb.declared_in = "dvc.yaml"
        nb.inputs = [d for d in deps if _is_data_path(d)]
        nb.outputs = outs
        nb.question = " ".join(str(stage.get("desc", "")).split()) or nb.question
        if nb.header_inputs is not None and (
            set(nb.header_inputs) != set(nb.inputs)
            or set(nb.header_outputs or []) != set(nb.outputs)
        ):
            findings.append(
                _error(
                    "CODE-NB-012",
                    nb.rel,
                    "dvc.yaml and the notebook header declare different inputs or outputs; "
                    "read the notebook code to see which is stale, then fix that declaration",
                )
            )
    for nb in notebooks:
        if nb.rel in covered:
            continue
        if nb.header_inputs is not None:
            nb.declared_in = "header"
            nb.inputs = nb.header_inputs
            nb.outputs = nb.header_outputs or []
        else:
            findings.append(
                _warning(
                    "CODE-NB-012",
                    nb.rel,
                    "declare `Inputs:` and `Outputs:` in the first Markdown cell",
                )
            )
    return findings


def build_index(root: Path, notebooks: list[Notebook]) -> tuple[str, list[Finding]]:
    """Return the README route table and the dependency findings (``CODE-NB-012``)."""
    findings: list[Finding] = []
    producers: dict[str, Notebook] = {}
    for nb in notebooks:
        for item in [*nb.inputs, *nb.outputs]:
            if Path(item).parts[:1] and Path(item).parts[0] in (*EXPLORATORY_ROOTS, *WORK_LINKS):
                findings.append(
                    _error("CODE-EXP-001", nb.rel, f"declares exploratory path {item}")
                )
        for output in nb.outputs:
            if output in producers:
                findings.append(
                    _error(
                        "CODE-NB-012",
                        nb.rel,
                        f"{output} is also written by {producers[output].rel}",
                    )
                )
            producers.setdefault(output, nb)
    graph: dict[str, set[str]] = {}
    parents: dict[str, list[Notebook]] = {}
    for nb in notebooks:
        graph[nb.rel] = set()
        parents[nb.rel] = []
        for item in nb.inputs:
            producer = producers.get(item)
            if producer is not None and producer.rel != nb.rel:
                graph[nb.rel].add(producer.rel)
                parents[nb.rel].append(producer)
            elif item.startswith(f"{RESULTS}/") and producer is None and nb.declared_in:
                findings.append(
                    _error("CODE-NB-012", nb.rel, f"no maintained notebook writes {item}")
                )
    try:
        tuple(TopologicalSorter(graph).static_order())
    except CycleError as exc:
        findings.append(
            _error("CODE-NB-012", "src/notebooks", f"dependency cycle: {' -> '.join(exc.args[1])}")
        )
    ordered = sorted(notebooks, key=lambda n: n.order)
    for nb in ordered:
        for parent in parents[nb.rel]:
            if not nb.transversal and parent.order >= nb.order:
                findings.append(
                    _error(
                        "CODE-NB-011",
                        nb.rel,
                        f"reads output of {parent.rel}, which comes later; propose a minimal move",
                    )
                )
    rows = ["| Phase | Notebook | Question | Requires | Writes |", "|---|---|---|---|---|"]
    for nb in ordered:
        rel_to_base = nb.path.relative_to(root / NOTEBOOK_DIR)
        phase = rel_to_base.parts[0] if len(rel_to_base.parts) > 1 else "—"
        link = f"[{nb.path.stem}]({nb.rel})"
        needs = sorted({p.rel: p for p in parents[nb.rel]}.values(), key=lambda p: p.order)
        requires = ", ".join(f"[{p.path.stem}]({p.rel})" for p in needs)
        if not requires:
            requires = "Raw input" if nb.inputs else "—"
        writes = ", ".join(f"`{o}`" for o in nb.outputs) or "—"
        question = nb.question.replace("|", r"\|") or "—"
        rows.append(f"| {phase} | {link} | {question} | {requires} | {writes} |")
    return "\n".join(rows), sorted(set(findings))


def _readme_section(text: str) -> tuple[str, str, str] | None:
    if text.count(README_START) != 1 or text.count(README_END) != 1:
        return None
    head, rest = text.split(README_START)
    middle, tail = rest.split(README_END)
    return head, middle, tail


def update_index(root: Path, *, write: bool = False) -> list[Finding]:
    """Check (or, with ``write``, rewrite) the marked notebook route in the root README."""
    notebooks, findings = discover_notebooks(root, allow_two_digit=True)
    findings = [f for f in findings if f.level == "ERROR"]
    if not notebooks:
        return findings
    findings.extend(resolve_declarations(root, notebooks))
    table, problems = build_index(root, notebooks)
    findings.extend(problems)
    readme = root / "README.md"
    text = readme.read_text(encoding="utf-8") if readme.is_file() else ""
    parts = _readme_section(text)
    if parts is None:
        findings.append(
            _error(
                "CODE-NB-012", "README.md", f"add one pair of markers {README_START} {README_END}"
            )
        )
        return sorted(set(findings))
    head, middle, tail = parts
    if middle.strip() != table.strip():
        if write:
            _atomic_write_text(readme, f"{head}{README_START}\n\n{table}\n\n{README_END}{tail}")
        else:
            findings.append(
                _error(
                    "CODE-NB-012",
                    "README.md",
                    "notebook route is stale; run `notebooks index --write`",
                )
            )
    return sorted(set(findings))


def _parse_cell(text: str) -> ast.Module | None:
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith(("%", "!"))]
    try:
        return ast.parse("\n".join(lines))
    except SyntaxError:
        return None


def check_notebooks(
    root: Path, *, max_cell_lines: int = DEFAULT_MAX_CELL_LINES, allow_two_digit: bool = False
) -> list[Finding]:
    """Check maintained notebooks: names, outputs, parameters cell, anti-patterns, links, index.

    Anti-patterns (``CODE-NB-013``): code cells longer than ``max_cell_lines`` (warning),
    upper-case variables assigned in more than one notebook (move to configuration; report when
    the values differ), and functions defined in more than one notebook (identical code: move to
    a module; same name with different code: report). Functions that differ in code but give the
    same result are left to the agent's reading.
    """
    notebooks, findings = discover_notebooks(root, allow_two_digit=allow_two_digit)
    stages, _ = _dvc_stages(root)
    run_by_dvc = {
        str(d)
        for stage in stages.values()
        for d in stage.get("deps", [])
        if str(d).endswith(".ipynb")
    }
    assignments: dict[str, dict[str, set[str]]] = {}
    functions: dict[str, dict[str, set[str]]] = {}
    for nb in notebooks:
        cells = _notebook_cells(nb.path)
        tagged = [c for c in cells if c.get("cell_type") == "code" and "parameters" in _tags(c)]
        if not tagged and nb.rel not in run_by_dvc:  # dvc repro passes params.yaml instead
            findings.append(
                _warning(
                    "CODE-NB-007",
                    nb.rel,
                    "tag the parameters cell 'parameters' so runs execute can set RUN_ID",
                )
            )
        elif len(tagged) > 1:
            findings.append(
                _error("CODE-NB-007", nb.rel, "more than one cell tagged 'parameters'")
            )
        for index, cell in enumerate(cells, start=1):
            text = _source(cell)
            if cell.get("cell_type") == "markdown":
                for href in MD_LINK.findall(text):
                    target = href.partition("#")[0]
                    if not target or "://" in target or target.startswith("mailto:"):
                        continue
                    if not (nb.path.parent / target).resolve().exists():
                        findings.append(_error("CODE-NB-006", nb.rel, f"broken local link {href}"))
                continue
            if cell.get("cell_type") != "code":
                continue
            if cell.get("outputs") or cell.get("execution_count") is not None:
                findings.append(
                    _error(
                        "CODE-NB-004",
                        nb.rel,
                        f"cell {index} keeps outputs; strip them before committing",
                    )
                )
            n_lines = len([ln for ln in text.splitlines() if ln.strip()])
            if n_lines > max_cell_lines:
                findings.append(
                    _warning(
                        "CODE-NB-013",
                        nb.rel,
                        f"cell {index} has {n_lines} lines; extract long functions to the package",
                    )
                )
            module = _parse_cell(text)
            if module is None:
                continue
            for node in module.body:
                targets: list[ast.expr] = []
                if isinstance(node, ast.Assign):
                    targets = node.targets
                elif isinstance(node, ast.AnnAssign) and node.value is not None:
                    targets = [node.target]
                for target in targets:
                    if isinstance(target, ast.Name) and UPPER_NAME.match(target.id):
                        if target.id in WORKFLOW_PARAMETERS:
                            continue
                        value = ast.unparse(node.value) if node.value is not None else ""
                        assignments.setdefault(target.id, {}).setdefault(value, set()).add(nb.rel)
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    body = ast.dump(
                        ast.Module(body=node.body, type_ignores=[]), annotate_fields=False
                    )
                    signature = ast.dump(node.args, annotate_fields=False)
                    functions.setdefault(node.name, {}).setdefault(signature + body, set()).add(
                        nb.rel
                    )
    for name, values in sorted(assignments.items()):
        books = sorted(set().union(*values.values()))
        if len(books) < 2:
            continue
        if len(values) == 1:
            findings.append(
                _warning(
                    "CODE-NB-013",
                    ", ".join(books),
                    f"{name} is set in several notebooks; move it to the configuration",
                )
            )
        else:
            findings.append(
                _warning(
                    "CODE-NB-013",
                    ", ".join(books),
                    f"{name} has different values across notebooks; report it, do not change it",
                )
            )
    for name, bodies in sorted(functions.items()):
        books = sorted(set().union(*bodies.values()))
        if len(books) < 2:
            continue
        if len(bodies) == 1:
            findings.append(
                _warning(
                    "CODE-NB-013",
                    ", ".join(books),
                    f"function {name} is repeated; move it to a package module",
                )
            )
        else:
            findings.append(
                _warning(
                    "CODE-NB-013",
                    ", ".join(books),
                    f"function {name} has different code under one name; report, decide a rename",
                )
            )
    findings.extend(update_index(root))
    return sorted(set(findings))


# ---------------------------------------------------------------------------------------------
# runs: run directories, registry and sealing (CODE-PROV-003 to CODE-PROV-007, CODE-NB-014)
# ---------------------------------------------------------------------------------------------
