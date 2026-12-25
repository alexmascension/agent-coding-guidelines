"""Raw inputs of record and deposit bundles.

Rules ``CODE-PROV-001`` (raw inputs are read-only and match their recorded checksums) and
``CODE-DEPO-004`` (every bundle carries a manifest). Verification always reads the files: size and
modification time are never taken as proof.
"""

from __future__ import annotations

import csv
import io
import stat
from pathlib import Path

from .core import (
    PROVENANCE,
    RUNS_FILE,
    Finding,
    WorkspaceError,
    _atomic_write_text,
    _error,
    _iter_files,
    _project_setting,
    _rel,
    _warning,
)
from .notebooks import discover_notebooks, resolve_declarations
from .provenance import _sha256
from .runs import _read_provenance, _run_dir, read_registry

RAW_DIR = "data/raw"
RAW_MANIFEST = "config/raw_data.sha256"
DEPOSITS = "deposits"
BUNDLE_MANIFEST = "MANIFEST.tsv"
BUNDLE_HEADER = ("path", "size_bytes", "sha256", "produced_by")


def raw_manifest_path(root: Path) -> Path:
    """Return the tracked manifest of the raw inputs (``Raw data manifest:`` or the default)."""
    declared = _project_setting(root, "Raw data manifest")
    return root / (declared.split()[0] if declared else RAW_MANIFEST)


def read_manifest(path: Path) -> dict[str, str]:
    """Read a ``sha256sum`` manifest: relative path -> SHA-256."""
    recorded: dict[str, str] = {}
    if not path.is_file():
        return recorded
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip() or line.startswith("#"):
            continue
        digest, sep, name = line.partition("  ")
        if not sep or len(digest) != 64:
            raise WorkspaceError(f"{path}:{number}: expected '<sha256>  <path>'")
        recorded[name.removeprefix("./")] = digest
    return recorded


def verify_raw(
    root: Path, *, directory: str = RAW_DIR, manifest: Path | None = None, write: bool = False
) -> list[Finding]:
    """Check the copy of record of the raw inputs against its manifest (``CODE-PROV-001``).

    Every recorded file must exist and match; every file must be read-only. Files not yet
    recorded are a warning, or are appended to the manifest with ``write``. A recorded checksum
    is never changed: a mismatch is either damage or a modified input, and both need a person.

    Parameters
    ----------
    root : Path
        Project root.
    directory : str, default "data/raw"
        The copy of record, relative to the root (``archive/data/raw`` on a cluster site).
    manifest : Path, optional
        Manifest in ``sha256sum`` format; ``Raw data manifest:`` or ``config/raw_data.sha256``.
    write : bool, default False
        Record the checksums of files that the manifest does not list yet.

    Returns
    -------
    list[Finding]
        Missing, changed, unrecorded and writable files.
    """
    base = root / directory
    if not base.is_dir():
        raise WorkspaceError(f"{directory}/ not found")
    path = manifest or raw_manifest_path(root)
    where = _rel(root, path)
    recorded = read_manifest(path)
    findings: list[Finding] = []
    present = {
        p.relative_to(base).as_posix(): p
        for p in _iter_files(base)
        if p.is_file() and p.resolve() != path.resolve()
    }
    for name, digest in sorted(recorded.items()):
        file = present.get(name)
        if file is None:
            findings.append(_error("CODE-PROV-001", f"{directory}/{name}", "recorded but missing"))
        elif _sha256(file) != digest:
            findings.append(
                _error(
                    "CODE-PROV-001",
                    f"{directory}/{name}",
                    f"does not match {where}: damaged or modified; restore it from its source",
                )
            )
    new = sorted(set(present) - set(recorded))
    if new and write:
        lines = [f"{_sha256(present[name])}  {name}" for name in new]
        path.parent.mkdir(parents=True, exist_ok=True)
        old = path.read_text(encoding="utf-8") if path.is_file() else ""
        if old and not old.endswith("\n"):
            old += "\n"
        _atomic_write_text(path, old + "\n".join(lines) + "\n")
    elif new:
        findings.extend(
            _warning("CODE-PROV-001", f"{directory}/{name}", f"not in {where}; run with --write")
            for name in new
        )
    for name, file in sorted(present.items()):
        if file.stat().st_mode & (stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH):
            findings.append(
                _warning("CODE-PROV-001", f"{directory}/{name}", "writable; make it read-only")
            )
    return sorted(set(findings))


def _patches(run_id: str, provenance: dict) -> set[str]:
    """Return the code patches that provenance recorded in a run, relative to its folder."""
    prefix = f"results/{run_id}/"
    found = set()
    for entry in provenance.get("writers", {}).values():
        patch = (entry.get("source") or {}).get("patch", "")
        if patch.startswith(prefix):
            found.add(patch.removeprefix(prefix))
    return found


def _producers(root: Path, run_id: str, provenance: dict) -> dict[str, str]:
    """Map each file of a run to the notebook or script that wrote it."""
    producers: dict[str, str] = {PROVENANCE: "recipes/common/workspace"}
    for patch in _patches(run_id, provenance):
        producers[patch] = "recipes/common/workspace"
    for writer, entry in provenance.get("writers", {}).items():
        for name in entry.get("outputs", []):
            producers.setdefault(name, writer)
        for key in ("executed_notebook", "html"):
            prefix = f"results/{run_id}/"
            if str(entry.get(key, "")).startswith(prefix):
                producers.setdefault(entry[key].removeprefix(prefix), writer)
    notebooks = discover_notebooks(root, allow_two_digit=True)[0]
    resolve_declarations(root, notebooks)
    prefix = f"results/{run_id}/"
    for nb in notebooks:
        for output in nb.outputs:
            name = output.replace("<run>", run_id)
            if name.startswith(prefix):
                producers.setdefault(name.removeprefix(prefix), nb.rel)
    return producers


def bundle_run(
    root: Path, run_id: str, *, out: Path | None = None, with_source: bool = False
) -> tuple[Path, list[Finding]]:
    """Write the deposit manifest of a sealed run (``CODE-DEPO-004``).

    One row per file of ``results/<run>/``: path inside the run, size, SHA-256 and the notebook
    or script that produced it, taken from what ``open_run`` recorded and from the declared
    outputs. The manifest goes to ``deposits/<run>/MANIFEST.tsv``, which is tracked in git even
    though the files are not. The code patches in ``source/`` (``CODE-PROV-008``) are for
    reproduction, not for publication: they are left out, and listed, unless ``with_source``.

    Returns
    -------
    tuple[Path, list[Finding]]
        The manifest written, and a warning for each file whose producer is unknown.

    Raises
    ------
    WorkspaceError
        If the run is not sealed or key.
    """
    row = read_registry(root).get(run_id)
    if row is None:
        raise WorkspaceError(f"run {run_id} is not in {RUNS_FILE}")
    if row["status"] not in ("sealed", "key"):
        raise WorkspaceError(f"run {run_id} is {row['status']}; only sealed runs are deposited")
    run_dir = _run_dir(root, run_id)
    provenance = _read_provenance(run_dir)
    producers = _producers(root, run_id, provenance)
    patches = _patches(run_id, provenance)
    findings = []
    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter="\t", lineterminator="\n")
    writer.writerow(BUNDLE_HEADER)
    for path in sorted(p for p in _iter_files(run_dir) if p.is_file()):
        name = path.relative_to(run_dir).as_posix()
        if name in patches and not with_source:
            findings.append(
                _warning(
                    "CODE-PROV-008",
                    f"results/{run_id}/{name}",
                    "code patch left out of the deposit; pass --with-source to include it",
                )
            )
            continue
        producer = producers.get(name, "")
        if not producer:
            findings.append(
                _warning("CODE-DEPO-004", f"results/{run_id}/{name}", "producer unknown")
            )
        writer.writerow((name, path.stat().st_size, _sha256(path), producer or "unknown"))
    target = out or root / DEPOSITS / run_id / BUNDLE_MANIFEST
    target.parent.mkdir(parents=True, exist_ok=True)
    _atomic_write_text(target, buffer.getvalue())
    return target, findings
