"""What a run records about how it was made: environment, inputs, cluster job and tools.

Rules ``CODE-PROV-003``, ``CODE-PROV-008``, ``CODE-EXT-001`` to ``CODE-EXT-004``, ``HPC-PROV-001``,
``HPC-ENV-002``, ``HPC-ENV-003`` and ``HPC-FLOW-002``. Everything here runs with the standard
library; on a laptop the cluster parts record nothing.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .core import (
    RESULTS,
    Finding,
    WorkspaceError,
    _atomic_write_text,
    _project_setting,
    _rel,
    _warning,
)

CACHE_DIR = ".workspace"  # under results/, so it lives in WORK on a cluster
CHECKSUM_CACHE = "checksums.json"
DEFAULT_CHECKSUM_LIMIT_GB = 5.0
STDERR_TAIL = 20
SLURM_FIELDS = {
    "job_id": "SLURM_JOB_ID",
    "array_job_id": "SLURM_ARRAY_JOB_ID",
    "array_task_id": "SLURM_ARRAY_TASK_ID",
    "cluster": "SLURM_CLUSTER_NAME",
    "partition": "SLURM_JOB_PARTITION",
    "requested_cpus": "SLURM_CPUS_PER_TASK",
    "requested_mem_mb": "SLURM_MEM_PER_NODE",
}
CACHE_VARIABLES = (
    "APPTAINER_CACHEDIR",
    "PIP_CACHE_DIR",
    "CONDA_PKGS_DIRS",
    "NXF_HOME",
    "NXF_APPTAINER_CACHEDIR",
)
SACCT_FORMAT = "JobID,State,Start,End,Elapsed,TotalCPU,MaxRSS,ReqMem,AllocCPUS,NodeList"
SOURCE_DIR = "source"  # inside the run: one patch per writer with uncommitted changes
SOURCE_EXCLUDE = ("RUNS.tsv", "deposits/", "handoffs/")  # bookkeeping, not code
SECRET_NAME = re.compile(
    # `secret` as in secretome, secreted, secretion, secretory, secretase, secretin, secretogranin
    # or secretary names biology or a role, not a secret.
    r"(^|/)(\.env[^/]*|[^/]*(credential|secret(?!ome|ed|e[sd]|ion|or|ase|in|og|ar))[^/]*"
    r"|[^/]*\.(pem|key|p12)|id_[a-z0-9]+)$",
    re.I,
)
DATA_PREFIXES = ("data/", "results/")  # data and results never go into a patch
SIZE_LIMIT = 1_000_000  # bytes; larger changed files are listed, not copied


class ToolError(WorkspaceError):
    """An external tool exited with a non-zero status (``CODE-EXT-004``)."""

    def __init__(self, message: str, record: dict) -> None:
        super().__init__(message)
        self.record = record


def _now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


# --- environment ------------------------------------------------------------------------------


def environment() -> dict:
    """Return the Python version, platform and installed package versions of this process."""
    packages: dict[str, str] = {}
    for dist in importlib.metadata.distributions():
        name = dist.metadata["Name"]
        if name:
            packages[re.sub(r"[-_.]+", "-", name).lower()] = dist.version
    return {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "executable": sys.executable,
        "packages": dict(sorted(packages.items())),
    }


def store_environment(data: dict, env: dict) -> str:
    """Store ``env`` once under ``environments`` of the provenance and return its ID."""
    digest = hashlib.sha256(json.dumps(env, sort_keys=True).encode()).hexdigest()[:12]
    data.setdefault("environments", {})[digest] = env
    return digest


# --- cluster ----------------------------------------------------------------------------------


def cluster_work(root: Path) -> Path | None:
    """Return ``$PROJECT_WORK`` when it is set and lies outside the clone (a cluster site)."""
    work = os.environ.get("PROJECT_WORK")
    if not work:
        return None
    work_path = Path(work).expanduser().resolve()
    return None if work_path == root.resolve() else work_path


def _inside(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent)
    except ValueError:
        return False
    return True


def require_results_in_work(root: Path) -> None:
    """Refuse a run whose ``results/`` does not resolve into ``WORK`` (``HPC-FLOW-002``)."""
    work = cluster_work(root)
    if work is not None and not _inside(root / RESULTS, work):
        raise WorkspaceError(
            f"{RESULTS}/ does not resolve into $PROJECT_WORK ({work}); jobs write only to WORK: "
            "run recipes/hpc/setup_storage.sh (HPC-STOR-004)"
        )


def cache_findings(root: Path) -> list[Finding]:
    """Report caches that do not point into ``WORK`` on a cluster site (``HPC-ENV-003``)."""
    work = cluster_work(root)
    if work is None:
        return []
    findings = []
    for name in CACHE_VARIABLES:
        value = os.environ.get(name)
        if not value:
            findings.append(_warning("HPC-ENV-003", name, "not set: the cache goes to the home"))
        elif not _inside(Path(value).expanduser(), work):
            findings.append(_warning("HPC-ENV-003", name, f"{value} is outside $PROJECT_WORK"))
    return findings


def job() -> dict:
    """Return the Slurm job, node and container image of this process; empty outside a job."""
    info: dict[str, str] = {}
    for key, variable in SLURM_FIELDS.items():
        if os.environ.get(variable):
            info[key] = os.environ[variable]
    if info:
        info["node"] = os.environ.get("SLURMD_NODENAME") or platform.node()
    for key, variable in (("image", "PROJECT_IMAGE"), ("image_sha256", "PROJECT_IMAGE_SHA256")):
        if os.environ.get(variable):
            info[key] = os.environ[variable]
    return info


def accounting(job_ids: list[str]) -> list[dict[str, str]] | None:
    """Return ``sacct`` rows for the jobs (``HPC-PROV-001``), or ``None`` without ``sacct``."""
    if not job_ids or shutil.which("sacct") is None:
        return None
    result = subprocess.run(
        ["sacct", "-j", ",".join(job_ids), "-n", "-P", f"--format={SACCT_FORMAT}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    fields = SACCT_FORMAT.split(",")
    return [
        dict(zip(fields, line.split("|"), strict=False))
        for line in result.stdout.splitlines()
        if line.strip()
    ]


# --- inputs -----------------------------------------------------------------------------------


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def checksum_limit(root: Path) -> float:
    """Return the size in GB above which an input is identified by size and date only."""
    value = _project_setting(root, "Input checksum limit")
    match = re.match(r"\s*(\d+(?:\.\d+)?)", value or "")
    return float(match.group(1)) if match else DEFAULT_CHECKSUM_LIMIT_GB


def input_checksums(root: Path, paths: list[str], run_id: str) -> dict[str, dict]:
    """Return the SHA-256 (or size and date above the limit) of each declared input.

    ``results/<run>/`` in a declaration is the run being written. Files are hashed once per
    size and modification time; the cache lives in ``results/.workspace/``. A directory gets
    one digest over its files; a declaration that is not a path or does not exist is recorded
    as missing.
    """
    cache_path = root / RESULTS / CACHE_DIR / CHECKSUM_CACHE
    try:
        cache = json.loads(cache_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cache = {}
    limit = checksum_limit(root) * 1e9
    changed = False

    def file_entry(path: Path) -> dict:
        nonlocal changed
        info = path.stat()
        key = str(path.resolve())
        stamp = [info.st_size, info.st_mtime_ns]
        if info.st_size > limit:
            return {"size": info.st_size, "mtime_ns": info.st_mtime_ns}
        cached = cache.get(key)
        if cached and cached[:2] == stamp:
            return {"sha256": cached[2], "size": info.st_size}
        value = _sha256(path)
        cache[key] = [*stamp, value]
        changed = True
        return {"sha256": value, "size": info.st_size}

    recorded: dict[str, dict] = {}
    for declared in paths:
        name = declared.replace("<run>", run_id)
        path = root / name
        if path.is_file():
            recorded[name] = file_entry(path)
        elif path.is_dir():
            files = sorted(p for p in path.rglob("*") if p.is_file())
            parts = [(p.relative_to(path).as_posix(), file_entry(p)) for p in files]
            digest = hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()
            recorded[name] = {"sha256_tree": digest, "files": len(files)}
        else:
            recorded[name] = {"missing": True}
    if changed and (root / RESULTS).is_dir():
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        _atomic_write_text(cache_path, json.dumps(cache, sort_keys=True))
    return recorded


# --- source code -----------------------------------------------------------------------------


def _git_raw(root: Path, *args: str, ok: tuple[int, ...] = (0,)) -> bytes | None:
    if shutil.which("git") is None:
        return None
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)
    return result.stdout if result.returncode in ok else None


def _write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        handle.write(data)
    os.replace(handle.name, path)


def _names(raw: bytes | None) -> list[str]:
    """Split NUL-separated git output into path names, whatever characters they hold."""
    return [os.fsdecode(part) for part in (raw or b"").split(b"\0") if part]


def _head_sizes(root: Path, names: list[str]) -> dict[str, int]:
    """Size of each path at ``HEAD``, so that a deleted or shrunk file is measured too."""
    if not names:
        return {}
    raw = _git_raw(root, "--literal-pathspecs", "ls-tree", "-l", "-z", "HEAD", "--", *names)
    sizes = {}
    for entry in _names(raw):
        meta, _, name = entry.partition("\t")
        size = meta.split()[-1] if meta.split() else "-"
        if size.isdigit():
            sizes[name] = int(size)
    return sizes


def _left_out(root: Path, name: str, head_size: int = 0) -> bool:
    """Whether a changed file stays out of the patch: data, results, secrets or above 1 MB."""
    path = root / name
    if name.startswith(DATA_PREFIXES) or SECRET_NAME.search(name):
        return True
    size = path.stat().st_size if path.is_file() else 0
    return max(size, head_size) > SIZE_LIMIT


def _git_text(root: Path, *args: str) -> str:
    """One line of git output, decoded as a file name and with only its newline removed."""
    return os.fsdecode(_git_raw(root, *args) or b"").removesuffix("\n")


# Diffs are read by `git apply`, whatever the user's git settings say (diff.relative,
# diff.noprefix, color.diff, external diff drivers and text conversions).
PLAIN_DIFF = ("--no-color", "--no-ext-diff", "--no-textconv")


def source_state(root: Path, run_dir: Path, writer: str) -> dict:
    """Record the code that is about to write into a run (``CODE-PROV-008``).

    Returns the commit and whether the tree had uncommitted changes. With changes, it writes
    ``source/<writer>.patch`` inside the run: the diff of the changed tracked files against the
    commit plus the untracked files, so that ``git apply`` on that commit restores the code.
    Bookkeeping files (``RUNS.tsv``, ``deposits/``, ``handoffs/``) and ignored files are not
    considered; files under ``data/`` or ``results/``, files that look like secrets and files
    above 1 MB (now or at the commit), tracked or not, are listed under ``uncaptured`` instead
    of copied. Paths are read NUL-separated, so that any file name is captured, and relative to
    the project root, which may be a subfolder of the repository; changes outside that
    subfolder are listed under ``uncaptured`` as ``:/<path from the repository top>``. A patch
    left by an earlier, dirty run of the same writer is removed when this one writes none. It
    never commits.
    """
    commit = _git_text(root, "rev-parse", "HEAD").strip()
    if not commit:
        return {"commit": None, "dirty": None}
    target = run_dir / SOURCE_DIR / (re.sub(r"[^A-Za-z0-9._-]+", "__", writer) + ".patch")
    names = ("diff", "HEAD", "--name-only", "-z", "--no-renames", *PLAIN_DIFF)
    tracked = [
        name
        for name in _names(_git_raw(root, *names, "--relative"))
        if not name.startswith(SOURCE_EXCLUDE)
    ]
    untracked = [
        name
        for name in _names(_git_raw(root, "ls-files", "-z", "--others", "--exclude-standard"))
        if not name.startswith(SOURCE_EXCLUDE)
    ]
    prefix = _git_text(root, "rev-parse", "--show-prefix")
    outside = []
    if prefix:  # the project is a subfolder: changes elsewhere in the repository are listed
        everywhere = _names(_git_raw(root, *names, "--no-relative", "--", ":/")) + _names(
            _git_raw(root, "ls-files", "-z", "--others", "--exclude-standard", "--full-name", ":/")
        )
        outside = [f":/{name}" for name in everywhere if not name.startswith(prefix)]
    state: dict = {"commit": commit, "dirty": bool(tracked or untracked or outside)}
    if not state["dirty"]:
        target.unlink(missing_ok=True)
        return state
    sizes = _head_sizes(root, tracked)
    uncaptured = list(outside)
    keep = []
    for name in tracked:
        (uncaptured if _left_out(root, name, sizes.get(name, 0)) else keep).append(name)
    diff = (
        "--literal-pathspecs",
        "diff",
        "HEAD",
        "--binary",
        "--no-renames",
        "--no-relative",
        "--src-prefix=a/",
        "--dst-prefix=b/",
        *PLAIN_DIFF,
        "--",
    )
    parts = [_git_raw(root, *diff, *keep) or b""] if keep else []
    for name in untracked:
        if _left_out(root, name) or not (root / name).is_file():
            uncaptured.append(name)
            continue
        parts.append(
            _git_raw(
                root,
                "diff",
                "--no-index",
                "--binary",
                *PLAIN_DIFF,
                f"--src-prefix=a/{prefix}",
                f"--dst-prefix=b/{prefix}",
                "--",
                "/dev/null",
                name,
                ok=(0, 1),
            )
            or b""
        )
    patch = b"".join(parts)
    if patch:
        _write_bytes(target, patch)
        state["patch"] = _rel(root, target)
    else:
        target.unlink(missing_ok=True)
    if uncaptured:
        state["uncaptured"] = sorted(uncaptured)
    return state


def patch_problem(root: Path, commit: str, patch: Path) -> str:
    """Why ``patch`` does not restore the code of ``commit``, or ``""`` if it applies cleanly.

    The check runs in a scratch index, from the top of the repository (patch paths are written
    from there), so the working tree is never touched.
    """
    if shutil.which("git") is None:
        return "git is not installed, so it could not be checked"
    if not patch.is_file():
        return "the patch file is missing"
    top = _git_text(root, "rev-parse", "--show-toplevel")
    if not top:
        return "the project is not a git repository"
    if _git_raw(root, "cat-file", "-e", f"{commit}^{{commit}}") is None:
        return f"commit {commit[:12]} is not in this clone"
    with tempfile.TemporaryDirectory() as tmp:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp) / "index")}
        check = ["apply", "--cached", "--check", str(patch.resolve())]
        for args in (["read-tree", commit], check):
            result = subprocess.run(
                ["git", "-C", top, *args], capture_output=True, check=False, env=env
            )
            if result.returncode != 0:
                return f"it does not apply to {commit[:12]}"
    return ""


def patch_applies(root: Path, commit: str, patch: Path) -> bool:
    """Whether ``patch`` applies cleanly to ``commit`` (see :func:`patch_problem`)."""
    return not patch_problem(root, commit, patch)


# --- external tools ---------------------------------------------------------------------------


def tool_version(executable: str, version_args: tuple[str, ...]) -> str:
    """Return the first line a tool prints for its version, or ``unknown``."""
    try:
        result = subprocess.run(
            [executable, *version_args], capture_output=True, text=True, timeout=60, check=False
        )
    except (OSError, subprocess.TimeoutExpired):
        return "unknown"
    for line in (result.stdout + "\n" + result.stderr).splitlines():
        if line.strip():
            return line.strip()
    return "unknown"


def call(
    command: list[str | os.PathLike],
    *,
    version_args: tuple[str, ...] = ("--version",),
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    stdout=None,
) -> tuple[subprocess.CompletedProcess, dict]:
    """Run an external tool from an argument list and return its result and its record.

    The executable is checked first (``CODE-EXT-002``), the call never goes through a shell
    (``CODE-EXT-001``), stderr is captured and echoed, and a non-zero exit raises
    :class:`ToolError` with the tail of stderr (``CODE-EXT-004``). The record holds the command,
    the tool's version, the exit status and the timing (``CODE-EXT-003``).
    """
    if isinstance(command, (str, bytes)) or not command:
        raise WorkspaceError("pass the command as a non-empty list of arguments (CODE-EXT-001)")
    args = [os.fspath(part) for part in command]
    executable = shutil.which(args[0])
    if executable is None:
        raise WorkspaceError(f"'{args[0]}' not found on PATH; install it or load its module")
    started = dt.datetime.now()
    result = subprocess.run(
        args, cwd=cwd, env=env, stdout=stdout, stderr=subprocess.PIPE, text=True, check=False
    )
    if result.stderr:
        sys.stderr.write(result.stderr)
    record = {
        "command": args,
        "executable": executable,
        "version": tool_version(executable, version_args),
        "returncode": result.returncode,
        "started_at": started.isoformat(timespec="seconds"),
        "duration_s": round((dt.datetime.now() - started).total_seconds(), 1),
    }
    if result.returncode != 0:
        tail = "\n".join((result.stderr or "").splitlines()[-STDERR_TAIL:])
        raise ToolError(f"{args[0]} exited with {result.returncode}:\n{tail}", record)
    return result, record
