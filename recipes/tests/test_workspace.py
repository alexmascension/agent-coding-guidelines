"""Tests for recipes/common/workspace/: exploration, notebooks and runs."""

import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from recipes.common import workspace as ws

REPO = Path(__file__).resolve().parents[2]


def _cell(kind, source, tags=(), outputs=None, count=None):
    cell = {"cell_type": kind, "metadata": {"tags": list(tags)}, "source": source}
    if kind == "code":
        cell["outputs"] = outputs or []
        cell["execution_count"] = count
    return cell


def _notebook(path: Path, cells) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    path.write_text(json.dumps(nb), encoding="utf-8")
    return path


def _header(question="What?", inputs="none", outputs="none", extra=""):
    return f"# Title\n\nQuestion: {question}\n- Inputs: {inputs}\n- Outputs: {outputs}\n{extra}"


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "proj"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / ".gitignore").write_text(
        "/_research\n/_sandbox\n/_research_work\n/_sandbox_work\n/results\n/data\n"
    )
    (root / "README.md").write_text(f"# Project\n\n{ws.README_START}\n{ws.README_END}\n\nNotes.\n")
    (root / "PROJECT_CONTEXT.md").write_text("# Context\n\n- Run tags: qc-final, envio-v1\n")
    return root


@pytest.fixture(autouse=True)
def _no_cluster(monkeypatch):
    """Run every test as on a laptop, even when the suite runs inside a Slurm job."""
    names = (*ws.provenance.SLURM_FIELDS.values(), *ws.provenance.CACHE_VARIABLES)
    for name in (
        "PROJECT_WORK",
        "PROJECT_IMAGE",
        "PROJECT_IMAGE_SHA256",
        "SLURMD_NODENAME",
        *names,
    ):
        monkeypatch.delenv(name, raising=False)


# --- research --------------------------------------------------------------------------------


def test_init_creates_dated_question_and_environment(project):
    folder = ws.init_exploration(project, "qc-depth", date="2026-12-24")
    assert folder == project / "_research" / "20261224_qc-depth"
    notes = (folder / "notes.md").read_text()
    assert "- Status: open" in notes and "- Date: 2026-12-24" in notes
    env = ws.init_exploration(project, "majiq", date="20261224", env=True)
    assert env == project / "_sandbox" / "20261224_majiq"
    assert "Specification" in (env / "notes.md").read_text()
    with pytest.raises(ws.WorkspaceError, match="already exists"):
        ws.init_exploration(project, "qc-depth", date="2026-12-24")
    with pytest.raises(ws.WorkspaceError, match="lowercase"):
        ws.init_exploration(project, "QC Depth")


def test_check_exploration_clean_project(project):
    (project / "src").mkdir()
    (project / "src" / "mod.py").write_text("PATH = 'results/run/x.parquet'\n")
    assert ws.check_exploration(project) == []


def test_check_exploration_finds_references_links_and_gitignore(project):
    research = ws.init_exploration(project, "doublets", date="2026-12-01")
    (research / "excluded.tsv").write_text("cell\n")
    (project / "src").mkdir()
    (project / "src" / "load.py").write_text(
        "x = read('_research/20261201_doublets/excluded.tsv')\n"
    )
    _notebook(
        project / "src" / "notebooks" / "010_qc.ipynb",
        [_cell("markdown", "See `_research/` for drafts."), _cell("code", "y = '_sandbox/env'")],
    )
    (project / "data" / "processed").mkdir(parents=True)
    os.symlink(research / "excluded.tsv", project / "data" / "processed" / "excluded.tsv")
    (project / ".gitignore").write_text("/results\n/data\n")
    findings = ws.check_exploration(project)
    text = "\n".join(map(str, findings))
    assert "src/load.py:1" in text
    assert "src/notebooks/010_qc.ipynb:1" in text  # code cell, not the Markdown mention
    assert "data/processed/excluded.tsv: symbolic link" in text
    assert "'_research/' is not ignored" in text and "'_sandbox_work/' is not ignored" in text
    assert all(f.level == "ERROR" for f in findings)


def test_decision_entry_levels():
    short = ws.decision_entry(
        date="2026-12-24",
        title="Low depth of C",
        question="Why does C have few reads?",
        verdict="clarification",
        reason="shallow library",
        folder="_research/20261224_qc-depth/",
    )
    assert "Verdict:** `clarification`: shallow library" in short and "Commit" not in short
    with pytest.raises(ws.WorkspaceError, match="short entry needs: folder"):
        ws.decision_entry(
            date="2026-12-24", title="t", question="q", verdict="discarded", reason="r"
        )
    full = ws.decision_entry(
        date="2026-12-24",
        title="Minimum reads",
        question="Which threshold?",
        verdict="promoted",
        inputs="data/raw/counts.csv, qc-env",
        procedure="filter_by_depth at 100 vs 101",
        outcome="3 of 4 vs 2 of 4",
        after_seeing_data=True,
        reproducibility="reproducible_from_src",
        commit="a1b2c3d",
        promoted_path="src/notebooks/010_quality/020_filter.ipynb",
    )
    assert "chosen after seeing the data:** yes" in full and "`a1b2c3d`" in full
    no_commit = ws.decision_entry(
        date="2026-12-24",
        title="t",
        question="q",
        verdict="promoted",
        inputs="i",
        procedure="p",
        outcome="o",
        after_seeing_data=False,
        reproducibility="promoted_minimal_code",
        promoted_path="src/x.py",
    )
    assert "Commit" not in no_commit
    with pytest.raises(ws.WorkspaceError, match="commit"):
        ws.decision_entry(
            date="2026-12-24",
            title="t",
            question="q",
            verdict="promoted",
            inputs="i",
            procedure="p",
            outcome="o",
            after_seeing_data=False,
            reproducibility="reproducible_from_src",
            promoted_path="src/x.py",
        )


# --- notebooks -------------------------------------------------------------------------------


def _params(code="RUN_ID = 'dev'\nOVERWRITE = False"):
    return _cell("code", code, tags=["parameters"])


def test_notebook_names_and_positions(project):
    base = project / "src" / "notebooks"
    _notebook(base / "010_load.ipynb", [_params()])
    _notebook(base / "010_again.ipynb", [_params()])
    _notebook(base / "Final Figures.ipynb", [_params()])
    _notebook(base / "020_quality" / "010_inspect.ipynb", [_params()])
    _notebook(base / "020_quality" / "010_inspect" / "010_deep.ipynb", [_params()])
    _, findings = ws.discover_notebooks(project)
    text = "\n".join(map(str, findings))
    assert (
        "position 010 also used by '010_load'" in text
        or "position 010 also used by '010_again'" in text
    )
    assert "'Final Figures' does not match" in text
    assert "one level of NNN_topic/ folders" in text
    legacy = project / "legacy"
    _notebook(legacy / "src" / "notebooks" / "01_qc.ipynb", [_params()])
    books, findings = ws.discover_notebooks(legacy, allow_two_digit=True)
    assert len(books) == 1 and findings[0].level == "WARNING"


def test_notebook_check_outputs_parameters_and_antipatterns(project):
    base = project / "src" / "notebooks"
    long_cell = "\n".join(f"x{i} = {i}" for i in range(85))
    _notebook(
        base / "010_load.ipynb",
        [
            _cell("markdown", _header(outputs="`results/<run>/a.parquet`")),
            _params(),
            _cell("code", "%load_ext autoreload\nMIN_READS = 100\nSPECIES = 'human'"),
            _cell("code", "def norm(x):\n    return x / 2\n\ndef helper(y):\n    return y"),
            _cell("code", "print(1)", outputs=[{"output_type": "stream"}], count=3),
        ],
    )
    _notebook(
        base / "020_filter.ipynb",
        [
            _cell("markdown", _header(inputs="`results/<run>/a.parquet`")),
            _cell("code", "MIN_READS = 100\nSPECIES = 'mouse'"),
            _cell("code", "def norm(x):\n    return x / 2\n\ndef helper(y):\n    return y + 1"),
            _cell("code", long_cell),
            _params(),
            _params(),
        ],
    )
    findings = ws.check_notebooks(project)
    text = "\n".join(map(str, findings))
    assert "[ERROR] CODE-NB-004 src/notebooks/010_load.ipynb: cell 5 keeps outputs" in text
    assert "[ERROR] CODE-NB-007 src/notebooks/020_filter.ipynb: more than one cell" in text
    assert "MIN_READS is set in several notebooks; move it to the configuration" in text
    assert "SPECIES has different values across notebooks" in text
    assert "function norm is repeated; move it to a package module" in text
    assert "function helper has different code under one name" in text
    assert "cell 4 has 85 lines" in text
    assert "RUN_ID" not in text  # workflow parameters are expected in every notebook


def test_missing_parameters_tag_is_a_warning(project):
    _notebook(project / "src" / "notebooks" / "010_a.ipynb", [_cell("code", "RUN_ID = 'dev'")])
    findings = ws.check_notebooks(project)
    assert any(f.rule == "CODE-NB-007" and f.level == "WARNING" for f in findings)


def _route(project):
    base = project / "src" / "notebooks"
    _notebook(
        base / "005_summary.ipynb",
        [_cell("markdown", _header("What remains?", inputs="`results/<run>/kept.csv`"))],
    )
    _notebook(
        base / "010_quality" / "010_inspect.ipynb",
        [
            _cell(
                "markdown",
                _header("Starting depth?", "`data/raw/counts.csv`", "`results/<run>/base.json`"),
            )
        ],
    )
    _notebook(
        base / "010_quality" / "020_filter.ipynb",
        [
            _cell(
                "markdown",
                _header("Which samples?", "`data/raw/counts.csv`", "`results/<run>/kept.csv`"),
            )
        ],
    )
    _notebook(
        base / "020_report" / "010_plot.ipynb",
        [
            _cell(
                "markdown",
                _header(
                    "Plot?",
                    "`results/<run>/base.json`, `results/<run>/kept.csv`",
                    "`results/<run>/fig.svg`",
                ),
            )
        ],
    )


def test_index_from_headers_writes_and_checks_readme(project):
    _route(project)
    findings = ws.update_index(project)
    assert any("notebook route is stale" in f.message for f in findings)
    assert ws.update_index(project, write=True) == []
    text = (project / "README.md").read_text()
    assert ws.update_index(project) == []
    assert text.endswith(f"{ws.README_END}\n\nNotes.\n")
    rows = [line for line in text.splitlines() if line.startswith("| ")][1:]
    assert rows[0].startswith("| — | [005_summary]")  # transversal, first in the reading order
    assert (
        "| 020_report | [010_plot](src/notebooks/020_report/010_plot.ipynb) | Plot? |" in rows[-1]
    )
    assert "[010_inspect](src/notebooks/010_quality/010_inspect.ipynb), [020_filter]" in rows[-1]
    assert "| Raw input |" in rows[1]


def test_index_order_violation_cycle_and_missing_producer(project):
    base = project / "src" / "notebooks"
    _notebook(
        base / "010_a.ipynb",
        [
            _cell(
                "markdown",
                _header(inputs="`results/<run>/b.csv`", outputs="`results/<run>/a.csv`"),
            )
        ],
    )
    _notebook(
        base / "020_b.ipynb",
        [
            _cell(
                "markdown",
                _header(inputs="`results/<run>/a.csv`", outputs="`results/<run>/b.csv`"),
            )
        ],
    )
    _notebook(base / "030_c.ipynb", [_cell("markdown", _header(inputs="`results/<run>/zzz.csv`"))])
    text = "\n".join(map(str, ws.update_index(project)))
    assert "dependency cycle" in text
    assert "010_a.ipynb: reads output of src/notebooks/020_b.ipynb, which comes later" in text
    assert "no maintained notebook writes results/<run>/zzz.csv" in text


def test_index_from_dvc_and_disagreement(project):
    pytest.importorskip("yaml")
    base = project / "src" / "notebooks"
    _notebook(
        base / "010_a.ipynb",
        [_cell("markdown", _header(inputs="`data/raw/x.csv`", outputs="`results/a.csv`"))],
    )
    _notebook(base / "020_b.ipynb", [_cell("markdown", "# B")])
    (project / "dvc.yaml").write_text(
        "stages:\n"
        "  a:\n    desc: Step A\n    cmd: run src/notebooks/010_a.ipynb\n"
        "    deps: [src/notebooks/010_a.ipynb, data/raw/x.csv]\n    outs: [results/a.csv]\n"
        "  b:\n    desc: Step B\n    cmd: run src/notebooks/020_b.ipynb\n"
        "    deps: [src/notebooks/020_b.ipynb, results/a.csv, _research/tmp.csv]\n    outs: [results/b.csv]\n"
    )
    assert ws.update_index(project, write=True)[0].rule == "CODE-EXP-001"
    readme = (project / "README.md").read_text()
    assert (
        "| — | [020_b](src/notebooks/020_b.ipynb) | Step B | [010_a](src/notebooks/010_a.ipynb) |"
        in readme
    )
    _notebook(
        base / "010_a.ipynb",
        [_cell("markdown", _header(inputs="`data/raw/y.csv`", outputs="`results/a.csv`"))],
    )
    text = "\n".join(map(str, ws.update_index(project)))
    assert "dvc.yaml and the notebook header declare different inputs or outputs" in text
    assert "_research/tmp.csv" in "\n".join(map(str, ws.check_exploration(project)))
    # dvc repro passes params.yaml, so DVC-run notebooks need no tagged parameters cell
    assert not [f for f in ws.check_notebooks(project) if f.rule == "CODE-NB-007"]


# --- runs ------------------------------------------------------------------------------------


def test_new_run_registry_and_suffix(project):
    first = ws.new_run(project, "qc-min100", date="2026-12-24")
    second = ws.new_run(project, "qc-min100", date="2026-12-24")
    assert (first, second) == ("20261224_qc-min100", "20261224_qc-min100_2")
    rows = ws.read_registry(project)
    assert rows[first]["status"] == "open" and rows[first]["date"] == "2026-12-24"
    prov = json.loads((project / "results" / first / "provenance.json").read_text())
    assert prov["run_id"] == first and "commit" in prov
    with pytest.raises(ws.WorkspaceError, match="descriptor"):
        ws.new_run(project, "QC_min")


def test_open_run_paths_overwrite_and_dev(project):
    run = ws.open_run("20261224_qc", root=project, writer=str(project / "scripts" / "qc.py"))
    assert ws.read_registry(project)["20261224_qc"]["status"] == "open"
    target = run.path("tables/qc_kept.csv")
    target.write_text("a\n")
    with pytest.raises(FileExistsError):
        run.path("tables/qc_kept.csv")
    again = ws.open_run("20261224_qc", root=project, overwrite=True)
    assert again.path("tables/qc_kept.csv") == target
    with again.atomic("qc_summary.json") as tmp:
        tmp.write_text("{}")
    assert (run.dir / "qc_summary.json").read_text() == "{}"
    with pytest.raises(ws.WorkspaceError, match="relative path"):
        run.path("../escape.txt")
    dev = ws.open_run(root=project)
    dev.path("x.txt").write_text("1")
    assert dev.path("x.txt").exists() and "dev" not in ws.read_registry(project)
    writers = json.loads((run.dir / "provenance.json").read_text())["writers"]
    assert writers["scripts/qc.py"]["clean"] is True and writers["interactive"]["clean"] is False


def _executed(project, run_id, notebook="src/notebooks/010_qc.ipynb"):
    """Record a clean notebook execution as `runs execute` does, without papermill."""
    run_dir = project / "results" / run_id
    html = run_dir / "notebooks" / "010_qc.html"
    html.parent.mkdir(parents=True, exist_ok=True)
    html.write_text("<html></html>")
    ws._record_writer(
        run_dir,
        notebook,
        {
            "kind": "notebook",
            "clean": True,
            "html": ws._rel(project, html),
            "code_hash": ws.code_hash(project / notebook),
        },
    )


def test_seal_requires_clean_html_and_makes_read_only(project):
    _notebook(project / "src" / "notebooks" / "010_qc.ipynb", [_params()])
    run_id = ws.new_run(project, "qc", date="2026-12-24")
    with pytest.raises(ws.WorkspaceError, match="no recorded writer"):
        ws.seal(project, run_id, reason="Figure 2")
    run = ws.open_run(run_id, root=project)  # interactive write
    run.path("kept.csv").write_text("a\n")
    with pytest.raises(ws.WorkspaceError, match="interactive: written interactively"):
        ws.seal(project, run_id, reason="Figure 2")
    data = json.loads((run.dir / "provenance.json").read_text())
    del data["writers"]["interactive"]
    (run.dir / "provenance.json").write_text(json.dumps(data))
    _executed(project, run_id)
    with pytest.raises(ws.WorkspaceError, match="tags not in the project list: other"):
        ws.seal(project, run_id, reason="Figure 2", tags=["other"])
    messages = ws.seal(project, run_id, reason="Figure 2", tags=["qc-final"], key=True)
    assert "read-only" in messages[0] and "promote.sh" in messages[1]
    row = ws.read_registry(project)[run_id]
    assert (row["status"], row["tags"], row["reason"]) == ("key", "qc-final", "Figure 2")
    assert not (run.dir / "kept.csv").stat().st_mode & stat.S_IWUSR
    with pytest.raises(ws.RunClosedError):
        ws.open_run(run_id, root=project)
    with pytest.raises(ws.WorkspaceError, match="already key"):
        ws.seal(project, run_id, reason="again")


def test_execute_refuses_reserved_parameters(project):
    run_id = ws.new_run(project, "qc", date="2026-12-24")
    for name in ("RUN_ID", "OVERWRITE"):
        with pytest.raises(ws.WorkspaceError, match="belong to the runner"):
            ws.execute(project, ["src/notebooks/010_qc.ipynb"], run_id, parameters={name: "x"})
    run_dir = project / "results" / run_id  # refused before the writer is recorded
    provenance = run_dir / "provenance.json"
    assert not (run_dir / "source").exists() and not (run_dir / "notebooks").exists()
    assert not provenance.exists() or not json.loads(provenance.read_text()).get("writers")
    assert ws.read_run(run_id, root=project).is_dir()  # nothing refused later


def test_mark_key_after_sealing(project):
    _notebook(project / "src" / "notebooks" / "010_qc.ipynb", [_params()])
    run_id = ws.new_run(project, "qc", date="2026-12-24")
    with pytest.raises(ws.WorkspaceError, match="only a sealed run"):
        ws.mark_key(project, run_id)
    _executed(project, run_id)
    ws.seal(project, run_id, reason="Figure 2")
    html = project / "results" / run_id / "notebooks" / "010_qc.html"
    before = (html.read_bytes(), html.stat().st_mode)
    messages = ws.mark_key(project, run_id, reason="submitted version")
    assert messages[0] == f"{run_id} is key" and any("promote.sh" in m for m in messages)
    row = ws.read_registry(project)[run_id]
    assert row["status"] == "key" and row["reason"] == "Figure 2; key: submitted version"
    assert (html.read_bytes(), html.stat().st_mode) == before
    with pytest.raises(ws.WorkspaceError, match="is key"):
        ws.mark_key(project, run_id)


def test_supersede_needs_an_active_replacement_or_none(project):
    a = ws.new_run(project, "qc", date="2026-12-24")
    b = ws.new_run(project, "qc", date="2026-12-30")
    ws.supersede(project, a, by=b, reason="wrong reference")
    with pytest.raises(ws.WorkspaceError, match="itself superseded"):
        ws.supersede(project, b, by=a, reason="cycle")
    target = ws.supersede(project, b, by=None, reason="withdrawn study")
    assert "- Replaced by: none" in (target / "DO_NOT_USE.md").read_text()
    row = ws.read_registry(project)[b]
    assert (row["status"], row["link"]) == ("superseded", "withdrawn, no replacement")


def test_supersede_and_read_run(project):
    old = ws.new_run(project, "qc", date="2026-12-24")
    new = ws.new_run(project, "qc", date="2026-12-30")
    assert ws.read_run(old, root=project) == project / "results" / old
    target = ws.supersede(project, old, by=new, reason="wrong reference")
    assert (target / "DO_NOT_USE.md").read_text().startswith(f"# Do not use {old}")
    assert not (project / "results" / old).exists()
    assert ws.read_registry(project)[old]["status"] == "superseded"
    with pytest.raises(ws.WorkspaceError, match="superseded"):
        ws.read_run(old, root=project)
    with pytest.raises(ws.WorkspaceError, match="replacement"):
        ws.supersede(project, new, by="20990101_none", reason="x")


def test_status_citations_hashes_and_untracked(project):
    nb = _notebook(project / "src" / "notebooks" / "010_qc.ipynb", [_params()])
    sealed = ws.new_run(project, "qc", date="2026-12-24")
    _executed(project, sealed)
    ws.seal(project, sealed, reason="Figure 1")
    opened = ws.new_run(project, "de", date="2026-12-24")
    gone = ws.new_run(project, "old", date="2026-12-01")
    ws.supersede(project, gone, by=sealed, reason="bug")
    (project / "config").mkdir()
    (project / "config" / "figures.yaml").write_text(
        f"fig1: {sealed}\nfig2: {opened}\nfig3: {gone}\n"
    )
    (project / "results" / "20261225_manual").mkdir()
    assert not ws.run_status(project, registry_only=True) or all(
        f.rule != "CODE-NB-014" for f in ws.run_status(project, registry_only=True)
    )
    text = "\n".join(map(str, ws.run_status(project)))
    assert f"[ERROR] CODE-PROV-006 config/figures.yaml:3: cites superseded run {gone}" in text
    assert f"cites open run {opened}" in text
    assert "results/20261225_manual: run folder not in RUNS.tsv" in text
    assert "older version" not in text
    _notebook(nb, [_params("RUN_ID = 'dev'\nOVERWRITE = True")])
    text = "\n".join(map(str, ws.run_status(project)))
    assert f"{sealed} was produced by an older version of src/notebooks/010_qc.ipynb" in text
    shutil.rmtree(project / "results" / sealed)
    text = "\n".join(map(str, ws.run_status(project)))
    assert "folder missing (purged?)" in text


def test_status_flags_old_open_runs_and_bad_tags(project):
    ws.new_run(project, "qc", date="2026-11-01")
    rows = ws.read_registry(project)
    rows["20261101_qc"]["tags"] = "unknown"
    ws.write_registry(project, rows)
    text = "\n".join(map(str, ws.run_status(project, max_open_days=7)))
    assert "tags outside the `Run tags:` list" in text and "open for" in text


def test_heavy_thresholds_from_context(project):
    assert ws.heavy_thresholds(project) == (10.0, 16.0)
    (project / "PROJECT_CONTEXT.md").write_text("- Heavy notebook: 1 h, 64 GB\n")
    assert ws.heavy_thresholds(project) == (60.0, 64.0)


def _tools_available():
    return shutil.which("papermill") and shutil.which("jupyter")


@pytest.mark.skipif(not _tools_available(), reason="needs papermill and nbconvert")
def test_execute_runs_notebook_into_run_and_seals(project, monkeypatch):
    monkeypatch.setenv("PYTHONPATH", str(REPO) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    nb = _notebook(
        project / "src" / "notebooks" / "010_qc.ipynb",
        [
            _cell("markdown", _header("Kept?", "none", "`results/<run>/qc_kept.txt`")),
            _params("RUN_ID = 'dev'\nOVERWRITE = False\nMIN_READS = 100\nSEED = 7"),
            _cell(
                "code",
                "from recipes.common.workspace import open_run\n"
                "run = open_run(RUN_ID, overwrite=OVERWRITE)\n"
                "run.path('qc_kept.txt').write_text(str(MIN_READS))",
            ),
        ],
    )
    heavy = _notebook(
        project / "src" / "notebooks" / "020_big.ipynb",
        [_cell("markdown", _header(extra="- Estimated runtime: 45 min\n")), _params()],
    )
    run_id = ws.new_run(project, "qc", date="2026-12-24")
    with pytest.raises(ws.WorkspaceError, match="heavy"):
        ws.execute(project, [ws._rel(project, heavy)], run_id)
    (html,) = ws.execute(project, [ws._rel(project, nb)], run_id, parameters={"MIN_READS": 101})
    run_dir = project / "results" / run_id
    assert (run_dir / "qc_kept.txt").read_text() == "101"
    assert html == run_dir / "notebooks" / "010_qc.html" and html.is_file()
    data = json.loads((run_dir / "provenance.json").read_text())
    entry = data["writers"]["src/notebooks/010_qc.ipynb"]
    assert entry["clean"] and entry["parameters"]["MIN_READS"] == 101
    assert entry["parameters"]["SEED"] == 7  # default of the parameters cell, not passed
    assert "ipykernel" in data["environments"][entry["environment"]]["packages"]  # the kernel's
    assert entry["started_at"] <= entry["executed_at"] and entry["inputs"] == {}
    with pytest.raises(ws.WorkspaceError, match="--overwrite"):
        ws.execute(project, [ws._rel(project, nb)], run_id)
    ws.execute(project, [ws._rel(project, nb)], run_id, overwrite=True)
    assert ws.seal(project, run_id, reason="QC figure")[0].startswith(run_id)


# --- provenance ------------------------------------------------------------------------------


def _provenance(run):
    return json.loads((run.dir / "provenance.json").read_text())


def test_open_run_records_environment_inputs_and_job(project, monkeypatch):
    (project / "data" / "raw").mkdir(parents=True)
    (project / "data" / "raw" / "counts.csv").write_text("sample,reads\nA,10\n")
    for name, value in {
        "SLURM_JOB_ID": "123",
        "SLURM_ARRAY_TASK_ID": "4",
        "SLURMD_NODENAME": "node7",
        "PROJECT_IMAGE": "images/analysis.sif",
        "PROJECT_IMAGE_SHA256": "abc",
    }.items():
        monkeypatch.setenv(name, value)
    inputs = ["data/raw/counts.csv", "data/raw/missing.csv", "data/raw"]
    writer = str(project / "scripts" / "qc.py")
    run = ws.open_run("20261224_qc", root=project, writer=writer, inputs=inputs)
    data = _provenance(run)
    entry = data["writers"]["scripts/qc.py"]
    assert "pytest" in data["environments"][entry["environment"]]["packages"]
    digest = hashlib.sha256(b"sample,reads\nA,10\n").hexdigest()
    assert entry["inputs"]["data/raw/counts.csv"]["sha256"] == digest
    assert entry["inputs"]["data/raw/missing.csv"] == {"missing": True}
    assert entry["inputs"]["data/raw"]["files"] == 1
    assert entry["job"] == {
        "job_id": "123",
        "array_task_id": "4",
        "node": "node7",
        "image": "images/analysis.sif",
        "image_sha256": "abc",
    }
    ws.open_run("20261224_qc", root=project, writer=writer)
    assert len(_provenance(run)["environments"]) == 1  # stored once, referenced by ID


def test_input_checksums_cache_and_size_limit(project, monkeypatch):
    (project / "results").mkdir()
    path = project / "data" / "big.bin"
    path.parent.mkdir()
    path.write_bytes(b"x" * 10)
    calls = []
    original = ws.provenance._sha256
    monkeypatch.setattr(ws.provenance, "_sha256", lambda p: calls.append(p) or original(p))
    first = ws.input_checksums(project, ["data/big.bin"], "20261224_qc")
    again = ws.input_checksums(project, ["data/big.bin"], "20261224_qc")
    assert first == again and len(calls) == 1  # hashed once per size and date
    path.write_bytes(b"y" * 11)
    assert ws.input_checksums(project, ["data/big.bin"], "r")["data/big.bin"]["size"] == 11
    assert len(calls) == 2
    with (project / "PROJECT_CONTEXT.md").open("a") as handle:
        handle.write("- Input checksum limit: 0.000000001 GB\n")
    entry = ws.input_checksums(project, ["data/big.bin"], "r")["data/big.bin"]
    assert "sha256" not in entry and entry["size"] == 11 and "mtime_ns" in entry


def test_run_call_records_command_version_and_failures(project):
    run = ws.open_run("20261224_tools", root=project, writer=str(project / "scripts" / "t.py"))
    result = run.call([sys.executable, "-c", "print('ok')"], stdout=subprocess.PIPE)
    assert result.stdout == "ok\n"
    with pytest.raises(ws.ToolError, match="boom"):
        run.call([sys.executable, "-c", "import sys; sys.stderr.write('boom\\n'); sys.exit(3)"])
    first, failed = _provenance(run)["commands"]
    assert first["writer"] == "scripts/t.py" and first["version"].startswith("Python")
    assert first["returncode"] == 0 and failed["returncode"] == 3
    with pytest.raises(ws.WorkspaceError, match="list of arguments"):
        run.call("ls -l")
    with pytest.raises(ws.WorkspaceError, match="not found on PATH"):
        run.call(["no-such-tool-for-workspace"])


def test_parameter_defaults(tmp_path):
    code = "RUN_ID = 'dev'\nSEED: int = 7\nRES = [0.5, 1.0]\nOUT = Path('x')\nA, B = 1, 2"
    nb = _notebook(tmp_path / "010_a.ipynb", [_params(code)])
    literal, other = ws.parameter_defaults(nb)
    assert literal == {"RUN_ID": "dev", "SEED": 7, "RES": [0.5, 1.0]}
    assert other == {"OUT": "Path('x')"}


def test_cluster_site_refuses_results_outside_work_and_warns_on_caches(
    project, monkeypatch, tmp_path
):
    work = tmp_path / "scratch" / "proj"
    (work / "results").mkdir(parents=True)
    monkeypatch.setenv("PROJECT_WORK", str(work))
    (project / "results").mkdir()
    with pytest.raises(ws.WorkspaceError, match="PROJECT_WORK"):
        ws.new_run(project, "qc", date="2026-12-24")
    (project / "results").rmdir()
    (project / "results").symlink_to(work / "results")
    for name in ws.provenance.CACHE_VARIABLES:
        monkeypatch.setenv(name, str(work / "cache" / name.lower()))
    monkeypatch.setenv("PIP_CACHE_DIR", str(tmp_path / "home" / ".cache" / "pip"))
    assert [f.path for f in ws.cache_findings(project)] == ["PIP_CACHE_DIR"]
    with pytest.warns(UserWarning, match="PIP_CACHE_DIR"):
        run = ws.open_run("20261224_qc", root=project, writer=str(project / "scripts" / "a.py"))
    assert run.dir.resolve().is_relative_to(work)
    monkeypatch.setenv("PROJECT_WORK", str(project))  # the local site: every role in the clone
    assert ws.cache_findings(project) == []


def _cluster(project, monkeypatch, tmp_path):
    work = tmp_path / "scratch" / "proj"
    (work / "results").mkdir(parents=True)
    monkeypatch.setenv("PROJECT_WORK", str(work))
    for name in ws.provenance.CACHE_VARIABLES:
        monkeypatch.setenv(name, str(work / "cache" / name.lower()))
    (project / "results").symlink_to(work / "results")
    return work


def test_jobs_never_write_the_registry(project, monkeypatch, tmp_path):
    _cluster(project, monkeypatch, tmp_path)
    registered = ws.new_run(project, "qc", date="2026-12-24")
    before = (project / "RUNS.tsv").read_text()
    monkeypatch.setenv("SLURM_JOB_ID", "123")
    writer = str(project / "scripts" / "a.py")
    with pytest.raises(ws.WorkspaceError, match="register it with `workspace runs new`"):
        ws.open_run("20261224_unregistered", root=project, writer=writer)
    with pytest.raises(ws.WorkspaceError, match="login node"):
        ws.new_run(project, "de", date="2026-12-24")
    run = ws.open_run(registered, root=project, writer=writer)  # registered beforehand: fine
    run.path("a.txt").write_text("1\n")
    with pytest.raises(ws.WorkspaceError, match="login node"):
        ws.seal(project, registered, reason="x")
    monkeypatch.delenv("SLURM_JOB_ID")
    ws.seal(project, registered, reason="x")
    before = (project / "RUNS.tsv").read_text()
    monkeypatch.setenv("SLURM_JOB_ID", "124")
    with pytest.raises(ws.WorkspaceError, match="login node"):
        ws.mark_key(project, registered, reason="figure")
    with pytest.raises(ws.WorkspaceError, match="login node"):
        ws.supersede(project, registered, by=None, reason="withdrawn")
    assert (project / "RUNS.tsv").read_text() == before


def test_status_reports_key_runs_not_yet_in_archive(project, monkeypatch, tmp_path):
    _cluster(project, monkeypatch, tmp_path)
    archive = tmp_path / "archive"
    monkeypatch.setenv("PROJECT_ARCHIVE", str(archive))
    run = ws.open_run("20261224_key", root=project, writer=str(project / "scripts" / "a.py"))
    ws.seal(project, run.run_id, reason="milestone", key=True)
    assert any(
        f.rule == "HPC-FLOW-002" and "not yet in ARCHIVE" in f.message
        for f in ws.run_status(project)
    )
    (archive / "results" / run.run_id).mkdir(parents=True)
    (archive / "results" / run.run_id / "PROMOTION.yaml").write_text("promoted: true\n")
    assert not [f for f in ws.run_status(project) if f.rule == "HPC-FLOW-002"]


def test_seal_records_slurm_accounting(project, monkeypatch, tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    sacct = bin_dir / "sacct"
    sacct.write_text("#!/bin/sh\necho '123|COMPLETED|s|e|00:01:00|00:00:50|1G|4G|4|node7'\n")
    sacct.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("SLURM_JOB_ID", "123")
    run = ws.open_run("20261224_job", root=project, writer=str(project / "scripts" / "a.py"))
    ws.seal(project, run.run_id, reason="QC figure")
    (row,) = _provenance(run)["slurm_accounting"]
    assert row["JobID"] == "123" and row["State"] == "COMPLETED" and row["NodeList"] == "node7"
    other = ws.open_run("20261224_job2", root=project, writer=str(project / "scripts" / "a.py"))
    monkeypatch.setattr(ws.runs, "accounting", lambda job_ids: None)
    assert "sacct not available" in ws.seal(project, other.run_id, reason="x")[1]


def _git_project(project):
    def git(*args):
        subprocess.run(["git", "-C", str(project), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                       check=True, capture_output=True)  # fmt: skip

    (project / ".gitignore").write_text("/results/\n/data/\n")
    (project / "src").mkdir(exist_ok=True)
    (project / "src" / "norm.py").write_text("SCALE = 1\n")
    git("init", "-q")
    git("add", "-A")
    git("commit", "-qm", "start")
    return git


def test_uncommitted_code_is_kept_as_a_patch(project, tmp_path):
    _git_project(project)
    writer = str(project / "scripts" / "qc.py")
    clean = ws.open_run("20261224_clean", root=project, writer=writer)
    source = _provenance(clean)["writers"]["scripts/qc.py"]["source"]
    assert source["dirty"] is False and "patch" not in source  # RUNS.tsv changes do not count
    (project / "src" / "norm.py").write_text("SCALE = 2\n")
    (project / "src" / "extra.py").write_text("OFFSET = 3\n")
    (project / "src" / "api_credentials.txt").write_text("not for the patch\n")
    run = ws.open_run("20261224_dirty", root=project, writer=writer)
    source = _provenance(run)["writers"]["scripts/qc.py"]["source"]
    assert source["dirty"] is True and source["uncaptured"] == ["src/api_credentials.txt"]
    patch = project / source["patch"]
    assert "not for the patch" not in patch.read_text()
    copy = tmp_path / "copy"  # the commit plus the patch restores the code that wrote
    subprocess.run(["git", "clone", "-q", str(project), str(copy)], check=True)
    subprocess.run(["git", "-C", str(copy), "checkout", "-q", source["commit"]], check=True)
    subprocess.run(["git", "-C", str(copy), "apply", str(patch)], check=True)
    assert (copy / "src" / "norm.py").read_text() == "SCALE = 2\n"
    assert (copy / "src" / "extra.py").read_text() == "OFFSET = 3\n"
    messages = ws.seal(project, run.run_id, reason="QC")
    assert any(  # the credentials file was not copied, so restoration is not claimed
        "uncommitted changes that were not copied (src/api_credentials.txt)" in m for m in messages
    )
    assert not any("restores its code" in m for m in messages)
    (project / "src" / "api_credentials.txt").unlink()
    complete = ws.open_run("20261224_complete", root=project, writer=writer)
    messages = ws.seal(project, complete.run_id, reason="QC")
    assert any("uncommitted changes; results/20261224_complete/source/" in m for m in messages)
    assert any("restores its code" in m for m in messages)


def test_tracked_secrets_data_and_large_files_stay_out_of_the_patch(project):
    git = _git_project(project)
    (project / "src" / "api_credentials.txt").write_text("token-old\n")
    (project / "data").mkdir()
    (project / "data" / "samples.tsv").write_text("s\nA\n")
    git("add", "-f", "src/api_credentials.txt", "data/samples.tsv")
    git("commit", "-qm", "tracked secret and data")
    (project / "src" / "api_credentials.txt").write_text("FAKE-SECRET-MARKER\n")
    (project / "data" / "samples.tsv").write_text("s\nA\nB\n")
    (project / "src" / "norm.py").write_text("SCALE = 3\n")
    (project / "src" / "big_module.py").write_text("X = 1\n" + "#" * 1_100_000 + "\n")
    run = ws.open_run("20261224_t1", root=project, writer=str(project / "scripts" / "a.py"))
    source = _provenance(run)["writers"]["scripts/a.py"]["source"]
    text = (project / source["patch"]).read_text()
    assert "FAKE-SECRET-MARKER" not in text and "samples.tsv" not in text
    assert "SCALE = 3" in text and "big_module" not in text
    assert source["uncaptured"] == [
        "data/samples.tsv",
        "src/api_credentials.txt",
        "src/big_module.py",
    ]
    messages = ws.seal(project, run.run_id, reason="QC")
    assert any("src/big_module.py" in m and m.startswith("WARNING") for m in messages)
    assert not any("restores its code" in m for m in messages)
    found = [f for f in ws.run_status(project) if f.rule == "CODE-PROV-008"]
    assert found and "src/big_module.py" in found[0].message


def test_any_file_name_is_captured(project, tmp_path):
    git = _git_project(project)
    (project / "src" / "análisis.py").write_text("A = 1\n")
    git("add", "-A")
    git("commit", "-qm", "accented name")
    (project / "src" / "análisis.py").write_text("A = 2\n")
    (project / "src" / "norm.py").write_text("SCALE = 6\n")
    (project / "src" / "030_secretome.py").write_text("GENES = 1\n")  # not a secret
    run = ws.open_run("20261224_names", root=project, writer=str(project / "scripts" / "a.py"))
    source = _provenance(run)["writers"]["scripts/a.py"]["source"]
    assert "uncaptured" not in source
    copy = tmp_path / "copy"
    subprocess.run(["git", "clone", "-q", str(project), str(copy)], check=True)
    subprocess.run(["git", "-C", str(copy), "checkout", "-q", source["commit"]], check=True)
    subprocess.run(["git", "-C", str(copy), "apply", str(project / source["patch"])], check=True)
    assert (copy / "src" / "análisis.py").read_text() == "A = 2\n"
    assert (copy / "src" / "030_secretome.py").read_text() == "GENES = 1\n"
    assert any("restores its code" in m for m in ws.seal(project, run.run_id, reason="QC"))


def test_project_in_a_subfolder_of_the_repository(project, tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    sub = repo / "analysis"
    shutil.rmtree(project / ".git")
    project.rename(sub)

    def git(*args):
        subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                       check=True, capture_output=True)  # fmt: skip

    (repo / "README.md").write_text("top\n")
    (sub / ".gitignore").write_text("/results/\n/data/\n")
    (sub / "src").mkdir(exist_ok=True)
    (sub / "src" / "norm.py").write_text("SCALE = 1\n")
    git("init", "-q")
    git("add", "-A")
    git("commit", "-qm", "repository with the project in a subfolder")
    (sub / "src" / "norm.py").write_text("SCALE = 7\n")
    (sub / "src" / "new.py").write_text("B = 1\n")
    (repo / "README.md").write_text("changed outside the project\n")
    run = ws.open_run("20261224_sub", root=sub, writer=str(sub / "scripts" / "a.py"))
    source = _provenance(run)["writers"]["scripts/a.py"]["source"]
    text = (sub / source["patch"]).read_text()
    assert "SCALE = 7" in text and "B = 1" in text and "outside the project" not in text
    assert "a/analysis/src/norm.py" in text and "b/analysis/src/new.py" in text
    assert source["uncaptured"] == [":/README.md"]  # outside the project: listed, not copied
    assert any("not copied (:/README.md)" in m for m in ws.seal(sub, run.run_id, reason="QC"))
    git("checkout", "--", "README.md")
    inside = ws.open_run("20261224_sub2", root=sub, writer=str(sub / "scripts" / "a.py"))
    assert any("restores its code" in m for m in ws.seal(sub, inside.run_id, reason="QC"))


def test_patches_ignore_user_git_settings_and_stale_patches_go(project, tmp_path):
    git = _git_project(project)
    for key, value in (("diff.noprefix", "true"), ("diff.relative", "true"),
                       ("color.diff", "always"), ("color.ui", "always")):  # fmt: skip
        git("config", key, value)
    (project / "src" / "norm.py").write_text("SCALE = 10\n")
    (project / "src" / "apiSecret.txt").write_text("hidden\n")  # camelCase secrets stay out
    (project / "src" / "serviceAccountCredentials.json").write_text("{}\n")
    writer = str(project / "scripts" / "a.py")
    run = ws.open_run("20261224_cfg", root=project, writer=writer)
    source = _provenance(run)["writers"]["scripts/a.py"]["source"]
    assert source["uncaptured"] == ["src/apiSecret.txt", "src/serviceAccountCredentials.json"]
    patch = project / source["patch"]
    assert "\x1b[" not in patch.read_text() and "a/src/norm.py" in patch.read_text()
    assert ws.provenance.patch_problem(project, source["commit"], patch) == ""
    git("checkout", "--", "src/norm.py")
    for name in ("apiSecret.txt", "serviceAccountCredentials.json"):
        (project / "src" / name).unlink()
    ws.open_run(run.run_id, root=project, writer=writer)  # the same writer, now clean
    assert not patch.exists()  # its earlier patch would otherwise reach the deposit


def test_a_deleted_large_file_stays_out_of_the_patch(project):
    git = _git_project(project)
    (project / "src" / "big_table.py").write_text("X = 1\n" + "#" * 1_100_000 + "\n")
    git("add", "-A")
    git("commit", "-qm", "large file")
    (project / "src" / "big_table.py").unlink()
    (project / "src" / "norm.py").write_text("SCALE = 8\n")
    run = ws.open_run("20261224_del", root=project, writer=str(project / "scripts" / "a.py"))
    source = _provenance(run)["writers"]["scripts/a.py"]["source"]
    assert source["uncaptured"] == ["src/big_table.py"]
    assert (project / source["patch"]).stat().st_size < 10_000


def test_seal_names_why_a_patch_cannot_be_checked(project):
    _git_project(project)
    (project / "src" / "norm.py").write_text("SCALE = 4\n")
    run = ws.open_run("20261224_gone", root=project, writer=str(project / "scripts" / "a.py"))
    (project / _provenance(run)["writers"]["scripts/a.py"]["source"]["patch"]).unlink()
    assert any("the patch file is missing" in m for m in ws.seal(project, run.run_id, reason="x"))
    assert "is not in this clone" in ws.provenance.patch_problem(
        project, "0" * 40, project / "README.md"
    )


def test_seal_warns_when_the_patch_does_not_apply(project):
    _git_project(project)
    (project / "src" / "norm.py").write_text("SCALE = 4\n")
    run = ws.open_run("20261224_bad", root=project, writer=str(project / "scripts" / "a.py"))
    patch = project / _provenance(run)["writers"]["scripts/a.py"]["source"]["patch"]
    patch.write_text("not a patch\n")
    messages = ws.seal(project, run.run_id, reason="QC")
    assert any("does not apply to" in m for m in messages)


def test_seal_warns_when_uncommitted_code_left_no_patch(project):
    _git_project(project)
    (project / "src" / "norm.py").write_text("SCALE = 5\n")
    run = ws.open_run("20261224_lost", root=project, writer=str(project / "scripts" / "a.py"))
    data = _provenance(run)
    (project / data["writers"]["scripts/a.py"]["source"].pop("patch")).unlink()
    (run.dir / "provenance.json").write_text(json.dumps(data))
    messages = ws.seal(project, run.run_id, reason="QC")
    assert any(
        m.startswith("WARNING scripts/a.py ran with uncommitted changes and no patch")
        for m in messages
    )
    found = [f for f in ws.run_status(project) if f.rule == "CODE-PROV-008"]
    assert [f.level for f in found] == ["WARNING"]


# --- raw inputs and deposits -----------------------------------------------------------------


def test_verify_raw_records_checks_and_never_rewrites(project):
    raw = project / "data" / "raw"
    (raw / "sub").mkdir(parents=True)
    (raw / "a.csv").write_text("a\n1\n")
    (raw / "sub" / "b.csv").write_text("b\n2\n")
    found = [str(f) for f in ws.verify_raw(project)]
    assert sum("not in config/raw_data.sha256" in f for f in found) == 2
    assert sum("writable" in f for f in found) == 2
    assert all("writable" in str(f) for f in ws.verify_raw(project, write=True))
    manifest = project / "config" / "raw_data.sha256"
    assert sorted(ws.read_manifest(manifest)) == ["a.csv", "sub/b.csv"]
    if shutil.which("sha256sum"):  # the manifest is what `sha256sum -c` reads
        subprocess.run(["sha256sum", "--quiet", "-c", str(manifest)], cwd=raw, check=True)
    for path in (raw / "a.csv", raw / "sub" / "b.csv"):
        path.chmod(0o444)
    assert ws.verify_raw(project) == []
    (raw / "a.csv").chmod(0o644)
    (raw / "a.csv").write_text("a\n9\n")
    (raw / "a.csv").chmod(0o444)
    (raw / "sub" / "b.csv").unlink()
    found = [str(f) for f in ws.verify_raw(project, write=True)]
    assert found == [
        "[ERROR] CODE-PROV-001 data/raw/a.csv: does not match config/raw_data.sha256: damaged or "
        "modified; restore it from its source",
        "[ERROR] CODE-PROV-001 data/raw/sub/b.csv: recorded but missing",
    ]
    assert len(ws.read_manifest(manifest)) == 2  # the recorded checksum is never replaced
    with (project / "PROJECT_CONTEXT.md").open("a") as handle:
        handle.write("- Raw data manifest: `data/raw.sha256`\n")
    assert sum("not in data/raw.sha256" in str(f) for f in ws.verify_raw(project)) == 1
    with pytest.raises(ws.WorkspaceError, match="not found"):
        ws.verify_raw(project, directory="archive/data/raw")


def test_bundle_manifest_of_a_sealed_run(project):
    run = ws.open_run("20261224_dep", root=project, writer=str(project / "scripts" / "make.py"))
    run.path("tables/dep_kept.csv").write_text("sample\nA\n")
    with run.atomic("dep_summary.json") as tmp:
        tmp.write_text("{}")
    (run.dir / "notes.txt").write_text("written by hand\n")
    with pytest.raises(ws.WorkspaceError, match="only sealed runs"):
        ws.bundle_run(project, run.run_id)
    messages = ws.seal(project, run.run_id, reason="deposit", key=True)
    assert any("workspace runs bundle 20261224_dep" in m for m in messages)
    target, findings = ws.bundle_run(project, run.run_id)
    assert target == project / "deposits" / "20261224_dep" / "MANIFEST.tsv"
    rows = [line.split("\t") for line in target.read_text().splitlines()]
    assert rows[0] == ["path", "size_bytes", "sha256", "produced_by"]
    by_path = {row[0]: row for row in rows[1:]}
    assert by_path["tables/dep_kept.csv"][1:] == [
        "9",
        hashlib.sha256(b"sample\nA\n").hexdigest(),
        "scripts/make.py",
    ]
    assert by_path["dep_summary.json"][3] == "scripts/make.py"
    assert by_path["provenance.json"][3] == "recipes/common/workspace"
    assert by_path["notes.txt"][3] == "unknown"
    assert [f.path for f in findings] == ["results/20261224_dep/notes.txt"]


def test_bundle_leaves_code_patches_out(project):
    _git_project(project)
    (project / "src" / "norm.py").write_text("SCALE = 9\n")
    run = ws.open_run("20261224_src", root=project, writer=str(project / "scripts" / "make.py"))
    run.path("kept.csv").write_text("a\n")
    ws.seal(project, run.run_id, reason="deposit")
    target, findings = ws.bundle_run(project, run.run_id)
    assert "source/scripts__make.py.patch" not in target.read_text()
    assert any("--with-source" in f.message for f in findings)
    target, findings = ws.bundle_run(project, run.run_id, with_source=True)
    assert "source/scripts__make.py.patch" in target.read_text()
    other = ws.open_run("20261224_fig", root=project, writer=str(project / "scripts" / "make.py"))
    other.path("source/fig2_source_data.csv").write_text("x\n1\n")  # a real output
    ws.seal(project, other.run_id, reason="deposit")
    target, findings = ws.bundle_run(project, other.run_id)
    assert "source/fig2_source_data.csv" in target.read_text()
    assert "source/scripts__make.py.patch" not in target.read_text()


def test_cli_exit_codes(project, capsys):
    assert ws.main(["--root", str(project), "research", "init", "qc", "--date", "2026-12-24"]) == 0
    assert capsys.readouterr().out.strip() == "_research/20261224_qc"
    assert ws.main(["--root", str(project), "research", "check"]) == 0
    assert ws.main(["--root", str(project), "runs", "new", "qc", "--date", "2026-12-24"]) == 0
    assert ws.main(["--root", str(project), "runs", "seal", "20261224_qc", "--reason", "x"]) == 2
    assert "no recorded writer" in capsys.readouterr().err
    assert ws.main(["--root", str(project), "runs", "status", "--strict"]) == 0
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "recipes.common.workspace",
            "--root",
            str(project),
            "notebooks",
            "index",
        ],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
