"""Analysis runs: registry, provenance, execution, sealing and status.

Rules ``CODE-PROV-003`` to ``CODE-PROV-007``.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import time
import warnings
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from .core import (
    DEFAULT_MAX_OPEN_DAYS,
    DEV_RUN,
    EXPLORATORY_ROOTS,
    MAINTAINED_DIRS,
    NOTEBOOK_DIR,
    PROVENANCE,
    RESULTS,
    RUN_ID,
    RUN_TOKEN,
    RUNS_FILE,
    RUNS_HEADER,
    STATUSES,
    SUPERSEDED,
    TEXT_SUFFIXES,
    WORK_LINKS,
    Finding,
    RunClosedError,
    WorkspaceError,
    _atomic_write_text,
    _code_text,
    _date_token,
    _error,
    _git,
    _iso,
    _iter_files,
    _rel,
    _today,
    _warning,
    allowed_tags,
    code_hash,
    find_root,
    heavy_thresholds,
)
from .notebooks import (
    Notebook,
    discover_notebooks,
    parameter_defaults,
    resolve_declarations,
)
from .provenance import (
    ToolError,
    accounting,
    cache_findings,
    call,
    cluster_work,
    environment,
    input_checksums,
    job,
    patch_applies,
    require_results_in_work,
    source_state,
    store_environment,
)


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


def _update_writer(
    run_dir: Path, writer: str, fields: dict, *, env: dict | None = None, reset: bool = False
) -> None:
    """Merge ``fields`` (and an environment, stored once) into a writer's provenance entry."""
    data = _read_provenance(run_dir)
    writers = data.setdefault("writers", {})
    entry = writers.get(writer, {})
    if reset:  # a new execution starts afresh, but keeps the files the writer has produced
        entry = {"outputs": entry["outputs"]} if "outputs" in entry else {}
    entry.update(fields)
    if env is not None:
        entry["environment"] = store_environment(data, env)
    writers[writer] = entry
    _write_provenance(run_dir, data)


def _warn_caches(root: Path) -> None:
    for finding in cache_findings(root):
        warnings.warn(f"{finding.rule} {finding.path}: {finding.message}", stacklevel=3)


RESERVED_PARAMETERS = ("RUN_ID", "OVERWRITE")  # injected by `runs execute`, never by hand


def _refuse_in_job(root: Path, action: str) -> None:
    """Refuse to write ``RUNS.tsv`` from a cluster job: it sits in ``CODE`` (``HPC-FLOW-002``)."""
    if os.environ.get("SLURM_JOB_ID") and cluster_work(root) is not None:
        raise WorkspaceError(
            f"{action} writes {RUNS_FILE}, which sits in CODE; jobs write only to WORK: "
            "run it on a login node (HPC-FLOW-002)"
        )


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
    require_results_in_work(root)
    _refuse_in_job(root, "`runs new`")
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
    writer: str = ""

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
        if self.run_id != DEV_RUN and self.writer:
            # The producer of each file, for the deposit manifest (CODE-DEPO-004).
            data = _read_provenance(self.dir)
            entry = data.setdefault("writers", {}).setdefault(self.writer, {})
            relative = target.relative_to(self.dir).as_posix()
            if relative not in entry.setdefault("outputs", []):
                entry["outputs"].append(relative)
                _write_provenance(self.dir, data)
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

    def call(
        self,
        command: Sequence[str | os.PathLike],
        *,
        version_args: tuple[str, ...] = ("--version",),
        cwd: Path | None = None,
        env: dict[str, str] | None = None,
        stdout=None,
    ) -> subprocess.CompletedProcess:
        """Run an external tool and record its command and version in the run's provenance.

        The command is an argument list, never a shell string (``CODE-EXT-001``). A missing
        executable fails before the tool starts (``CODE-EXT-002``); every call is recorded under
        ``commands`` with the tool's version (``CODE-EXT-003``); a non-zero exit raises
        :class:`ToolError` with the tail of stderr (``CODE-EXT-004``). ``version_args`` is what
        makes the tool print its version (``("version",)`` for some). Pass ``stdout`` (an open
        file) for tools that write their result to standard output.

        Raises
        ------
        ToolError
            If the tool exits with a non-zero status; the call is recorded first.
        """
        try:
            result, record = call(
                command if isinstance(command, (str, bytes)) else list(command),
                version_args=version_args,
                cwd=cwd,
                env=env,
                stdout=stdout,
            )
        except ToolError as exc:
            self._log_command(exc.record)
            raise
        self._log_command(record)
        return result

    def _log_command(self, record: dict) -> None:
        if self.run_id == DEV_RUN:
            return
        data = _read_provenance(self.dir)
        data.setdefault("commands", []).append({"writer": self.writer, **record})
        _write_provenance(self.dir, data)


def open_run(
    run_id: str = DEV_RUN,
    *,
    root: Path | str | None = None,
    writer: str | None = None,
    overwrite: bool = False,
    inputs: Sequence[str] = (),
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
    inputs : sequence of str, optional
        Project-relative paths a script reads; their checksums go to the provenance. Notebooks
        run by ``runs execute`` get theirs from their declared inputs.

    The writer's entry also records the Python environment with its package versions and, in a
    Slurm job, the job, node and container image (``HPC-PROV-001``). On a cluster site the run
    is refused when ``results/`` does not resolve into ``WORK`` (``HPC-FLOW-002``), and caches
    outside ``WORK`` raise a warning (``HPC-ENV-003``).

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
    require_results_in_work(base)
    _warn_caches(base)
    if run_id == DEV_RUN:
        run = Run(DEV_RUN, base, overwrite=True)
        run.dir.mkdir(parents=True, exist_ok=True)
        return run
    if not RUN_ID.fullmatch(run_id):
        raise WorkspaceError(f"run ID {run_id!r} must be YYYYMMDD_<descriptor>[_N] or 'dev'")
    rows = read_registry(base)
    row = rows.get(run_id)
    if row is None:
        if os.environ.get("SLURM_JOB_ID") and cluster_work(base) is not None:
            raise WorkspaceError(
                f"run {run_id} is not in {RUNS_FILE}: register it with `workspace runs new` "
                "before submitting the jobs that write it (HPC-FLOW-002)"
            )
        match = RUN_ID.fullmatch(run_id)
        created = new_run(base, match.group("desc"), date=match.group("date"))
        if created != run_id:
            raise WorkspaceError(f"run {run_id} could not be created (got {created})")
        row = read_registry(base)[run_id]
    if row["status"] != "open":
        raise RunClosedError(f"run {run_id} is {row['status']}; open a new run to write")
    overwrite = overwrite or os.environ.get("WORKSPACE_OVERWRITE") == "1"
    if os.environ.get("WORKSPACE_EXECUTION") == "1":
        # Inside `runs execute`: the kernel records its own environment; execute adds the rest.
        name = os.environ.get("WORKSPACE_WRITER", "")
        run = Run(run_id, base, overwrite=overwrite, writer=name)
        if name:
            _update_writer(run.dir, name, {"job": job()}, env=environment())
        return run
    name = _rel(base, Path(writer)) if writer else "interactive"
    run = Run(run_id, base, overwrite=overwrite, writer=name)
    entry = {
        "kind": "notebook" if name.endswith(".ipynb") or name == "interactive" else "script",
        "clean": bool(writer) and not name.endswith(".ipynb"),
        "written_at": dt.datetime.now().isoformat(timespec="seconds"),
        "job": job(),
        "source": source_state(base, run.dir, name),
    }
    if inputs:
        entry["inputs"] = input_checksums(base, list(inputs), run_id)
    _update_writer(run.dir, name, entry, env=environment(), reset=True)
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
    (``CODE-NB-014``). The provenance records, per notebook, the code hash, start and end time,
    the parameters (the cell's defaults overridden by those passed), the checksums of the
    declared inputs, the kernel's environment and, in a Slurm job, the job and node.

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
    reserved = sorted(set(parameters or {}) & set(RESERVED_PARAMETERS))
    if reserved:
        raise WorkspaceError(
            f"{', '.join(reserved)} belong to the runner: use --run and --overwrite (CODE-NB-007)"
        )
    row = read_registry(root).get(run_id)
    if row is None:
        raise WorkspaceError(f"run {run_id} is not in {RUNS_FILE}; create it with `runs new`")
    if row["status"] != "open":
        raise RunClosedError(f"run {run_id} is {row['status']}; open a new run")
    for tool in ("papermill", "jupyter"):
        if shutil.which(tool) is None:
            raise WorkspaceError(f"'{tool}' not found; install papermill and nbconvert")
    require_results_in_work(root)
    for finding in cache_findings(root):
        print(finding, file=sys.stderr)
    discovered = discover_notebooks(root, allow_two_digit=True)[0]
    resolve_declarations(root, discovered)
    known = {nb.rel: nb for nb in discovered}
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
        defaults, unevaluated = parameter_defaults(source)
        _update_writer(
            run_dir,
            rel,
            {
                "kind": "notebook",
                "clean": False,
                "started_at": _now(),
                "job": job(),
                "source": source_state(root, run_dir, rel),
            },
            reset=True,
        )
        start = time.monotonic()
        subprocess.run(command, check=True, env=env)
        duration = time.monotonic() - start
        subprocess.run(
            ["jupyter", "nbconvert", "--to", "html", "--output", html.name, str(executed)],
            check=True,
            env=env,
        )
        fields = {
            "clean": True,
            "code_hash": code_hash(source),
            "executed_at": _now(),
            "duration_s": round(duration, 1),
            "parameters": {**defaults, **values},
            "inputs": input_checksums(root, notebook.inputs if notebook else [], run_id),
            "executed_notebook": _rel(root, executed),
            "html": _rel(root, html),
        }
        if unevaluated:
            fields["parameters_unevaluated"] = {
                k: v for k, v in unevaluated.items() if k not in values
            }
        recorded = _read_provenance(run_dir).get("writers", {}).get(rel, {})
        # A notebook that never opens the run leaves no kernel environment; use this one.
        _update_writer(
            run_dir, rel, fields, env=None if "environment" in recorded else environment()
        )
        written.append(html)
    return written


def _now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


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
    _refuse_in_job(root, "`runs seal`")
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
    notes = [
        note
        for name, entry in sorted(writers.items())
        if (note := _source_note(root, name, entry.get("source") or {}))
    ]
    data = _read_provenance(run_dir)
    job_ids = sorted(
        {
            entry["job"]["job_id"]
            for entry in writers.values()
            if isinstance(entry.get("job"), dict) and entry["job"].get("job_id")
        }
    )
    if job_ids:
        rows_used = accounting(job_ids)
        if rows_used is None:
            notes.append("sacct not available: requested and used resources not recorded")
        else:
            data["slurm_accounting"] = rows_used
            data["sealed_at"] = _now()
            _write_provenance(run_dir, data)
    _make_read_only(run_dir)
    row.update(
        status="key" if key else "sealed",
        tags=",".join(tags),
        date=_today().isoformat(),
        reason=reason,
        link=link,
    )
    write_registry(root, rows)
    messages = [f"{run_id} is {row['status']}; its files are now read-only", *notes]
    if key:
        messages += _key_steps(root, run_id, promote)
    return messages


def _source_note(root: Path, name: str, source: dict) -> str:
    """Say whether the recorded commit and patch restore a writer's code (``CODE-PROV-008``)."""
    if not source.get("dirty"):
        return ""
    patch = source.get("patch")
    missing = source.get("uncaptured") or []
    if not patch and not missing:
        return (
            f"WARNING {name} ran with uncommitted changes and no patch: its code may not be "
            "recoverable (CODE-PROV-008)"
        )
    if missing:
        shown = ", ".join(missing[:5]) + (
            f" and {len(missing) - 5} more" if len(missing) > 5 else ""
        )
        return (
            f"WARNING {name} ran with uncommitted changes that were not copied ({shown}): "
            "its code may not be recoverable (CODE-PROV-008)"
        )
    if not patch_applies(root, source["commit"], root / patch):
        return (
            f"WARNING {patch} does not apply to {source['commit'][:12]}: the code of {name} may "
            "not be recoverable (CODE-PROV-008)"
        )
    return (
        f"{name} ran with uncommitted changes; {patch} applied to {source['commit'][:12]} "
        "restores its code (CODE-PROV-008)"
    )


def _key_steps(root: Path, run_id: str, promote: bool) -> list[str]:
    """Promote a key run to ARCHIVE, or say how, and point to the deposit manifest."""
    script = root / "recipes" / "hpc" / "promote.sh"
    if promote:
        if not script.is_file():
            raise WorkspaceError("recipes/hpc/promote.sh not found in the project")
        subprocess.run(["bash", str(script), run_id], check=True, cwd=root)
        steps = [f"{run_id} copied to ARCHIVE"]
    else:
        steps = [
            f"on a cluster, copy it to ARCHIVE: recipes/hpc/promote.sh {run_id} (HPC-FLOW-002)"
        ]
    steps.append(
        f"for a deposit, write its manifest: workspace runs bundle {run_id} (CODE-DEPO-004)"
    )
    return steps


def mark_key(root: Path, run_id: str, *, reason: str = "", promote: bool = False) -> list[str]:
    """Mark a sealed run as ``key`` without touching its files (``CODE-PROV-007``).

    The milestone is the user's decision and may come after the run was sealed. With
    ``promote`` the run is also copied to ARCHIVE with ``recipes/hpc/promote.sh``.

    Raises
    ------
    WorkspaceError
        If the run is not sealed.
    """
    _refuse_in_job(root, "`runs key`")
    rows = read_registry(root)
    row = rows.get(run_id)
    if row is None:
        raise WorkspaceError(f"run {run_id} is not in {RUNS_FILE}")
    if row["status"] != "sealed":
        raise WorkspaceError(f"run {run_id} is {row['status']}; only a sealed run is marked key")
    row.update(status="key", date=_today().isoformat())
    if reason.strip():
        row["reason"] = f"{row['reason']}; key: {reason}" if row["reason"] else f"key: {reason}"
    write_registry(root, rows)
    return [f"{run_id} is key", *_key_steps(root, run_id, promote)]


def supersede(root: Path, run_id: str, *, by: str | None, reason: str) -> Path:
    """Move a run to ``results/_superseded/`` with ``DO_NOT_USE.md`` (``CODE-PROV-006``).

    ``by`` names the active run that replaces it, or is ``None`` for a run withdrawn without a
    successor. A replacement that is itself superseded is refused, which also rules out cycles.
    """
    _refuse_in_job(root, "`runs supersede`")
    rows = read_registry(root)
    row = rows.get(run_id)
    if row is None or row["status"] == "superseded":
        raise WorkspaceError(f"run {run_id} is not an active run in {RUNS_FILE}")
    if by is not None:
        if by not in rows or by == run_id:
            raise WorkspaceError(f"replacement run {by} is not in {RUNS_FILE}")
        if rows[by]["status"] == "superseded":
            raise WorkspaceError(f"replacement run {by} is itself superseded; name an active run")
    if not reason.strip():
        raise WorkspaceError("state why the run must no longer be used")
    replacement = by or "none (withdrawn without a successor)"
    source = _run_dir(root, run_id)
    target = root / RESULTS / SUPERSEDED / run_id
    if source.is_dir():
        target.parent.mkdir(parents=True, exist_ok=True)
        os.replace(source, target)
        _atomic_write_text(
            target / "DO_NOT_USE.md",
            f"# Do not use {run_id}\n\n- Reason: {reason}\n- Replaced by: {replacement}\n"
            f"- Date: {_today().isoformat()}\n",
        )
    row.update(
        status="superseded",
        reason=reason,
        link=f"replaced by {by}" if by else "withdrawn, no replacement",
        date=_today().isoformat(),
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
                source = entry.get("source") or {}
                patch = source.get("patch", "")
                if source.get("dirty") and patch and not (root / patch).is_file():
                    findings.append(
                        _warning(
                            "CODE-PROV-008",
                            where,
                            f"{name} ran with uncommitted changes and its patch is missing",
                        )
                    )
                elif source.get("dirty") and (source.get("uncaptured") or not patch):
                    findings.append(
                        _warning(
                            "CODE-PROV-008",
                            where,
                            f"{name} ran with uncommitted changes that its patch does not hold: "
                            + (", ".join(source.get("uncaptured", [])) or "no patch"),
                        )
                    )
            archive = os.environ.get("PROJECT_ARCHIVE")
            if (
                row["status"] == "key"
                and archive
                and cluster_work(root) is not None
                and not (Path(archive) / RESULTS / run_id / "PROMOTION.yaml").is_file()
            ):
                findings.append(
                    _warning(
                        "HPC-FLOW-002",
                        where,
                        f"key run not yet in ARCHIVE: recipes/hpc/promote.sh {run_id}",
                    )
                )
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
