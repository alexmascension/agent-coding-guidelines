"""Project checks: documentation, ``PROJECT_CONTEXT.md``, guide versions and repository hygiene.

Rules ``CODE-PROJ-008``, ``CODE-PROJ-012``, ``CODE-PROJ-013``, ``CODE-PROJ-016``, ``CODE-VCS-005``,
``CODE-REPRO-004``, ``CODE-LIC-002``, ``CODE-CONF-002``, ``CODE-PROV-002``, ``CODE-PIPE-004``,
``CODE-PIPE-005``, ``HPC-STOR-004`` and ``HPC-ENV-003``. Only ``--online`` reaches the network.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

from .core import (
    BACKTICK,
    MD_LINK,
    Finding,
    _code_text,
    _error,
    _git,
    _iter_files,
    _project_setting,
    _rel,
    _warning,
)
from .provenance import cache_findings, cluster_work
from .research import _ignored

CONTEXT = "PROJECT_CONTEXT.md"
REQUIRED_DOCS = (
    "AGENTS.md",
    CONTEXT,
    "README.md",
    "guidelines/CODING_GUIDELINES.md",
    "guidelines/AGENTIC_GUIDELINES.md",
    "guidelines/routing/CORE.md",
    "guidelines/routing/ROUTER.md",
)
GLOSSARY = "guidelines/GLOSSARY.md"  # a warning: projects adopted before it existed lack it
CONTEXT_SECTIONS = (
    "Purpose",
    "Stack",
    "Layout",
    "Domain vocabulary",
    "Data model and invariants",
    "Conventions",
    "Interfaces",
    "Overrides",
    "Decisions log",
)
SECTION = re.compile(r"^##\s+(\d+)\.\s+(.+?)\s*$")
GUIDE_VERSION = re.compile(r"Version (\d+\.\d+\.\d+)")
ADOPTED = re.compile(r"([A-Z][A-Z0-9_]*_GUIDELINES\.md)\s+v?(\d+\.\d+\.\d+)")
MUST_IGNORE = ("data", "results")
SHOULD_IGNORE = (".venv", "__pycache__", ".ipynb_checkpoints")
ENV_SPECS = ("environment.yml", "environment.yaml")
LOCKFILES = ("conda-lock.yml", "environment.export.yml")
LICENCE_NAMES = re.compile(
    r"^(third[-_]party[-_])?licen[cs]es?([-_]inventory)?\.(csv|tsv|md|txt|json)$", re.I
)
CODE_DIRS = ("src", "scripts", "slurm", "workflow", "pipelines", "config")
CODE_SUFFIXES = frozenset(
    {
        ".py",
        ".r",
        ".sh",
        ".slurm",
        ".smk",
        ".nf",
        ".config",
        ".yaml",
        ".yml",
        ".toml",
        ".cfg",
        ".ipynb",
    }
)
ABSOLUTE = re.compile(
    r"(?<![\w.:/~$-])(/(?:home|Users|scratch|gpfs|lustre|mnt|data|storage|projects)/[^\s'\"`)]*"
    r"|\b[A-Za-z]:\\[^\s'\"`]+)"
)
SMALL_TABLE_MB = 5.0
FENCE = re.compile(r"^```(\w*)\s*$")
DEVIATION_FIELDS = (
    "id",
    "pipeline",
    "pinned",
    "step",
    "level",
    "fact",
    "reentry",
    "equivalence_test",
    "upstream",
    "return_condition",
)
CONDITIONS = ("schema_accepts", "first_release", "pipeline_includes", "issue_closed", "manual")
ISSUE_URL = re.compile(r"https://github\.com/([\w.-]+)/([\w.-]+)/(?:issues|pull)/(\d+)")
SITE_LINKS = {
    "data": "data",
    "work": "work",
    "results": "results",
    "logs": "logs",
    "images": "images",
    "_research_work": "_research",
    "_sandbox_work": "_sandbox",
}


# --- documents and PROJECT_CONTEXT.md ---------------------------------------------------------


def _documents(root: Path) -> list[Finding]:
    findings = [
        _error("CODE-PROJ-013", name, "missing from the required documentation set")
        for name in REQUIRED_DOCS
        if not (root / name).is_file()
    ]
    if not (root / GLOSSARY).is_file():
        findings.append(
            _warning("CODE-USE-001", GLOSSARY, "missing; copy it with the guides (CODE-PROJ-013)")
        )
    return findings


def _context_sections(text: str) -> list[Finding]:
    """Check the nine sections of ``PROJECT_CONTEXT.md`` (``CODE-PROJ-016``)."""
    lines = text.splitlines()
    found = [(i, SECTION.match(line)) for i, line in enumerate(lines)]
    heads = [(i, int(m.group(1)), m.group(2)) for i, m in found if m]
    findings = []
    titles = [title for _, _, title in heads]
    for number, expected in enumerate(CONTEXT_SECTIONS, start=1):
        if not any(t.lower().startswith(expected.lower()) for t in titles):
            findings.append(
                _error("CODE-PROJ-016", CONTEXT, f"section '{number}. {expected}' missing")
            )
    # The sections that are there must stand at their own position, with their own number,
    # whether or not another one is missing.
    last = 0
    for _, number, title in heads:
        position = next(
            (
                k
                for k, expected in enumerate(CONTEXT_SECTIONS, start=1)
                if title.lower().startswith(expected.lower())
            ),
            None,
        )
        if position is None:
            continue
        if number != position or position < last:
            if number == position:  # right number, wrong place
                where = f"comes after '{last}. {CONTEXT_SECTIONS[last - 1]}'"
            elif 1 <= number <= len(CONTEXT_SECTIONS):
                where = f"stands where '{number}. {CONTEXT_SECTIONS[number - 1]}' belongs"
            else:
                where = f"stands where section {position} belongs"
            message = f"sections out of order: '{number}. {title}' {where}"
            findings.append(_error("CODE-PROJ-016", CONTEXT, message))
            break
        last = position
    for k, (start, number, title) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        body = [line for line in lines[start + 1 : end] if line.strip()]
        if not body:
            findings.append(
                _error("CODE-PROJ-016", CONTEXT, f"'{number}. {title}' is empty; write `None.`")
            )
    return findings


def _major(version: str) -> int:
    return int(version.split(".")[0])


def _adopted_guides(root: Path) -> list[Finding]:
    """Compare the ``Adopted guides:`` line with the guide copies (``CODE-PROJ-008``)."""
    copies = {}
    for path in sorted((root / "guidelines").glob("*_GUIDELINES.md")):
        match = GUIDE_VERSION.search(path.read_text(encoding="utf-8")[:2000])
        copies[path.name] = match.group(1) if match else None
    line = _project_setting(root, "Adopted guides")
    if line is None:
        if not copies:
            return []
        return [
            _error(
                "CODE-PROJ-008",
                CONTEXT,
                "start *Overrides* with `Adopted guides: CODING_GUIDELINES.md <version>, ...`",
            )
        ]
    listed = dict(ADOPTED.findall(line))
    findings = []
    for name, version in sorted(listed.items()):
        copy = copies.get(name, "absent")
        if copy == "absent":
            findings.append(_error("CODE-PROJ-008", name, "listed as adopted but not copied"))
        elif copy is None:
            findings.append(_error("CODE-PROJ-008", f"guidelines/{name}", "no version line"))
        elif _major(copy) != _major(version):
            findings.append(
                _error(
                    "CODE-USE-007",
                    f"guidelines/{name}",
                    f"copy is {copy} but *Overrides* were written for {version}: a MAJOR "
                    "change may retire rules or change their meaning (identifiers are never "
                    "reassigned); review the overrides that point to them, then update the line",
                )
            )
        elif copy != version:
            findings.append(
                _warning(
                    "CODE-PROJ-008",
                    f"guidelines/{name}",
                    f"copy is {copy}, `Adopted guides:` says {version}; update the line",
                )
            )
    for name in sorted(set(copies) - set(listed)):
        findings.append(_error("CODE-PROJ-008", f"guidelines/{name}", "copied but not listed"))
    return findings


# --- repository hygiene ------------------------------------------------------------------------


def _gitignore(root: Path) -> list[Finding]:
    findings = []
    for names, level in ((MUST_IGNORE, _error), (SHOULD_IGNORE, _warning)):
        for name in names:
            if not _ignored(root, name):
                findings.append(
                    level("CODE-VCS-005", ".gitignore", f"'{name}/' is not ignored; add '{name}/'")
                )
    return findings


def _changed_at(root: Path, name: str) -> float:
    """Return when a file last changed: its last commit, else its modification time."""
    stamp = _git(root, "log", "-1", "--format=%ct", "--", name)
    if stamp:
        return float(stamp)
    return (root / name).stat().st_mtime


def _environment_files(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    specs = [name for name in (*ENV_SPECS, "pyproject.toml") if (root / name).is_file()]
    if not any(name in ENV_SPECS for name in specs):
        return findings
    locks = [name for name in LOCKFILES if (root / name).is_file()]
    if not locks:
        findings.append(
            _error(
                "CODE-REPRO-004",
                ENV_SPECS[0],
                "no lockfile: export conda-lock.yml or environment.export.yml (CODE-LANG-007)",
            )
        )
        return findings
    newest_spec = max(specs, key=lambda name: _changed_at(root, name))
    lock = max(locks, key=lambda name: _changed_at(root, name))
    if _changed_at(root, lock) < _changed_at(root, newest_spec):
        findings.append(
            _warning("CODE-REPRO-004", lock, f"older than {newest_spec}; regenerate it")
        )
    declared = _project_setting(root, "Licence inventory") or _project_setting(
        root, "License inventory"
    )
    if declared:
        inventory = declared.split()[0]
        if not (root / inventory).is_file():
            findings.append(
                _error("CODE-LIC-002", inventory, "declared licence inventory missing")
            )
            return findings
    else:
        candidates = [
            p.name for p in root.iterdir() if p.is_file() and LICENCE_NAMES.match(p.name)
        ]
        if not candidates:
            findings.append(
                _warning(
                    "CODE-LIC-002",
                    CONTEXT,
                    "no licence inventory found; generate one and name it in `Licence inventory:`",
                )
            )
            return findings
        inventory = candidates[0]
    if _changed_at(root, inventory) < _changed_at(root, lock):
        findings.append(_warning("CODE-LIC-002", inventory, f"older than {lock}; regenerate it"))
    return findings


def _code_lines(path: Path) -> list[str]:
    if path.suffix == ".ipynb":
        return _code_text(path).splitlines()
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return []


def _absolute_paths(root: Path) -> list[Finding]:
    """Find absolute or machine-specific paths in code (``CODE-CONF-002``, ``HPC-STOR-003``)."""
    findings = []
    for folder in CODE_DIRS:
        base = root / folder
        if not base.is_dir():
            continue
        for path in _iter_files(base):
            rel = _rel(root, path)
            if path.suffix.lower() not in CODE_SUFFIXES or rel.startswith("config/sites/"):
                continue
            level = _error if folder == "src" else _warning
            for number, line in enumerate(_code_lines(path), start=1):
                if line.lstrip().startswith("#"):
                    continue
                for match in ABSOLUTE.finditer(line):
                    findings.append(
                        level(
                            "CODE-CONF-002",
                            f"{rel}:{number}",
                            f"absolute path {match.group(0)}; pass it in or derive it from the "
                            "project root or a PROJECT_* variable",
                        )
                    )
    return findings


def _tracked_files(root: Path) -> list[Finding]:
    """Report data, results and large files tracked by git (``CODE-PROV-002``)."""
    listing = _git(root, "ls-files", "-z")
    if not listing:
        return []
    context_path = root / CONTEXT
    context = context_path.read_text(encoding="utf-8") if context_path.is_file() else ""
    findings = []
    for name in sorted(filter(None, listing.split("\0"))):
        path = root / name
        if not path.is_file() or path.is_symlink():
            continue
        size_mb = path.stat().st_size / 1e6
        top = Path(name).parts[0]
        if top in MUST_IGNORE and name not in context:
            findings.append(
                _error(
                    "CODE-PROV-002",
                    name,
                    "tracked under data/ or results/ but not listed in PROJECT_CONTEXT.md as a "
                    "small derived table with the script that regenerates it",
                )
            )
        elif size_mb > SMALL_TABLE_MB:
            findings.append(
                _warning("CODE-PROV-002", name, f"{size_mb:.1f} MB tracked by git; keep it out")
            )
    return findings


def _strip_fences(text: str) -> str:
    kept, inside = [], False
    for line in text.splitlines():
        if FENCE.match(line.strip()):
            inside = not inside
            continue
        if not inside:
            kept.append(line)
    return "\n".join(kept)


def _map_paths(root: Path) -> list[Finding]:
    """Check the paths and links named by ``CODE_MAP.md`` and ``README.md`` (``CODE-PROJ-012``).

    A broken link is an error. A path in backticks that does not exist is a warning, because
    prose also names paths of other projects; gitignored (generated) paths are skipped.
    """
    tops = {p.name for p in root.iterdir()}
    findings = []
    for doc in ("CODE_MAP.md", "README.md"):
        path = root / doc
        if not path.is_file():
            continue
        text = _strip_fences(path.read_text(encoding="utf-8"))
        for href in MD_LINK.findall(text):
            target = href.partition("#")[0]
            if not target or "://" in target or target.startswith("mailto:"):
                continue
            if not (root / target).exists():
                findings.append(_error("CODE-PROJ-012", doc, f"broken link {href}"))
        for token in BACKTICK.findall(text):
            token = token.strip()
            if (
                "/" not in token
                or re.search(r"[\s<>*{}$~|]", token)
                or "://" in token
                or token.startswith(("/", "-", "."))
                or Path(token).parts[0] not in tops
            ):
                continue
            name = token.split(":")[0].rstrip("/")
            if not (root / name).exists() and not _ignored(root, name):
                findings.append(
                    _warning("CODE-PROJ-012", doc, f"names {token}, which does not exist")
                )
    return findings


# --- pipeline deviations ----------------------------------------------------------------------


def _deviation_blocks(text: str) -> list[str]:
    blocks, current, inside = [], [], False
    for line in text.splitlines():
        fence = FENCE.match(line.strip())
        if fence and not inside:
            inside, current = True, []
            continue
        if fence and inside:
            inside = False
            if any(row.startswith("pipeline_deviations:") for row in current):
                blocks.append("\n".join(current))
            continue
        if inside:
            current.append(line)
    return blocks


def load_deviations(root: Path) -> tuple[list[dict] | None, list[Finding]]:
    """Return the ``pipeline_deviations`` entries of ``PROJECT_CONTEXT.md`` (``CODE-PIPE-004``)."""
    path = root / CONTEXT
    if not path.is_file():
        return None, []
    blocks = _deviation_blocks(path.read_text(encoding="utf-8"))
    if not blocks:
        return None, []
    try:
        import yaml
    except ImportError:
        return None, [
            _warning("CODE-PIPE-004", CONTEXT, "install PyYAML to check pipeline_deviations")
        ]
    if len(blocks) > 1:
        return None, [_error("CODE-PIPE-004", CONTEXT, "more than one pipeline_deviations block")]
    try:
        data = yaml.safe_load(blocks[0]) or {}
    except yaml.YAMLError as exc:
        return None, [_error("CODE-PIPE-004", CONTEXT, f"pipeline_deviations is not YAML: {exc}")]
    entries = data.get("pipeline_deviations") or []
    if not isinstance(entries, list):
        return None, [_error("CODE-PIPE-004", CONTEXT, "pipeline_deviations must be a list")]
    return entries, []


def _check_deviation(root: Path, entry: object, seen: set[str]) -> list[Finding]:
    if not isinstance(entry, dict):
        return [_error("CODE-PIPE-004", CONTEXT, "each deviation must be a mapping")]
    name = str(entry.get("id") or "deviation without id")
    where = f"{CONTEXT}:{name}"
    findings = []
    missing = [f for f in DEVIATION_FIELDS if entry.get(f) in (None, "")]
    if missing:
        findings.append(_error("CODE-PIPE-004", where, f"missing {', '.join(missing)}"))
    if name in seen:
        findings.append(_error("CODE-PIPE-004", where, "duplicate id"))
    seen.add(name)
    level = entry.get("level")
    if level is not None and level not in (1, 2, 3, 4, 5):
        findings.append(_error("CODE-PIPE-004", where, "level must be 1 to 5 (CODE-PIPE-002)"))
    if level in (4, 5):
        confirmed = entry.get("confirmed")
        # YAML 1.1 reads the key `on` as true, as in the example of CODE-PIPE-004.
        when = confirmed.get("on", confirmed.get(True)) if isinstance(confirmed, dict) else None
        if not (isinstance(confirmed, dict) and confirmed.get("by") and when):
            findings.append(
                _error("CODE-PIPE-004", where, "levels 4 and 5 need confirmed: {by:, on:}")
            )
    condition = entry.get("return_condition")
    if condition is not None and (
        not isinstance(condition, dict)
        or len(condition) != 1
        or next(iter(condition)) not in CONDITIONS
    ):
        findings.append(
            _error(
                "CODE-PIPE-004",
                where,
                f"return_condition must be one of {', '.join(CONDITIONS)}",
            )
        )
    test = str(entry.get("equivalence_test") or "")
    if test.endswith((".py", ".R", ".sh")) and not (root / test).exists():
        findings.append(_error("CODE-PIPE-003", where, f"equivalence test {test} not found"))
    return findings


def _fetch(url: str) -> bytes:
    headers = {"User-Agent": "agent-coding-guidelines-workspace"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read()


def _version_tuple(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", text)[:3])


def _latest_release(repo: str) -> str:
    data = json.loads(_fetch(f"https://api.github.com/repos/{repo}/releases/latest"))
    return str(data["tag_name"])


def _schema_property(schema: dict, param: str) -> dict | None:
    stack = [schema]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            props = node.get("properties")
            if isinstance(props, dict) and isinstance(props.get(param), dict):
                return props[param]
            stack.extend(node.values())
        elif isinstance(node, list):
            stack.extend(node)
    return None


def condition_met(entry: dict) -> bool | None:
    """Evaluate a typed return condition against GitHub; ``None`` when it cannot be decided."""
    kind, value = next(iter(entry["return_condition"].items()))
    repo = str(entry.get("pipeline", ""))
    if kind == "issue_closed":
        match = ISSUE_URL.search(str(value))
        if not match:
            return None
        owner, name, number = match.groups()
        data = json.loads(_fetch(f"https://api.github.com/repos/{owner}/{name}/issues/{number}"))
        return data.get("state") == "closed"
    if "/" not in repo:
        return None
    tag = _latest_release(repo)
    if kind == "first_release":
        return _version_tuple(tag) >= _version_tuple(str(value))
    if kind == "schema_accepts" and isinstance(value, dict):
        schema = json.loads(
            _fetch(f"https://raw.githubusercontent.com/{repo}/{tag}/nextflow_schema.json")
        )
        prop = _schema_property(schema, str(value.get("param")))
        if prop is None:
            return False
        wanted = str(value.get("value"))
        if "enum" in prop:
            return wanted in [str(v) for v in prop["enum"]]
        if "pattern" in prop:
            return re.fullmatch(prop["pattern"], wanted) is not None
        return True
    if kind == "pipeline_includes":
        text = _fetch(f"https://raw.githubusercontent.com/{repo}/{tag}/modules.json").decode()
        return str(value) in text
    return None


def _deviations(root: Path, online: bool) -> list[Finding]:
    entries, findings = load_deviations(root)
    if not entries:
        return findings
    seen: set[str] = set()
    for entry in entries:
        findings.extend(_check_deviation(root, entry, seen))
    if not online or any(f.level == "ERROR" for f in findings):
        return findings
    for entry in entries:
        where = f"{CONTEXT}:{entry.get('id')}"
        kind = next(iter(entry["return_condition"]))
        if kind == "manual":
            findings.append(
                _warning("CODE-PIPE-005", where, "manual return condition: review it this release")
            )
            continue
        try:
            met = condition_met(entry)
        except (OSError, ValueError, KeyError, urllib.error.URLError) as exc:
            findings.append(_warning("CODE-PIPE-005", where, f"could not check {kind}: {exc}"))
            continue
        if met:
            findings.append(
                _warning(
                    "CODE-PIPE-005",
                    where,
                    f"return condition {kind} is met: return to the pipeline; previous outputs "
                    "become stale (CODE-IFACE-003)",
                )
            )
        elif met is None:
            findings.append(_warning("CODE-PIPE-005", where, f"{kind} could not be decided"))
    return findings


# --- cluster ----------------------------------------------------------------------------------


def _site_links(root: Path) -> list[Finding]:
    """Check the role links of a cluster site (``HPC-STOR-004``)."""
    work = cluster_work(root)
    if work is None:
        return []
    expected = {name: work / target for name, target in SITE_LINKS.items()}
    archive = os.environ.get("PROJECT_ARCHIVE")
    if archive:
        expected["archive"] = Path(archive).expanduser()
    findings = []
    for name, target in expected.items():
        link = root / name
        if not link.is_symlink():
            findings.append(
                _error(
                    "HPC-STOR-004",
                    name,
                    f"not a link to {target}; run recipes/hpc/setup_storage.sh",
                )
            )
        elif link.resolve() != target.resolve():
            findings.append(
                _error("HPC-STOR-004", name, f"points to {link.resolve()}, expected {target}")
            )
    return findings


def check_project(root: Path, *, online: bool = False) -> list[Finding]:
    """Run every project check; ``online`` also evaluates pipeline return conditions on GitHub.

    Returns
    -------
    list[Finding]
        Errors and warnings, sorted.
    """
    findings = _documents(root)
    context = root / CONTEXT
    if context.is_file():
        findings += _context_sections(context.read_text(encoding="utf-8"))
        findings += _adopted_guides(root)
    findings += _gitignore(root)
    findings += _environment_files(root)
    findings += _absolute_paths(root)
    findings += _tracked_files(root)
    findings += _map_paths(root)
    findings += _deviations(root, online)
    findings += _site_links(root)
    findings += cache_findings(root)
    return sorted(set(findings))
