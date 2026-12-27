"""Shared constants, findings, settings and file helpers of the workspace tool."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
from collections.abc import Iterator
from dataclasses import dataclass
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
