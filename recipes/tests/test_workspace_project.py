"""Tests for `workspace project check` and `workspace session` (recipes/common/workspace/)."""

import json
import os
import subprocess
import time
from pathlib import Path

import pytest

from recipes.common import workspace as ws
from recipes.common.workspace import project as wp

SECTIONS = [
    "Purpose",
    "Stack",
    "Layout",
    "Domain vocabulary",
    "Data model and invariants",
    "Conventions",
    "Interfaces",
    "Overrides",
    "Decisions log",
]
ADOPTED = "- Adopted guides: CODING_GUIDELINES.md 4.12.0, AGENTIC_GUIDELINES.md 1.7.1\n"


def _context(overrides=ADOPTED, extra=""):
    parts = ["# Project context\n"]
    for number, title in enumerate(SECTIONS, start=1):
        body = overrides if title == "Overrides" else "None."
        parts.append(f"## {number}. {title}\n\n{body}\n")
    return "\n".join(parts) + extra


def _guide(path: Path, version: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"# Guide\n\n> Source: <https://example.org> · Version {version} (2026-12-24)\n"
    )


def _commit(root: Path, message="update", when=None):
    env = {**os.environ}
    if when is not None:
        stamp = f"{int(when)} +0000"
        env.update(GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp)
    subprocess.run(["git", "-C", str(root), "add", "-A"], check=True, env=env)
    subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm",
         message],
        check=True,
        env=env,
    )  # fmt: skip


@pytest.fixture(autouse=True)
def _no_cluster(monkeypatch):
    for name in ("PROJECT_WORK", "PROJECT_ARCHIVE", "PROJECT_QUOTA_CMD", "GITHUB_TOKEN",
                 *ws.provenance.CACHE_VARIABLES):  # fmt: skip
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def analysis(tmp_path: Path) -> Path:
    root = tmp_path / "analysis"
    root.mkdir()
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    (root / ".gitignore").write_text(
        "/data/\n/results/\n.venv/\n__pycache__/\n.ipynb_checkpoints/\n/guidelines/routing/\n"
        "/_research/\n/_sandbox/\n/_research_work\n/_sandbox_work\n"
    )
    (root / "AGENTS.md").write_text("# Agents\n\nRead PROJECT_CONTEXT.md.\n")
    (root / "README.md").write_text("# Analysis\n\nSee [the map](CODE_MAP.md) and `src/pkg/`.\n")
    (root / "CODE_MAP.md").write_text("# Map\n\n`src/pkg/io.py` reads `data/raw/`.\n")
    (root / "PROJECT_CONTEXT.md").write_text(_context())
    _guide(root / "guidelines" / "CODING_GUIDELINES.md", "4.12.0")
    _guide(root / "guidelines" / "AGENTIC_GUIDELINES.md", "1.7.1")
    (root / "guidelines" / "routing").mkdir()
    (root / "guidelines" / "routing" / "CORE.md").write_text("core\n")
    (root / "guidelines" / "routing" / "ROUTER.md").write_text("router\n")
    (root / "guidelines" / "GLOSSARY.md").write_text("# Glossary\n")
    (root / "src" / "pkg").mkdir(parents=True)
    (root / "src" / "pkg" / "io.py").write_text("PATH = 'data/raw/counts.csv'\n")
    _commit(root, "start")
    return root


def _messages(findings, rule=None):
    return [
        f"{f.level} {f.rule} {f.path}: {f.message}" for f in findings if rule in (None, f.rule)
    ]


# --- documents, sections and adopted guides ----------------------------------------------------


def test_clean_project_passes(analysis):
    assert ws.check_project(analysis) == []


def test_documents_and_sections(analysis):
    (analysis / "AGENTS.md").unlink()
    text = _context().replace("## 5. Data model and invariants\n\nNone.\n", "")
    text = text.replace("## 6. Conventions\n\nNone.", "## 6. Conventions\n")
    (analysis / "PROJECT_CONTEXT.md").write_text(text)
    found = _messages(ws.check_project(analysis))
    assert "ERROR CODE-PROJ-013 AGENTS.md: missing from the required documentation set" in found
    assert any("'5. Data model and invariants' missing" in m for m in found)
    assert any("'6. Conventions' is empty; write `None.`" in m for m in found)
    swapped = (
        _context()
        .replace("## 1. Purpose", "## 3. Purpose")
        .replace("## 3. Layout", "## 1. Layout")
    )
    (analysis / "PROJECT_CONTEXT.md").write_text(swapped)
    assert any("out of order" in m for m in _messages(ws.check_project(analysis)))
    # Titles swapped with the numbers left in sequence are out of order too.
    titles = (
        _context()
        .replace("## 1. Purpose", "## 1. @@")
        .replace("## 2. Stack", "## 2. Purpose")
        .replace("## 1. @@", "## 1. Stack")
    )
    (analysis / "PROJECT_CONTEXT.md").write_text(titles)
    assert any(
        "'1. Stack' stands where '1. Purpose' belongs" in m
        for m in _messages(ws.check_project(analysis))
    )
    # A missing section does not hide one that is out of order, nor the reverse.
    (analysis / "PROJECT_CONTEXT.md").write_text(
        titles.replace("## 5. Data model and invariants\n\nNone.\n", "")
    )
    found = _messages(ws.check_project(analysis))
    assert any("'5. Data model and invariants' missing" in m for m in found)
    assert any("'1. Stack' stands where '1. Purpose' belongs" in m for m in found)
    (analysis / "PROJECT_CONTEXT.md").write_text(text)
    assert not any("out of order" in m for m in _messages(ws.check_project(analysis)))
    # Numbers kept, places swapped.
    moved = (
        _context()
        .replace("## 1. Purpose\n\nNone.\n", "")
        .replace("## 3. Layout", "## 1. Purpose\n\nNone.\n\n## 3. Layout")
    )
    (analysis / "PROJECT_CONTEXT.md").write_text(moved)
    assert any(
        "'1. Purpose' comes after '2. Stack'" in m for m in _messages(ws.check_project(analysis))
    )


def test_routing_files_and_glossary(analysis):
    (analysis / "guidelines" / "routing" / "CORE.md").unlink()
    (analysis / "guidelines" / "routing" / "ROUTER.md").unlink()
    (analysis / "guidelines" / "GLOSSARY.md").unlink()
    found = _messages(ws.check_project(analysis))
    assert "ERROR CODE-PROJ-013 guidelines/routing/CORE.md: missing from the required " \
        "documentation set" in found  # fmt: skip
    assert any(m.startswith("ERROR CODE-PROJ-013 guidelines/routing/ROUTER.md") for m in found)
    assert any(m.startswith("WARNING CODE-USE-001 guidelines/GLOSSARY.md") for m in found)


def test_adopted_guides_against_copies(analysis):
    _guide(analysis / "guidelines" / "CODING_GUIDELINES.md", "4.13.0")
    (rule,) = _messages(ws.check_project(analysis))
    assert rule.startswith("WARNING CODE-PROJ-008") and "update the line" in rule
    _guide(analysis / "guidelines" / "CODING_GUIDELINES.md", "5.0.0")
    assert _messages(ws.check_project(analysis), "CODE-USE-007")[0].startswith("ERROR")
    _guide(analysis / "guidelines" / "CODING_GUIDELINES.md", "4.12.0")
    _guide(analysis / "guidelines" / "STATISTICS_GUIDELINES.md", "1.0.0")
    assert "copied but not listed" in _messages(ws.check_project(analysis))[0]
    (analysis / "PROJECT_CONTEXT.md").write_text(_context(overrides="None."))
    assert "start *Overrides* with" in _messages(ws.check_project(analysis), "CODE-PROJ-008")[0]


# --- repository hygiene ------------------------------------------------------------------------


def test_gitignore_must_cover_data_and_results(analysis):
    (analysis / ".gitignore").write_text("/results/\n/guidelines/routing/\n")
    found = _messages(ws.check_project(analysis), "CODE-VCS-005")
    assert "ERROR CODE-VCS-005 .gitignore: 'data/' is not ignored; add 'data/'" in found
    assert sum(m.startswith("WARNING") for m in found) == 3  # .venv, __pycache__, checkpoints


def test_lockfile_and_licence_inventory(analysis):
    (analysis / "environment.yml").write_text("name: x\n")
    _commit(analysis, "environment", when=1_700_000_000)
    assert "no lockfile" in _messages(ws.check_project(analysis), "CODE-REPRO-004")[0]
    (analysis / "conda-lock.yml").write_text("lock\n")
    (analysis / "licenses.csv").write_text("package,licence\n")
    _commit(analysis, "lock", when=1_700_000_100)
    assert ws.check_project(analysis) == []
    (analysis / "environment.yml").write_text("name: x\ndependencies: [polars]\n")
    _commit(analysis, "add polars", when=1_700_000_200)
    assert _messages(ws.check_project(analysis)) == [
        "WARNING CODE-REPRO-004 conda-lock.yml: older than environment.yml; regenerate it"
    ]
    (analysis / "conda-lock.yml").write_text("lock 2\n")
    _commit(analysis, "relock", when=1_700_000_300)
    assert _messages(ws.check_project(analysis)) == [
        "WARNING CODE-LIC-002 licenses.csv: older than conda-lock.yml; regenerate it"
    ]
    (analysis / "licenses.csv").unlink()
    (analysis / "PROJECT_CONTEXT.md").write_text(
        _context(extra="\n- Licence inventory: docs/licences.tsv\n")
    )
    assert (
        "declared licence inventory missing"
        in _messages(ws.check_project(analysis), "CODE-LIC-002")[0]
    )


def test_absolute_paths_in_code(analysis):
    (analysis / "src" / "pkg" / "io.py").write_text(
        "# example: /home/alex/old.csv\n"
        "PATH = '/home/alex/data.csv'\n"
        "URL = 'https://example.org/data/x.csv'\n"
        "LOCAL = 'results/data/x.csv'\n"
    )
    (analysis / "scripts").mkdir()
    (analysis / "scripts" / "run.sh").write_text("cd /scratch/alex/proj\n")
    (analysis / "config" / "sites").mkdir(parents=True)
    (analysis / "config" / "sites" / "hyperion.env").write_text(
        'PROJECT_WORK="/scratch/${USER}"\n'
    )
    found = _messages(ws.check_project(analysis), "CODE-CONF-002")
    assert len(found) == 2
    assert found[0].startswith(
        "ERROR CODE-CONF-002 src/pkg/io.py:2: absolute path /home/alex/data.csv"
    )
    assert found[1].startswith("WARNING CODE-CONF-002 scripts/run.sh:1")


def test_tracked_data_and_large_files(analysis):
    (analysis / ".gitignore").write_text(
        "/results/\n.venv/\n__pycache__/\n.ipynb_checkpoints/\n/guidelines/routing/\n"
    )
    (analysis / "data").mkdir()
    (analysis / "data" / "manifest.csv").write_text("sample\nA\n")
    (analysis / "assets").mkdir()
    (analysis / "assets" / "big.bin").write_bytes(b"0" * 5_100_000)
    _commit(analysis, "data")
    found = _messages(ws.check_project(analysis), "CODE-PROV-002")
    assert found[0].startswith("ERROR CODE-PROV-002 data/manifest.csv: tracked under data/")
    assert found[1].startswith("WARNING CODE-PROV-002 assets/big.bin: 5.1 MB")
    listed = _context(
        extra="\n- `data/manifest.csv`: sample manifest, from `scripts/manifest.py`.\n"
    )
    (analysis / "PROJECT_CONTEXT.md").write_text(listed)
    assert len(_messages(ws.check_project(analysis), "CODE-PROV-002")) == 1


def test_map_and_readme_paths(analysis):
    (analysis / "CODE_MAP.md").write_text(
        "# Map\n\n[Loader](src/pkg/load.py) and `src/pkg/gone.py`; `guidelines/routing/CORE.md` "
        "is generated.\n\n```bash\npython src/pkg/never.py\n```\n"
    )
    found = _messages(ws.check_project(analysis), "CODE-PROJ-012")
    assert found == [
        "ERROR CODE-PROJ-012 CODE_MAP.md: broken link src/pkg/load.py",
        "WARNING CODE-PROJ-012 CODE_MAP.md: names src/pkg/gone.py, which does not exist",
    ]


# --- pipeline deviations -----------------------------------------------------------------------

DEVIATION = """
- id: DEV-001
  rule: SC-QUANT-001
  pipeline: nf-core/scrnaseq
  pinned: 4.2.0
  step: STAR_ALIGN
  level: 4
  fact: "nextflow_schema.json: star_feature does not accept GeneFull_Ex50pAS"
  reentry: "Solo.out unchanged"
  equivalence_test: tests/test_fork.py
  confirmed: {by: user, on: 2026-11-03}
  upstream: https://github.com/nf-core/scrnaseq/pull/400
  return_condition:
    schema_accepts: {param: star_feature, value: GeneFull_Ex50pAS}
"""


def _with_deviations(root: Path, entries: str):
    block = "\n```yaml\npipeline_deviations:" + entries.replace("\n", "\n  ") + "\n```\n"
    (root / "PROJECT_CONTEXT.md").write_text(_context(overrides=ADOPTED + block))


def test_deviation_block_is_validated(analysis):
    pytest.importorskip("yaml")
    (analysis / "tests").mkdir()
    (analysis / "tests" / "test_fork.py").write_text("")
    _with_deviations(analysis, DEVIATION)
    assert ws.check_project(analysis) == []
    broken = DEVIATION.replace("  confirmed: {by: user, on: 2026-11-03}\n", "")
    broken = broken.replace("  step: STAR_ALIGN\n", "").replace("schema_accepts", "when_ready")
    broken = broken.replace("tests/test_fork.py", "tests/test_missing.py")
    _with_deviations(analysis, broken + broken)
    found = _messages(ws.check_project(analysis))
    assert any("missing step" in m for m in found)
    assert any("levels 4 and 5 need confirmed" in m for m in found)
    assert any("return_condition must be one of" in m for m in found)
    assert any("CODE-PIPE-003" in m and "test_missing.py" in m for m in found)
    assert any("duplicate id" in m for m in found)


def test_online_return_conditions(analysis, monkeypatch):
    pytest.importorskip("yaml")
    (analysis / "tests").mkdir()
    (analysis / "tests" / "test_fork.py").write_text("")
    manual = DEVIATION.replace("DEV-001", "DEV-002").replace(
        "    schema_accepts: {param: star_feature, value: GeneFull_Ex50pAS}", "    manual: reread"
    )
    issue = DEVIATION.replace("DEV-001", "DEV-003").replace(
        "    schema_accepts: {param: star_feature, value: GeneFull_Ex50pAS}",
        "    issue_closed: https://github.com/nf-core/scrnaseq/issues/12",
    )
    _with_deviations(analysis, DEVIATION + manual + issue)
    schema = {
        "$defs": {"star": {"properties": {"star_feature": {"enum": ["Gene", "GeneFull_Ex50pAS"]}}}}
    }
    pages = {
        "https://api.github.com/repos/nf-core/scrnaseq/releases/latest": {"tag_name": "4.3.0"},
        "https://raw.githubusercontent.com/nf-core/scrnaseq/4.3.0/nextflow_schema.json": schema,
        "https://api.github.com/repos/nf-core/scrnaseq/issues/12": {"state": "open"},
    }
    monkeypatch.setattr(wp, "_fetch", lambda url: json.dumps(pages[url]).encode())
    assert ws.check_project(analysis) == []  # offline: nothing to report
    found = _messages(ws.check_project(analysis, online=True))
    assert found == [
        "WARNING CODE-PIPE-005 PROJECT_CONTEXT.md:DEV-001: return condition schema_accepts is met: "
        "return to the pipeline; previous outputs become stale (CODE-IFACE-003)",
        "WARNING CODE-PIPE-005 PROJECT_CONTEXT.md:DEV-002: manual return condition: review it this "
        "release",
    ]

    def offline(url):
        raise OSError("network unreachable")

    monkeypatch.setattr(wp, "_fetch", offline)
    assert any("could not check" in m for m in _messages(ws.check_project(analysis, online=True)))


# --- cluster -----------------------------------------------------------------------------------


def test_site_links_on_a_cluster(analysis, monkeypatch, tmp_path):
    work = tmp_path / "scratch" / "analysis"
    work.mkdir(parents=True)
    monkeypatch.setenv("PROJECT_WORK", str(work))
    for name in ws.provenance.CACHE_VARIABLES:
        monkeypatch.setenv(name, str(work / "cache" / name.lower()))
    found = _messages(ws.check_project(analysis), "HPC-STOR-004")
    assert len(found) == len(wp.SITE_LINKS) and "setup_storage.sh" in found[0]
    for name, target in wp.SITE_LINKS.items():
        (work / target).mkdir(exist_ok=True)
        (analysis / name).symlink_to(work / target)
    (analysis / ".gitignore").write_text(
        (analysis / ".gitignore").read_text()
        + "/work\n/logs\n/images\n/_research_work\n/_sandbox_work\n"
    )
    assert _messages(ws.check_project(analysis), "HPC-STOR-004") == []
    (analysis / "logs").unlink()
    (analysis / "logs").symlink_to(tmp_path)
    assert "expected" in _messages(ws.check_project(analysis), "HPC-STOR-004")[0]


# --- session -----------------------------------------------------------------------------------


def test_session_report(analysis, monkeypatch):
    (analysis / "handoffs").mkdir()
    (analysis / "handoffs" / "CURRENT.md").write_text("# State\n")
    _commit(analysis, "handoff", when=1_700_000_000)
    (analysis / "src" / "pkg" / "io.py").write_text("PATH = 'data/raw/other.csv'\n")
    _commit(analysis, "change", when=1_700_864_000)  # ten days later
    (analysis / "src" / "pkg" / "new.py").write_text("")
    folder = ws.init_exploration(analysis, "depth", date="2026-11-01")
    old = time.time() - 30 * 86400
    os.utime(folder / "notes.md", (old, old))
    ws.new_run(analysis, "qc", date="2026-12-20")
    monkeypatch.setenv("PROJECT_QUOTA_CMD", "echo scratch 81% used")
    lines = ws.session_report(analysis)
    text = "\n".join(lines)
    assert lines[0].startswith("Branch: ") and "2 changes not committed" in lines[0]
    assert "handoffs/CURRENT.md: changed 2023-11-14; 10 days older than the last commit" in text
    assert "Open runs: 1" in text and "20261220_qc (since 2026-12-20)" in text
    assert "_research/20261101_depth: notes.md unchanged for" in text
    assert "Quota (echo scratch 81% used" in text and "  scratch 81% used" in text
    assert "Backup: not declared in PROJECT_CONTEXT.md" in text
    (analysis / "PROJECT_CONTEXT.md").write_text(
        _context(extra="\n- Backup: Nextcloud sync of ~/projects\n")
    )
    assert "Backup: Nextcloud sync of ~/projects" in ws.session_report(analysis)


def test_cli_project_and_session(analysis, capsys):
    assert ws.main(["--root", str(analysis), "project", "check"]) == 0
    assert capsys.readouterr().out.strip() == "OK"
    (analysis / "AGENTS.md").unlink()
    assert ws.main(["--root", str(analysis), "project", "check"]) == 1
    assert ws.main(["--root", str(analysis), "session"]) == 0
    assert "Handoffs: none" in capsys.readouterr().out
