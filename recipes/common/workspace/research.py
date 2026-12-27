"""Exploratory roots and decisions-log entries.

Rules ``AGT-EXP-001`` to ``AGT-EXP-003``, ``CODE-EXP-001``, ``CODE-EXP-002`` and ``CODE-PROJ-009``.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from .core import (
    ENV_NOTES_TEMPLATE,
    EXPLORATORY_REF,
    EXPLORATORY_ROOTS,
    LINK_SCAN_DIRS,
    MAINTAINED_DIRS,
    NOTES_TEMPLATE,
    SKIP_DIRS,
    TEXT_SUFFIXES,
    TOPIC,
    WORK_LINKS,
    Finding,
    WorkspaceError,
    _atomic_write_text,
    _code_text,
    _date_token,
    _dvc_findings,
    _error,
    _iso,
    _iter_files,
    _rel,
)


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
