"""Tests for the standalone DVC notebook example, checked with recipes/common/workspace.py."""

import shutil
from pathlib import Path

import pytest

from recipes.common import workspace as ws
from recipes.notebook_project.src.qc_demo import load_counts, retain, save_counts

pytest.importorskip("yaml")

DEMO = Path(__file__).resolve().parents[1] / "notebook_project"


def test_cutoff(tmp_path):
    data = load_counts(DEMO / "fixtures/counts.csv")
    kept = retain(data, 100)
    assert kept == {"A": 120, "C": 100, "D": 160}
    assert sum(retain(data, 101).values()) == 280
    out = tmp_path / "kept.csv"
    save_counts(kept, out)
    assert load_counts(out) == kept
    with pytest.raises(FileExistsError):
        save_counts(kept, out)


def test_invalid_input(tmp_path):
    path = tmp_path / "duplicate.csv"
    path.write_text("sample,reads\nA,10\nA,20\n")
    with pytest.raises(ValueError):
        load_counts(path)


def test_example_passes_the_workspace_checks():
    assert ws.check_notebooks(DEMO) == []
    assert ws.check_exploration(DEMO) == []
    assert ws.update_index(DEMO) == []


def test_reading_route_is_rewritten_only_between_markers(tmp_path):
    root = shutil.copytree(DEMO, tmp_path / "demo")
    readme = root / "README.md"
    original = readme.read_text()
    start, end = original.index(ws.README_START), original.index(ws.README_END)
    readme.write_text(original[: start + len(ws.README_START)] + "\nstale\n" + original[end:])
    assert any("stale" in f.message for f in ws.update_index(root))
    assert ws.update_index(root, write=True) == []
    assert readme.read_text() == original
    rows = [line for line in original.splitlines() if line.startswith("| 0")]
    assert [row.split(" | ")[1].split("]")[0] for row in rows] == [
        "[010_inspect",
        "[020_filter",
        "[010_summarize",
    ]  # each phase numbers its notebooks from 010


@pytest.mark.parametrize(
    ("source", "message"),
    [("_research/counts.csv", "exploratory path"), ("results/summary.json", "dependency cycle")],
)
def test_invalid_graph(tmp_path, source, message):
    root = shutil.copytree(DEMO, tmp_path / "demo")
    config = root / "dvc.yaml"
    config.write_text(config.read_text().replace("data/counts.csv", source))
    assert message in "\n".join(map(str, ws.update_index(root)))
