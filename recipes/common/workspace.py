r"""Exploration, notebook and run workflow of an analysis project.

One tool for the rules on exploratory work (``AGENTIC_GUIDELINES.md`` §2, ``AGT-EXP-001`` to
``AGT-EXP-003``; ``CODING_GUIDELINES.md`` §13, ``CODE-EXP-001`` and ``CODE-EXP-002``), maintained
notebooks (§22, ``CODE-NB-010`` to ``CODE-NB-014``) and analysis runs (§13, ``CODE-PROV-003`` to
``CODE-PROV-007``). Run it from the project root (or pass ``--root``)::

    python -m recipes.common.workspace research init qc-depth
    python -m recipes.common.workspace research init-env majiq
    python -m recipes.common.workspace research check
    python -m recipes.common.workspace research decision --title ... --verdict clarification ...
    python -m recipes.common.workspace notebooks check
    python -m recipes.common.workspace notebooks index --write
    python -m recipes.common.workspace runs new qc-min100
    python -m recipes.common.workspace runs execute src/notebooks/010_qc.ipynb \
        --run 20261224_qc-min100
    python -m recipes.common.workspace runs seal 20261224_qc-min100 --reason "Figure 2"
    python -m recipes.common.workspace runs supersede 20261224_qc-min100 --by 20261230_qc-min100 \
        --reason "wrong reference"
    python -m recipes.common.workspace runs status

Inside notebooks and scripts, write outputs through :func:`open_run`::

    from recipes.common.workspace import open_run
    run = open_run(RUN_ID)  # RUN_ID comes from the cell tagged "parameters"
    table.write_parquet(run.path("filter_retained-samples.parquet"))

Only the standard library is required. Reading ``dvc.yaml`` needs PyYAML; ``runs execute`` needs
the ``papermill`` and ``jupyter nbconvert`` commands. Checks print one finding per line and exit
with status 1 when there is an error (or a warning, with ``--strict``).
"""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import time
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

EXPLORATORY_ROOTS = ("_research", "_sandbox")
WORK_LINKS = ("_research_work", "_sandbox_work")
MAINTAINED_DIRS = ("src", "tests", "scripts", "pipelines", "workflow", "slurm", "config", "paper")
LINK_SCAN_DIRS = (*MAINTAINED_DIRS, "data")
NOTEBOOK_DIR = Path("src") / "notebooks"
RESULTS = "results"
SUPERSEDED = "_superseded"
DEV_RUN = "dev"
RUNS_FILE = "RUNS.tsv"
RUNS_HEADER = ("run_id", "status", "tags", "date", "reason", "link")
STATUSES = ("open", "sealed", "key", "superseded")
PROVENANCE = "provenance.json"
README_START = "<!-- notebooks:start -->"
README_END = "<!-- notebooks:end -->"
DEFAULT_MAX_CELL_LINES = 80
DEFAULT_HEAVY = (10.0, 16.0)  # minutes, GB (CODE-NB-014)
DEFAULT_MAX_OPEN_DAYS = 14
WORKFLOW_PARAMETERS = frozenset({"RUN_ID", "OVERWRITE"})
SKIP_DIRS = frozenset(
    {".git", ".venv", "venv", "__pycache__", ".ipynb_checkpoints", ".pytest_cache", ".ruff_cache"}
)
TEXT_SUFFIXES = frozenset(
    {
        ".py", ".r", ".sh", ".bash", ".ipynb", ".yaml", ".yml", ".toml", ".cfg", ".ini", ".json",
        ".smk", ".nf", ".config", ".slurm", ".env", ".tsv", ".csv", ".txt",
    }
)  # fmt: skip

SLUG = r"[a-z0-9]+(?:[-_][a-z0-9]+)*"
DATED = re.compile(rf"^(?P<date>\d{{8}})_(?P<slug>{SLUG})$")
TOPIC = re.compile(rf"^{SLUG}$")
RUN_ID = re.compile(r"^(?P<date>\d{8})_(?P<desc>[a-z0-9]+(?:-[a-z0-9]+)*)(?:_(?P<n>[1-9]\d*))?$")
RUN_TOKEN = re.compile(r"(?<![\w-])(\d{8}_[a-z0-9]+(?:-[a-z0-9]+)*(?:_[1-9]\d*)?)(?![\w-])")
NOTEBOOK_PART = re.compile(r"^(?P<pos>\d{3})_[a-z0-9]+(?:[_-][a-z0-9]+)*$")
LEGACY_PART = re.compile(r"^(?P<pos>\d{2})[a-z]?_[a-z0-9]+(?:[_-][a-z0-9]+)*$")
EXPLORATORY_REF = re.compile(r"(?<![\w.-])(_research|_sandbox)(?:_work)?(?=[/\\])")
HEADER_FIELD = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*\*)?(?P<key>inputs?|outputs?|question|estimated runtime|"
    r"estimated memory)(?:\*\*)?\s*:\s*(?:\*\*)?\s*(?P<value>.+?)\s*$",
    re.IGNORECASE,
)
BACKTICK = re.compile(r"`([^`\n]+)`")
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
UPPER_NAME = re.compile(r"^[A-Z][A-Z0-9_]*$")
NUMBER_UNIT = re.compile(r"(\d+(?:\.\d+)?)\s*(min|minutes?|h|hours?|gb|gib|g)\b", re.IGNORECASE)

NOTES_TEMPLATE = """# {title}

- Question:
- Date: {date}
- Requested by:
- Inputs:
- Environment (`_sandbox/`):
- Tried:
- Status: open <!-- open | clarified | discarded | promoted to <path> -->
- Decision log entry:
"""

ENV_NOTES_TEMPLATE = """# {title}

- Purpose (question in `_research/` that needs it):
- Date: {date}
- Specification: <!-- environment.yml with pinned versions | Dockerfile | Apptainer definition -->
- Package sources: <!-- channels, registries -->
- Built environment or image: <!-- path in _sandbox_work/ or .sif; can be deleted and rebuilt -->
- Docker images: <!-- <project>-sandbox-{slug}:{date_compact} -->
- Status: testing <!-- testing | adopted | discarded -->
"""


class WorkspaceError(Exception):
    """A request the tool refuses, with a message that says what to do instead."""


class RunClosedError(WorkspaceError):
    """Writing to a run that is sealed, key or superseded (``CODE-PROV-007``)."""


@dataclass(frozen=True, order=True)
class Finding:
    """One problem found by a check."""

    level: str  # "ERROR" or "WARNING"
    rule: str
    path: str
    message: str

    def __str__(self) -> str:
        """Return the finding as one printable line."""
        return f"[{self.level}] {self.rule} {self.path}: {self.message}"


def _error(rule: str, path: str, message: str) -> Finding:
    return Finding("ERROR", rule, path, message)


def _warning(rule: str, path: str, message: str) -> Finding:
    return Finding("WARNING", rule, path, message)


# ---------------------------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------------------------


def find_root(start: Path | None = None) -> Path:
    """Return the project root: the nearest directory with ``RUNS.tsv``, ``.git`` or context.

    Parameters
    ----------
    start : Path, optional
        Directory to start from; the current directory by default.

    Returns
    -------
    Path
        The first ancestor (or ``start`` itself) holding ``RUNS.tsv``, ``.git`` or
        ``PROJECT_CONTEXT.md``; ``start`` when none does.
    """
    here = (start or Path.cwd()).resolve()
    for candidate in (here, *here.parents):
        if any(
            (candidate / marker).exists() for marker in (RUNS_FILE, ".git", "PROJECT_CONTEXT.md")
        ):
            return candidate
    return here


def _today() -> dt.date:
    return dt.date.today()


def _date_token(date: str | None) -> str:
    """Return ``YYYYMMDD`` for ``date`` (``YYYYMMDD`` or ``YYYY-MM-DD``) or for today."""
    if date is None:
        return _today().strftime("%Y%m%d")
    compact = date.replace("-", "")
    try:
        dt.datetime.strptime(compact, "%Y%m%d")
    except ValueError as exc:
        raise WorkspaceError(f"invalid date {date!r}; use YYYYMMDD or YYYY-MM-DD") from exc
    return compact


def _iso(token: str) -> str:
    return f"{token[:4]}-{token[4:6]}-{token[6:]}"


def _atomic_write_text(path: Path, text: str) -> None:
    """Write ``text`` to ``path`` through a temporary file in its directory (CODE-PROV-004)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def _rel(root: Path, path: Path) -> str:
    """Return ``path`` relative to ``root`` without following a final symbolic link."""
    for base, target in (
        (Path(os.path.abspath(root)), Path(os.path.abspath(path))),
        (root.resolve(), path.resolve()),
    ):
        try:
            return target.relative_to(base).as_posix()
        except ValueError:
            continue
    return path.as_posix()


def _git(root: Path, *args: str) -> str | None:
    if shutil.which("git") is None:
        return None
    result = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, check=False
    )
    return result.stdout.strip() if result.returncode == 0 else None


def _project_setting(root: Path, label: str) -> str | None:
    """Return the value of a ``<label>: value`` line in ``PROJECT_CONTEXT.md``, if any."""
    context = root / "PROJECT_CONTEXT.md"
    if not context.is_file():
        return None
    pattern = re.compile(
        rf"^\s*(?:[-*]\s*)?(?:\*\*)?{re.escape(label)}(?:\*\*)?\s*:\s*(.+?)\s*$", re.I
    )
    for line in context.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if match:
            return match.group(1).replace("`", "").strip()
    return None


def allowed_tags(root: Path) -> set[str] | None:
    """Return the closed list of run tags declared as ``Run tags:`` in ``PROJECT_CONTEXT.md``."""
    value = _project_setting(root, "Run tags")
    if value is None:
        return None
    return {tag.strip() for tag in value.split(",") if tag.strip()}


def heavy_thresholds(root: Path) -> tuple[float, float]:
    """Return (minutes, GB) above which a notebook is heavy (``Heavy notebook:`` or defaults)."""
    minutes, gigabytes = DEFAULT_HEAVY
    value = _project_setting(root, "Heavy notebook")
    for number, unit in NUMBER_UNIT.findall(value or ""):
        unit = unit.lower()
        if unit.startswith("h"):
            minutes = float(number) * 60
        elif unit.startswith("m"):
            minutes = float(number)
        else:
            gigabytes = float(number)
    return minutes, gigabytes


def _iter_files(base: Path) -> Iterator[Path]:
    for current, dirs, files in os.walk(base):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            yield Path(current) / name


def _notebook_cells(path: Path) -> list[dict]:
    try:
        return json.loads(path.read_text(encoding="utf-8")).get("cells", [])
    except (OSError, json.JSONDecodeError) as exc:
        raise WorkspaceError(f"{path}: not a readable notebook ({exc})") from exc


def _source(cell: dict) -> str:
    source = cell.get("source", "")
    return "".join(source) if isinstance(source, list) else str(source)


def _tags(cell: dict) -> list[str]:
    return list(cell.get("metadata", {}).get("tags", []))


def _code_text(path: Path) -> str:
    """Return the code of a file for reference scans: code cells only for notebooks."""
    if path.suffix.lower() == ".ipynb":
        try:
            cells = _notebook_cells(path)
        except WorkspaceError:
            return ""
        return "\n".join(_source(c) for c in cells if c.get("cell_type") == "code")
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def code_hash(path: Path) -> str:
    """Return the SHA-256 of a notebook's code cells, ignoring papermill's injected cell."""
    digest = hashlib.sha256()
    for cell in _notebook_cells(path):
        if cell.get("cell_type") == "code" and "injected-parameters" not in _tags(cell):
            digest.update(_source(cell).encode("utf-8"))
            digest.update(b"\0")
    return digest.hexdigest()


# ---------------------------------------------------------------------------------------------
# research: exploratory work (AGT-EXP-001 to AGT-EXP-003, CODE-EXP-001)
# ---------------------------------------------------------------------------------------------


def init_exploration(
    root: Path, topic: str, *, date: str | None = None, env: bool = False
) -> Path:
    """Create ``_research/YYYYMMDD_<topic>/notes.md`` (or ``_sandbox/...`` with ``env``).

    Parameters
    ----------
    root : Path
        Project root.
    topic : str
        Lowercase name of the question (or of the environment), e.g. ``qc-depth``.
    date : str, optional
        Date of the folder (``YYYYMMDD`` or ``YYYY-MM-DD``); today by default.
    env : bool, default False
        Create a trial environment folder in ``_sandbox/`` instead of a question.

    Returns
    -------
    Path
        The new folder.

    Raises
    ------
    WorkspaceError
        If the name is not a lowercase slug or the folder already exists.
    """
    if not TOPIC.fullmatch(topic):
        raise WorkspaceError(f"name {topic!r} must be lowercase letters, digits, '-' or '_'")
    token = _date_token(date)
    base = root / (EXPLORATORY_ROOTS[1] if env else EXPLORATORY_ROOTS[0])
    folder = base / f"{token}_{topic}"
    if folder.exists():
        raise WorkspaceError(
            f"{_rel(root, folder)} already exists; add to it or choose a new name"
        )
    template = ENV_NOTES_TEMPLATE if env else NOTES_TEMPLATE
    text = template.format(title=topic, date=_iso(token), slug=topic, date_compact=token)
    folder.mkdir(parents=True)
    _atomic_write_text(folder / "notes.md", text)
    return folder


def _ignored(root: Path, name: str) -> bool:
    if (root / ".git").exists() and shutil.which("git"):
        result = subprocess.run(
            ["git", "-C", str(root), "check-ignore", "-q", f"{name}/probe"],
            capture_output=True,
            check=False,
        )
        return result.returncode == 0
    gitignore = root / ".gitignore"
    if not gitignore.is_file():
        return False
    patterns = {
        line.strip().rstrip("/") for line in gitignore.read_text(encoding="utf-8").splitlines()
    }
    return any(p in (name, f"/{name}", f"{name}/*", f"/{name}/*") for p in patterns)


def check_exploration(root: Path) -> list[Finding]:
    """Check that the maintained analysis does not depend on ``_research/`` or ``_sandbox/``.

    Text references in maintained code (notebook code cells included), symbolic links in the
    maintained tree and ``data/`` that resolve into an exploratory root, and ``.gitignore``
    coverage are checked. Globs, environment variables and caches are not visible here: the
    clean-clone run of ``CODE-EXP-002`` remains the real test.

    Parameters
    ----------
    root : Path
        Project root.

    Returns
    -------
    list[Finding]
        Sorted findings.
    """
    findings: list[Finding] = []
    for name in (*EXPLORATORY_ROOTS, *WORK_LINKS):
        if not _ignored(root, name):
            findings.append(
                _error(
                    "CODE-EXP-001", ".gitignore", f"'{name}/' is not ignored by git; add '/{name}'"
                )
            )
    exploratory = [(root / name).resolve() for name in (*EXPLORATORY_ROOTS, *WORK_LINKS)]
    exploratory = [p for p in exploratory if p.exists()]
    for folder in LINK_SCAN_DIRS:
        base = root / folder
        if not base.is_dir():
            continue
        for current, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for name in [*dirs, *files]:
                path = Path(current) / name
                if path.is_symlink():
                    target = path.resolve()
                    if any(target == e or e in target.parents for e in exploratory):
                        findings.append(
                            _error(
                                "CODE-EXP-001",
                                _rel(root, path),
                                f"symbolic link into exploratory work ({_rel(root, target)})",
                            )
                        )
    for folder in MAINTAINED_DIRS:
        base = root / folder
        if not base.is_dir():
            continue
        for path in _iter_files(base):
            if path.suffix.lower() not in TEXT_SUFFIXES or path.is_symlink():
                continue
            for number, line in enumerate(_code_text(path).splitlines(), start=1):
                if EXPLORATORY_REF.search(line):
                    findings.append(
                        _error(
                            "CODE-EXP-001",
                            f"{_rel(root, path)}:{number}",
                            "maintained code refers to exploratory work; adopt it first",
                        )
                    )
    findings.extend(f for f in _dvc_findings(root) if f.rule == "CODE-EXP-001")
    return sorted(set(findings))


VERDICTS = ("clarification", "discarded", "promoted")
REPRODUCIBILITY = ("reproducible_from_src", "promoted_minimal_code", "findings_only")


def decision_entry(
    *,
    date: str,
    title: str,
    question: str,
    verdict: str,
    folder: str = "",
    reason: str = "",
    inputs: str = "",
    procedure: str = "",
    outcome: str = "",
    after_seeing_data: bool | None = None,
    reproducibility: str = "",
    commit: str = "",
    promoted_path: str = "",
) -> str:
    """Return a decisions-log entry for an exploration (``CODE-PROJ-009``).

    ``clarification`` and ``discarded`` get the short entry (question, verdict with its reason,
    exploration folder). ``promoted`` and any ``findings_only`` decision get the full entry; the
    commit of ``src/`` is written only for ``reproducible_from_src``.

    Returns
    -------
    str
        Markdown to append to the decisions log.

    Raises
    ------
    WorkspaceError
        If a field required by the chosen level is missing.
    """
    if verdict not in VERDICTS:
        raise WorkspaceError(f"verdict must be one of {', '.join(VERDICTS)}")
    if reproducibility and reproducibility not in REPRODUCIBILITY:
        raise WorkspaceError(f"reproducibility must be one of {', '.join(REPRODUCIBILITY)}")
    iso = _iso(_date_token(date))
    full = verdict == "promoted" or reproducibility == "findings_only"
    if not full:
        missing = [
            n for n, v in (("question", question), ("reason", reason), ("folder", folder)) if not v
        ]
        if missing:
            raise WorkspaceError(f"short entry needs: {', '.join(missing)}")
        return (
            f"### {iso}: {title}\n"
            f"- **Question:** {question}\n"
            f"- **Verdict:** `{verdict}`: {reason}\n"
            f"- **Exploration:** `{folder}`\n"
        )
    required = {
        "question": question,
        "inputs": inputs,
        "procedure": procedure,
        "outcome": outcome,
        "reproducibility": reproducibility,
        "after_seeing_data": "" if after_seeing_data is None else "set",
    }
    if verdict == "promoted":
        required["promoted_path"] = promoted_path
    if reproducibility == "reproducible_from_src":
        required["commit"] = commit
    missing = [name for name, value in required.items() if not value]
    if missing:
        raise WorkspaceError(f"full entry needs: {', '.join(missing)}")
    verdict_text = f"`promoted to {promoted_path}`" if verdict == "promoted" else f"`{verdict}`"
    lines = [
        f"### {iso}: {title}",
        f"- **Question:** {question}",
        f"- **Inputs and environment:** {inputs}",
        f"- **Procedure and parameters:** {procedure}",
        f"- **Observed outcome (provisional):** {outcome}",
        f"- **Criterion chosen after seeing the data:** {'yes' if after_seeing_data else 'no'}",
        f"- **Verdict:** {verdict_text}" + (f": {reason}" if reason else ""),
        f"- **Reproducibility:** `{reproducibility}`",
    ]
    if reproducibility == "reproducible_from_src":
        lines.append(f"- **Commit of `src/`:** `{commit}`")
    if folder:
        lines.append(f"- **Exploration:** `{folder}`")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------------------------
# notebooks: maintained notebooks (CODE-NB-004, CODE-NB-007, CODE-NB-011 to CODE-NB-013)
# ---------------------------------------------------------------------------------------------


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


def _dvc_stages(root: Path) -> tuple[dict[str, dict], list[Finding]]:
    path = root / "dvc.yaml"
    if not path.is_file():
        return {}, []
    try:
        import yaml  # optional dependency, only for dvc.yaml
    except ImportError:
        return {}, [
            _error(
                "CODE-NB-012", "dvc.yaml", "PyYAML is needed to read dvc.yaml (pip install PyYAML)"
            )
        ]
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return dict(data.get("stages", {})), []


def _dvc_findings(root: Path) -> list[Finding]:
    stages, findings = _dvc_stages(root)
    for name, stage in stages.items():
        for item in [*stage.get("deps", []), *stage.get("outs", [])]:
            item = str(item if not isinstance(item, dict) else next(iter(item)))
            first = Path(item).parts[0] if Path(item).parts else ""
            if EXPLORATORY_REF.search(item) or first in (*EXPLORATORY_ROOTS, *WORK_LINKS):
                findings.append(
                    _error(
                        "CODE-EXP-001",
                        f"dvc.yaml:{name}",
                        f"declared path in exploratory work: {item}",
                    )
                )
    return findings


def _is_data_path(item: str) -> bool:
    return not item.endswith((".py", ".ipynb", ".toml", ".lock", ".cfg", ".R"))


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


def read_registry(root: Path) -> dict[str, dict[str, str]]:
    """Return the rows of ``RUNS.tsv`` keyed by run ID (empty when the file does not exist)."""
    path = root / RUNS_FILE
    if not path.is_file():
        return {}
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or tuple(lines[0].split("\t")) != RUNS_HEADER:
        raise WorkspaceError(f"{RUNS_FILE}: header must be {' '.join(RUNS_HEADER)}")
    rows = {}
    for number, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue
        values = line.split("\t")
        if len(values) != len(RUNS_HEADER):
            raise WorkspaceError(
                f"{RUNS_FILE}:{number}: expected {len(RUNS_HEADER)} tab-separated fields"
            )
        row = dict(zip(RUNS_HEADER, values, strict=True))
        rows[row["run_id"]] = row
    return rows


def write_registry(root: Path, rows: dict[str, dict[str, str]]) -> None:
    """Write ``RUNS.tsv`` sorted by run ID; tabs and newlines in values become spaces."""
    lines = ["\t".join(RUNS_HEADER)]
    for run_id in sorted(rows):
        row = rows[run_id]
        lines.append("\t".join(" ".join(str(row.get(k, "")).split()) for k in RUNS_HEADER))
    _atomic_write_text(root / RUNS_FILE, "\n".join(lines) + "\n")


def _run_dir(root: Path, run_id: str) -> Path:
    return root / RESULTS / run_id


def _read_provenance(run_dir: Path) -> dict:
    path = run_dir / PROVENANCE
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _write_provenance(run_dir: Path, data: dict) -> None:
    path = run_dir / PROVENANCE
    if path.exists() and not os.access(path, os.W_OK):
        raise RunClosedError(f"{path} is read-only: the run is sealed")
    _atomic_write_text(path, json.dumps(data, indent=2, sort_keys=True) + "\n")


def _record_writer(run_dir: Path, writer: str, entry: dict) -> None:
    data = _read_provenance(run_dir)
    data.setdefault("writers", {})[writer] = entry
    _write_provenance(run_dir, data)


def new_run(root: Path, descriptor: str, *, date: str | None = None) -> str:
    """Create ``results/YYYYMMDD_<descriptor>[_N]/`` with provenance and an ``open`` row.

    Parameters
    ----------
    root : Path
        Project root.
    descriptor : str
        Lowercase words joined by hyphens, e.g. ``qc-min100``.
    date : str, optional
        Date of the run; today by default.

    Returns
    -------
    str
        The run ID; ``_2``, ``_3`` ... are added when the same name exists on that day.
    """
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", descriptor):
        raise WorkspaceError(f"descriptor {descriptor!r} must be lowercase words joined by '-'")
    token = _date_token(date)
    rows = read_registry(root)
    base_id = f"{token}_{descriptor}"
    run_id, number = base_id, 1
    while (
        run_id in rows
        or _run_dir(root, run_id).exists()
        or (root / RESULTS / SUPERSEDED / run_id).exists()
    ):
        number += 1
        run_id = f"{base_id}_{number}"
    run_dir = _run_dir(root, run_id)
    run_dir.mkdir(parents=True)
    commit = _git(root, "rev-parse", "HEAD")
    dirty = _git(root, "status", "--porcelain")
    _write_provenance(
        run_dir,
        {
            "run_id": run_id,
            "created": dt.datetime.now().isoformat(timespec="seconds"),
            "commit": commit,
            "dirty": bool(dirty) if dirty is not None else None,
            "python": sys.version.split()[0],
            "platform": platform.platform(),
            "writers": {},
        },
    )
    rows[run_id] = {
        "run_id": run_id,
        "status": "open",
        "tags": "",
        "date": _iso(token),
        "reason": "",
        "link": "",
    }
    write_registry(root, rows)
    return run_id


@dataclass
class Run:
    """An open run directory that notebooks and scripts write into."""

    run_id: str
    root: Path
    overwrite: bool = False

    @property
    def dir(self) -> Path:
        """Directory of the run (``results/<run_id>/``)."""
        return _run_dir(self.root, self.run_id)

    def _target(self, name: str) -> Path:
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts or not relative.parts:
            raise WorkspaceError(f"{name!r} must be a relative path inside the run")
        return self.dir / relative

    def path(self, name: str) -> Path:
        """Return the path of an output inside the run, refusing to overwrite by accident.

        Raises
        ------
        FileExistsError
            If the file exists and the run was opened without ``overwrite`` (``CODE-PROV-005``).
        """
        target = self._target(name)
        if target.exists() and not self.overwrite:
            raise FileExistsError(
                f"{target} exists; open the run with overwrite=True to replace it"
            )
        target.parent.mkdir(parents=True, exist_ok=True)
        return target

    @contextmanager
    def atomic(self, name: str) -> Iterator[Path]:
        """Yield a temporary path that is renamed to ``name`` when the block succeeds."""
        target = self.path(name)
        tmp = target.with_name(f".{target.name}.tmp-{os.getpid()}")
        try:
            yield tmp
            os.replace(tmp, target)
        finally:
            if tmp.exists():
                tmp.unlink()


def open_run(
    run_id: str = DEV_RUN,
    *,
    root: Path | str | None = None,
    writer: str | None = None,
    overwrite: bool = False,
) -> Run:
    """Open a run for writing from a notebook or a script (``CODE-PROV-003``, ``CODE-PROV-007``).

    ``dev`` (the default of the parameters cell) is a scratch run in ``results/dev/`` that is
    never registered or sealed and may be overwritten. Any other ID is created with its ``open``
    row when it does not exist yet. Writing to a sealed, key or superseded run is refused.

    Parameters
    ----------
    run_id : str, default "dev"
        Run ID, ``YYYYMMDD_<descriptor>[_N]``.
    root : Path or str, optional
        Project root; found from the current directory by default.
    writer : str, optional
        Path of the script or notebook that writes (scripts pass ``__file__``). Inside
        ``runs execute`` the notebook is recorded automatically.
    overwrite : bool, default False
        Allow replacing existing files of an open run.

    Returns
    -------
    Run
        The run to write into.

    Raises
    ------
    RunClosedError
        If the run is sealed, key or superseded.
    """
    base = find_root(Path(root) if root else None)
    if run_id == DEV_RUN:
        run = Run(DEV_RUN, base, overwrite=True)
        run.dir.mkdir(parents=True, exist_ok=True)
        return run
    if not RUN_ID.fullmatch(run_id):
        raise WorkspaceError(f"run ID {run_id!r} must be YYYYMMDD_<descriptor>[_N] or 'dev'")
    rows = read_registry(base)
    row = rows.get(run_id)
    if row is None:
        match = RUN_ID.fullmatch(run_id)
        created = new_run(base, match.group("desc"), date=match.group("date"))
        if created != run_id:
            raise WorkspaceError(f"run {run_id} could not be created (got {created})")
        row = read_registry(base)[run_id]
    if row["status"] != "open":
        raise RunClosedError(f"run {run_id} is {row['status']}; open a new run to write")
    run = Run(run_id, base, overwrite=overwrite or os.environ.get("WORKSPACE_OVERWRITE") == "1")
    if os.environ.get("WORKSPACE_EXECUTION") != "1":
        name = _rel(base, Path(writer)) if writer else "interactive"
        _record_writer(
            run.dir,
            name,
            {
                "kind": "notebook"
                if name.endswith(".ipynb") or name == "interactive"
                else "script",
                "clean": bool(writer) and not name.endswith(".ipynb"),
                "written_at": dt.datetime.now().isoformat(timespec="seconds"),
            },
        )
    return run


def read_run(run_id: str, *, root: Path | str | None = None) -> Path:
    """Return the directory of a run to read, refusing superseded runs (``CODE-PROV-006``)."""
    base = find_root(Path(root) if root else None)
    row = read_registry(base).get(run_id)
    run_dir = _run_dir(base, run_id)
    if (row and row["status"] == "superseded") or (run_dir / "DO_NOT_USE.md").exists():
        raise WorkspaceError(f"run {run_id} is superseded; read its replacement")
    if not run_dir.is_dir():
        raise WorkspaceError(f"run {run_id} not found in {RESULTS}/")
    return run_dir


def is_heavy(root: Path, notebook: Notebook) -> bool:
    """Return whether the notebook's declared runtime or memory exceeds the project thresholds."""
    minutes, gigabytes = heavy_thresholds(root)
    return bool(
        (notebook.runtime_min is not None and notebook.runtime_min > minutes)
        or (notebook.memory_gb is not None and notebook.memory_gb > gigabytes)
    )


def execute(
    root: Path,
    notebooks: Sequence[str],
    run_id: str,
    *,
    parameters: dict[str, object] | None = None,
    overwrite: bool = False,
    allow_heavy: bool = False,
    kernel: str | None = None,
) -> list[Path]:
    """Run notebooks top to bottom with papermill into an open run and export their HTML.

    Each notebook gets ``RUN_ID`` (and ``OVERWRITE``) injected after its ``parameters`` cell,
    runs in a fresh kernel from the project root, and leaves its executed copy and HTML in
    ``results/<run>/notebooks/`` with the same relative path as in ``src/notebooks/``
    (``CODE-NB-014``). The code hash, duration and parameters are recorded in the provenance.

    Returns
    -------
    list[Path]
        The HTML files written.

    Raises
    ------
    WorkspaceError
        If the run is not open, a notebook is heavy without ``allow_heavy``, a notebook lives in
        exploratory work, an output exists without ``overwrite``, or a command is missing.
    """
    row = read_registry(root).get(run_id)
    if row is None:
        raise WorkspaceError(f"run {run_id} is not in {RUNS_FILE}; create it with `runs new`")
    if row["status"] != "open":
        raise RunClosedError(f"run {run_id} is {row['status']}; open a new run")
    for tool in ("papermill", "jupyter"):
        if shutil.which(tool) is None:
            raise WorkspaceError(f"'{tool}' not found; install papermill and nbconvert")
    known = {nb.rel: nb for nb in discover_notebooks(root, allow_two_digit=True)[0]}
    run_dir = _run_dir(root, run_id)
    written = []
    for name in notebooks:
        source = (root / name).resolve()
        rel = _rel(root, source)
        if Path(rel).parts[0] in (*EXPLORATORY_ROOTS, *WORK_LINKS):
            raise WorkspaceError(f"{rel} is exploratory; adopt it before running it into a run")
        if not source.is_file():
            raise WorkspaceError(f"{rel} not found")
        notebook = known.get(rel)
        if notebook is not None and is_heavy(root, notebook) and not allow_heavy:
            raise WorkspaceError(
                f"{rel} is heavy (declared runtime or memory above the project threshold); "
                "ask the user, then rerun with --yes-heavy"
            )
        try:
            inside = source.relative_to((root / NOTEBOOK_DIR).resolve())
        except ValueError:
            inside = Path(rel)
        executed = run_dir / "notebooks" / inside
        html = executed.with_suffix(".html")
        if (executed.exists() or html.exists()) and not overwrite:
            raise WorkspaceError(f"{_rel(root, executed)} exists; pass --overwrite to replace it")
        executed.parent.mkdir(parents=True, exist_ok=True)
        values = {"RUN_ID": run_id, "OVERWRITE": overwrite, **(parameters or {})}
        command = [
            "papermill",
            str(source),
            str(executed),
            "-y",
            json.dumps(values),
            "--cwd",
            str(root),
        ]
        if kernel:
            command += ["-k", kernel]
        env = {
            **os.environ,
            "WORKSPACE_EXECUTION": "1",
            "WORKSPACE_WRITER": rel,
            "WORKSPACE_RUN": run_id,
            "WORKSPACE_OVERWRITE": "1" if overwrite else "0",
        }
        start = time.monotonic()
        subprocess.run(command, check=True, env=env)
        duration = time.monotonic() - start
        subprocess.run(
            ["jupyter", "nbconvert", "--to", "html", "--output", html.name, str(executed)],
            check=True,
            env=env,
        )
        _record_writer(
            run_dir,
            rel,
            {
                "kind": "notebook",
                "clean": True,
                "code_hash": code_hash(source),
                "executed_at": dt.datetime.now().isoformat(timespec="seconds"),
                "duration_s": round(duration, 1),
                "parameters": values,
                "executed_notebook": _rel(root, executed),
                "html": _rel(root, html),
            },
        )
        written.append(html)
    return written


def _make_read_only(run_dir: Path) -> None:
    for path in _iter_files(run_dir):
        if path.is_file() and not path.is_symlink():
            mode = path.stat().st_mode
            path.chmod(mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH))


def seal(
    root: Path,
    run_id: str,
    *,
    reason: str,
    link: str = "",
    tags: Sequence[str] = (),
    key: bool = False,
    promote: bool = False,
) -> list[str]:
    """Seal an open run: check its HTML, make its files read-only and update ``RUNS.tsv``.

    A run is sealed only when every notebook that wrote into it ran cleanly through
    ``runs execute`` and left its HTML (``CODE-NB-014``). Tags come from the ``Run tags:`` list
    of ``PROJECT_CONTEXT.md``. ``key`` marks a milestone that is never deleted; with ``promote``
    it is also copied to ARCHIVE with ``recipes/hpc/promote.sh``.

    Returns
    -------
    list[str]
        Messages for the user (next steps).

    Raises
    ------
    WorkspaceError
        If the run is not open or not ready to seal.
    """
    rows = read_registry(root)
    row = rows.get(run_id)
    if row is None:
        raise WorkspaceError(f"run {run_id} is not in {RUNS_FILE}")
    if row["status"] != "open":
        raise WorkspaceError(f"run {run_id} is already {row['status']}")
    if not reason.strip():
        raise WorkspaceError("state the reason: what uses this run (decision, figure, promotion)")
    run_dir = _run_dir(root, run_id)
    if not run_dir.is_dir():
        raise WorkspaceError(f"{_rel(root, run_dir)} not found")
    allowed = allowed_tags(root)
    if tags:
        if allowed is None:
            raise WorkspaceError(
                "declare the closed list `Run tags: a, b` in PROJECT_CONTEXT.md first"
            )
        unknown = sorted(set(tags) - allowed)
        if unknown:
            raise WorkspaceError(f"tags not in the project list: {', '.join(unknown)}")
    writers = _read_provenance(run_dir).get("writers", {})
    if not writers:
        raise WorkspaceError("no recorded writer: write outputs through open_run or runs execute")
    problems = []
    for name, entry in sorted(writers.items()):
        if not entry.get("clean"):
            problems.append(f"{name}: written interactively; rerun it with `runs execute`")
        elif entry.get("kind") == "notebook" and not (root / entry.get("html", "")).is_file():
            problems.append(f"{name}: HTML missing; rerun it with `runs execute`")
    if problems:
        raise WorkspaceError("run not ready to seal:\n  " + "\n  ".join(problems))
    _make_read_only(run_dir)
    row.update(
        status="key" if key else "sealed",
        tags=",".join(tags),
        date=_today().isoformat(),
        reason=reason,
        link=link,
    )
    write_registry(root, rows)
    messages = [f"{run_id} is {row['status']}; its files are now read-only"]
    if key:
        script = root / "recipes" / "hpc" / "promote.sh"
        if promote:
            if not script.is_file():
                raise WorkspaceError("recipes/hpc/promote.sh not found in the project")
            subprocess.run(["bash", str(script), run_id], check=True, cwd=root)
            messages.append(f"{run_id} copied to ARCHIVE")
        else:
            messages.append(
                f"on a cluster, copy it to ARCHIVE: recipes/hpc/promote.sh {run_id} (HPC-FLOW-002)"
            )
    return messages


def supersede(root: Path, run_id: str, *, by: str, reason: str) -> Path:
    """Move a run to ``results/_superseded/`` with ``DO_NOT_USE.md`` (``CODE-PROV-006``)."""
    rows = read_registry(root)
    row = rows.get(run_id)
    if row is None or row["status"] == "superseded":
        raise WorkspaceError(f"run {run_id} is not an active run in {RUNS_FILE}")
    if by not in rows or by == run_id:
        raise WorkspaceError(f"replacement run {by} is not in {RUNS_FILE}")
    if not reason.strip():
        raise WorkspaceError("state why the run must no longer be used")
    source = _run_dir(root, run_id)
    target = root / RESULTS / SUPERSEDED / run_id
    if source.is_dir():
        target.parent.mkdir(parents=True, exist_ok=True)
        os.replace(source, target)
        _atomic_write_text(
            target / "DO_NOT_USE.md",
            f"# Do not use {run_id}\n\n- Reason: {reason}\n- Replaced by: {by}\n"
            f"- Date: {_today().isoformat()}\n",
        )
    row.update(
        status="superseded", reason=reason, link=f"replaced by {by}", date=_today().isoformat()
    )
    write_registry(root, rows)
    return target


def _cited_runs(root: Path, run_ids: set[str]) -> dict[str, list[str]]:
    citations: dict[str, list[str]] = {}
    for folder in MAINTAINED_DIRS:
        base = root / folder
        if not base.is_dir():
            continue
        for path in _iter_files(base):
            if path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            for number, line in enumerate(_code_text(path).splitlines(), start=1):
                for token in RUN_TOKEN.findall(line):
                    if token in run_ids:
                        citations.setdefault(token, []).append(f"{_rel(root, path)}:{number}")
    return citations


def run_status(
    root: Path, *, registry_only: bool = False, max_open_days: int = DEFAULT_MAX_OPEN_DAYS
) -> list[Finding]:
    """Check the run registry, the sealed runs and the runs cited by maintained code.

    With ``registry_only`` (for CI, where ``results/`` does not exist) only ``RUNS.tsv``, its
    tags and the citations are checked. Otherwise sealed runs without their HTML, runs missing
    from the registry, old open runs, and cited runs produced by code that has changed since
    are reported too; the last one is a warning, because a sealed run of older code is valid
    history.
    """
    findings: list[Finding] = []
    try:
        rows = read_registry(root)
    except WorkspaceError as exc:
        return [_error("CODE-PROV-007", RUNS_FILE, str(exc))]
    allowed = allowed_tags(root)
    for run_id, row in rows.items():
        where = f"{RUNS_FILE}:{run_id}"
        if not RUN_ID.fullmatch(run_id):
            findings.append(
                _error("CODE-PROV-007", where, "run ID is not YYYYMMDD_<descriptor>[_N]")
            )
        if row["status"] not in STATUSES:
            findings.append(_error("CODE-PROV-007", where, f"unknown status '{row['status']}'"))
        tags = {t for t in row["tags"].split(",") if t}
        if tags and (allowed is None or tags - allowed):
            findings.append(_error("CODE-PROV-007", where, "tags outside the `Run tags:` list"))
        if registry_only:
            continue
        run_dir = _run_dir(root, run_id)
        if row["status"] in ("sealed", "key"):
            if not run_dir.is_dir():
                level = _error if row["status"] == "key" else _warning
                findings.append(
                    level(
                        "CODE-PROV-007", where, "folder missing (purged?); restore it from ARCHIVE"
                    )
                )
                continue
            for name, entry in _read_provenance(run_dir).get("writers", {}).items():
                if (
                    entry.get("kind") == "notebook"
                    and not (root / entry.get("html", "")).is_file()
                ):
                    findings.append(_error("CODE-NB-014", where, f"HTML of {name} missing"))
        if row["status"] == "open" and row["date"]:
            try:
                age = (_today() - dt.date.fromisoformat(row["date"])).days
            except ValueError:
                age = 0
            if age > max_open_days:
                findings.append(
                    _warning("CODE-PROV-007", where, f"open for {age} days; seal it or delete it")
                )
    if not registry_only and (root / RESULTS).is_dir():
        for child in sorted((root / RESULTS).iterdir()):
            if child.is_dir() and RUN_ID.fullmatch(child.name) and child.name not in rows:
                findings.append(
                    _warning(
                        "CODE-PROV-007",
                        _rel(root, child),
                        "run folder not in RUNS.tsv; create runs with `runs new`",
                    )
                )
    for run_id, places in sorted(_cited_runs(root, set(rows)).items()):
        status = rows[run_id]["status"]
        for place in places:
            if status == "superseded":
                findings.append(_error("CODE-PROV-006", place, f"cites superseded run {run_id}"))
            elif status == "open":
                findings.append(
                    _warning(
                        "CODE-PROV-007",
                        place,
                        f"cites open run {run_id}; seal it before relying on it",
                    )
                )
        if status in ("sealed", "key") and not registry_only:
            writers = _read_provenance(_run_dir(root, run_id)).get("writers", {})
            for name, entry in writers.items():
                source = root / name
                if (
                    entry.get("code_hash")
                    and source.is_file()
                    and code_hash(source) != entry["code_hash"]
                ):
                    findings.append(
                        _warning(
                            "CODE-NB-014",
                            places[0],
                            f"{run_id} was produced by an older version of {name}; "
                            "figures from it do not reflect today's code",
                        )
                    )
    return sorted(set(findings))


# ---------------------------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------------------------


def _report(findings: list[Finding], strict: bool) -> int:
    for finding in findings:
        print(finding)
    errors = [f for f in findings if f.level == "ERROR" or strict]
    if not findings:
        print("OK")
    return 1 if errors else 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="workspace", description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--root", type=Path, default=None, help="project root (default: found from here)"
    )
    groups = parser.add_subparsers(dest="group", required=True)

    research = groups.add_parser("research", help="exploratory work in _research/ and _sandbox/")
    rcmd = research.add_subparsers(dest="command", required=True)
    for name, text in (("init", "create _research/YYYYMMDD_<topic>/notes.md"),
                       ("init-env", "create _sandbox/YYYYMMDD_<name>/notes.md")):  # fmt: skip
        sub = rcmd.add_parser(name, help=text)
        sub.add_argument("topic")
        sub.add_argument("--date")
    check = rcmd.add_parser(
        "check", help="check that the maintained analysis ignores exploratory work"
    )
    check.add_argument("--strict", action="store_true")
    decision = rcmd.add_parser("decision", help="print a decisions-log entry (CODE-PROJ-009)")
    decision.add_argument("--date")
    decision.add_argument("--title", required=True)
    decision.add_argument("--question", required=True)
    decision.add_argument("--verdict", choices=VERDICTS, required=True)
    decision.add_argument("--reason", default="")
    decision.add_argument("--folder", default="")
    decision.add_argument("--inputs", default="")
    decision.add_argument("--procedure", default="")
    decision.add_argument("--outcome", default="")
    decision.add_argument("--after-seeing-data", choices=("yes", "no"))
    decision.add_argument("--reproducibility", choices=REPRODUCIBILITY, default="")
    decision.add_argument("--commit", default="")
    decision.add_argument("--promoted-path", default="")

    notebooks = groups.add_parser("notebooks", help="maintained notebooks in src/notebooks/")
    ncmd = notebooks.add_subparsers(dest="command", required=True)
    ncheck = ncmd.add_parser(
        "check", help="names, outputs, parameters cell, anti-patterns, README route"
    )
    ncheck.add_argument("--max-cell-lines", type=int, default=DEFAULT_MAX_CELL_LINES)
    ncheck.add_argument("--allow-two-digit", action="store_true", help="accept legacy 01_ names")
    ncheck.add_argument("--strict", action="store_true")
    nindex = ncmd.add_parser("index", help="check or rewrite the README notebook route")
    nindex.add_argument("--write", action="store_true")

    runs = groups.add_parser("runs", help="run directories, RUNS.tsv and sealing")
    ucmd = runs.add_subparsers(dest="command", required=True)
    new = ucmd.add_parser("new", help="create results/YYYYMMDD_<descriptor>/ and its open row")
    new.add_argument("descriptor")
    new.add_argument("--date")
    run = ucmd.add_parser(
        "execute", help="run notebooks with papermill into a run and export HTML"
    )
    run.add_argument("notebooks", nargs="+")
    run.add_argument("--run", required=True)
    run.add_argument(
        "-p", "--parameter", nargs=2, action="append", default=[], metavar=("NAME", "VALUE")
    )
    run.add_argument("--overwrite", action="store_true")
    run.add_argument(
        "--yes-heavy", action="store_true", help="the user approved running heavy notebooks"
    )
    run.add_argument("--kernel")
    sealp = ucmd.add_parser("seal", help="seal a run: check HTML, make read-only, update RUNS.tsv")
    sealp.add_argument("run_id")
    sealp.add_argument("--reason", required=True)
    sealp.add_argument("--link", default="")
    sealp.add_argument("--tag", action="append", default=[])
    sealp.add_argument("--key", action="store_true", help="milestone run: never deleted")
    sealp.add_argument("--promote", action="store_true", help="with --key, copy to ARCHIVE")
    sup = ucmd.add_parser(
        "supersede", help="move a run to results/_superseded/ with DO_NOT_USE.md"
    )
    sup.add_argument("run_id")
    sup.add_argument("--by", required=True)
    sup.add_argument("--reason", required=True)
    stat_ = ucmd.add_parser("status", help="check RUNS.tsv, sealed runs and cited runs")
    stat_.add_argument("--registry-only", action="store_true", help="for CI: no results/ needed")
    stat_.add_argument("--max-open-days", type=int, default=DEFAULT_MAX_OPEN_DAYS)
    stat_.add_argument("--strict", action="store_true")
    return parser


def _yaml_scalar(value: str) -> object:
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line; return the exit status."""
    args = _parser().parse_args(argv)
    root = args.root.resolve() if args.root else find_root()
    try:
        if args.group == "research":
            if args.command in ("init", "init-env"):
                folder = init_exploration(
                    root, args.topic, date=args.date, env=args.command == "init-env"
                )
                print(_rel(root, folder))
                return 0
            if args.command == "check":
                return _report(check_exploration(root), args.strict)
            seen = None if args.after_seeing_data is None else args.after_seeing_data == "yes"
            print(
                decision_entry(
                    date=args.date or _today().isoformat(),
                    title=args.title,
                    question=args.question,
                    verdict=args.verdict,
                    folder=args.folder,
                    reason=args.reason,
                    inputs=args.inputs,
                    procedure=args.procedure,
                    outcome=args.outcome,
                    after_seeing_data=seen,
                    reproducibility=args.reproducibility,
                    commit=args.commit,
                    promoted_path=args.promoted_path,
                ),
                end="",
            )
            return 0
        if args.group == "notebooks":
            if args.command == "check":
                findings = check_notebooks(
                    root, max_cell_lines=args.max_cell_lines, allow_two_digit=args.allow_two_digit
                )
                return _report(findings, args.strict)
            return _report(update_index(root, write=args.write), False)
        if args.command == "new":
            print(new_run(root, args.descriptor, date=args.date))
            return 0
        if args.command == "execute":
            parameters = {name: _yaml_scalar(value) for name, value in args.parameter}
            for html in execute(
                root,
                args.notebooks,
                args.run,
                parameters=parameters,
                overwrite=args.overwrite,
                allow_heavy=args.yes_heavy,
                kernel=args.kernel,
            ):
                print(_rel(root, html))
            return 0
        if args.command == "seal":
            for message in seal(
                root,
                args.run_id,
                reason=args.reason,
                link=args.link,
                tags=args.tag,
                key=args.key,
                promote=args.promote,
            ):
                print(message)
            return 0
        if args.command == "supersede":
            print(_rel(root, supersede(root, args.run_id, by=args.by, reason=args.reason)))
            return 0
        return _report(
            run_status(root, registry_only=args.registry_only, max_open_days=args.max_open_days),
            args.strict,
        )
    except (WorkspaceError, FileExistsError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as exc:
        print(
            f"ERROR: command failed ({exc.returncode}): {' '.join(map(str, exc.cmd))}",
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
