"""The live state of a project next to its handoff files, for the start and end of a session.

Rules ``AGT-SESS-001`` to ``AGT-SESS-003``, ``CODE-PROV-007`` (end of a session),
``CODE-PROV-009`` (a copy off the machine) and ``HPC-AGENT-004`` (quotas). The report only reads:
it never edits a handoff.
"""

from __future__ import annotations

import datetime as dt
import os
import shlex
import shutil
import subprocess
from pathlib import Path

from .core import EXPLORATORY_ROOTS, _git, _project_setting, _rel, _today
from .runs import read_registry, run_status

HANDOFFS = "handoffs"
DEFAULT_STALE_DAYS = 14


def _date(stamp: float) -> str:
    return dt.datetime.fromtimestamp(stamp).date().isoformat()


def _changed_at(root: Path, path: Path) -> float:
    stamp = _git(root, "log", "-1", "--format=%ct", "--", _rel(root, path))
    if stamp:
        return float(stamp)
    return path.stat().st_mtime


def _run(command: list[str]) -> list[str]:
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return [f"could not run {command[0]}: {exc}"]
    lines = (result.stdout or result.stderr).splitlines()
    return [line for line in lines if line.strip()]


def _git_lines(root: Path) -> tuple[list[str], float | None]:
    branch = _git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if branch is None:
        return ["Git: not a repository"], None
    changes = len((_git(root, "status", "--porcelain") or "").splitlines())
    ahead = _git(root, "rev-list", "--count", "@{u}..HEAD")
    pushed = "no upstream" if ahead is None else f"{ahead} commits not pushed"
    lines = [f"Branch: {branch} ({changes} changes not committed; {pushed})"]
    last = _git(root, "log", "-1", "--format=%ct %h %s")
    if not last:
        return lines, None
    stamp, _, rest = last.partition(" ")
    lines.append(f"Last commit: {_date(float(stamp))} {rest}")
    return lines, float(stamp)


def _handoff_lines(root: Path, last_commit: float | None) -> list[str]:
    files = sorted((root / HANDOFFS).glob("*.md")) if (root / HANDOFFS).is_dir() else []
    if not files:
        return ["Handoffs: none; keep the changing state in handoffs/CURRENT.md (AGT-SESS-001)"]
    lines = ["Handoffs (check each against the state above, AGT-SESS-002):"]
    for path in files:
        changed = _changed_at(root, path)
        note = ""
        if last_commit is not None and changed < last_commit:
            days = (last_commit - changed) / 86400
            note = f"; {days:.0f} days older than the last commit: update it if the state changed"
        lines.append(f"  {_rel(root, path)}: changed {_date(changed)}{note}")
    return lines


def _backup_lines(root: Path) -> list[str]:
    declared = _project_setting(root, "Backup")
    if declared:
        return [f"Backup: {declared}"]
    return [
        "Backup: not declared in PROJECT_CONTEXT.md; notes, `_research/`, `_sandbox/` and "
        "environment specifications outside Git may exist only on this machine (CODE-PROV-009)"
    ]


def _run_lines(root: Path) -> list[str]:
    rows = read_registry(root)
    open_runs = [row for row in rows.values() if row["status"] == "open"]
    lines = [f"Open runs: {len(open_runs)} (seal or delete the ones this session used)"]
    for row in sorted(open_runs, key=lambda r: r["run_id"]):
        lines.append(f"  {row['run_id']} (since {row['date'] or 'unknown'})")
    findings = run_status(root)
    errors = sum(f.level == "ERROR" for f in findings)
    lines.append(
        f"Run status: {errors} errors, {len(findings) - errors} warnings "
        "(details: workspace runs status)"
    )
    return lines


def _exploration_lines(root: Path, stale_days: int) -> list[str]:
    stale = []
    for name in EXPLORATORY_ROOTS:
        base = root / name
        if not base.is_dir():
            continue
        for folder in sorted(p for p in base.iterdir() if p.is_dir()):
            notes = folder / "notes.md"
            stamp = notes.stat().st_mtime if notes.is_file() else folder.stat().st_mtime
            age = (_today() - dt.date.fromtimestamp(stamp)).days
            if age > stale_days:
                stale.append(f"  {_rel(root, folder)}: notes.md unchanged for {age} days")
    if not stale:
        return []
    return [f"Exploratory folders without notes changes in {stale_days} days:", *stale]


def _cluster_lines() -> list[str]:
    lines = []
    if shutil.which("squeue"):
        user = os.environ.get("USER", "")
        jobs = _run(["squeue", "-h", "-u", user, "-o", "%i %j %T %M"]) if user else []
        lines.append(f"Slurm jobs: {len(jobs)}")
        lines.extend(f"  {job}" for job in jobs)
    command = os.environ.get("PROJECT_QUOTA_CMD")
    if command:
        lines.append(f"Quota ({command}; report usage above about 80%, HPC-AGENT-004):")
        lines.extend(f"  {line}" for line in _run(shlex.split(command)))
    return lines


def session_report(root: Path, *, stale_days: int = DEFAULT_STALE_DAYS) -> list[str]:
    """Return the lines of the session report.

    Parameters
    ----------
    root : Path
        Project root.
    stale_days : int, default 14
        Age after which an exploratory folder's ``notes.md`` is listed as unchanged.

    Returns
    -------
    list[str]
        Git state, handoff files and their age against the last commit, the declared backup,
        open runs and the run status, stale exploratory folders, and on a cluster the user's
        jobs and quota.
    """
    git_lines, last_commit = _git_lines(root)
    return [
        *git_lines,
        *_handoff_lines(root, last_commit),
        *_backup_lines(root),
        *_run_lines(root),
        *_exploration_lines(root, stale_days),
        *_cluster_lines(),
    ]
