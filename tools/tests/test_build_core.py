"""Tests of ``tools/build_core.py``: parsing, the three tiers, overrides and the check mode."""

import re
from pathlib import Path

from tools.build_core import main, overridden_ids, parse_guide

ROOT = Path(__file__).resolve().parents[2]

GUIDE = """# Example guidelines

> Source: x · Version 1.2.3 (2026-12-04)

## 0. How to use this document

*Read when:* always.

* `EX-USE-001` **Read this guide whole.**

## 1. Data

*Read when:* you load data
or write it.

* `EX-DATA-001` **Never overwrite raw data.**
  * *Read when:* always.
  * *Why:* it cannot be recovered.
* `EX-DATA-002` **Store tables as Parquet**, not CSV.
  * *Why:* types survive.
  * *Deviate when:* a collaborator needs CSV;
    write both.

  | a | b |
  |---|---|

## Part B. Other

## 2. Steps

*Read when:* you run the steps.

1. `EX-STEP-001` **Run step one.**
   * *Read when:* always.
2. `EX-STEP-002` **Run step two.**
"""


def write_project(tmp_path: Path, context: str | None = None) -> Path:
    """Write a project with one guide (and optionally ``PROJECT_CONTEXT.md``); return its root."""
    (tmp_path / "guidelines").mkdir()
    (tmp_path / "guidelines" / "EXAMPLE_GUIDELINES.md").write_text(GUIDE, encoding="utf-8")
    if context is not None:
        (tmp_path / "PROJECT_CONTEXT.md").write_text(context, encoding="utf-8")
    return tmp_path


def run(root: Path, *extra: str) -> int:
    """Run the command on a project."""
    return main(
        [
            "--guides",
            str(root / "guidelines"),
            "--context",
            str(root / "PROJECT_CONTEXT.md"),
            "--out",
            str(root / "guidelines" / "routing"),
            *extra,
        ]
    )


def test_parses_sections_rules_and_core_marks():
    guide, problems = parse_guide("EXAMPLE_GUIDELINES.md", GUIDE)
    assert problems == []
    assert guide.version == "1.2.3"
    assert [s.number for s in guide.sections] == ["0", "1", "2"]
    assert guide.sections[0].core and not guide.sections[1].core
    assert guide.sections[1].read_when == "you load data or write it."
    rules = {r.rule_id: r for s in guide.sections for r in s.rules}
    assert {k for k, r in rules.items() if r.core} == {"EX-DATA-001", "EX-STEP-001"}
    assert rules["EX-DATA-002"].headline == "Store tables as Parquet"
    assert rules["EX-DATA-002"].deviate == "a collaborator needs CSV; write both."
    assert rules["EX-DATA-001"].deviate == ""
    assert "  | a | b |" in rules["EX-DATA-002"].lines  # a table inside the rule stays in it


def test_section_without_read_when_is_a_problem():
    _, problems = parse_guide("X.md", GUIDE.replace("*Read when:* you run the steps.", "Text."))
    assert problems == ["X.md:29: section without a '*Read when:*' line"]


def test_writes_core_router_and_compact(tmp_path):
    root = write_project(tmp_path)
    assert run(root) == 0
    out = root / "guidelines" / "routing"
    assert sorted(p.name for p in out.iterdir()) == [
        "CORE.md",
        "EXAMPLE_GUIDELINES.compact.md",
        "ROUTER.md",
    ]
    core = (out / "CORE.md").read_text()
    assert "### EXAMPLE_GUIDELINES.md §0 How to use this document" in core
    assert "`EX-USE-001` **Read this guide whole.**" in core
    assert "* `EX-DATA-001` **Never overwrite raw data.**" in core
    assert "* `EX-STEP-001` **Run step one.**" in core  # numbered rule written as a bullet
    assert "### EXAMPLE_GUIDELINES.md §2 Steps (core rules only)" in core
    assert "EX-DATA-002" not in core and "EX-STEP-002" not in core
    router = (out / "ROUTER.md").read_text()
    assert "§0" not in router  # a core section is not routed
    assert "- §1 Data: you load data or write it." in router
    assert "[`EXAMPLE_GUIDELINES.md`](../EXAMPLE_GUIDELINES.md)" in router
    compact = (out / "EXAMPLE_GUIDELINES.compact.md").read_text()
    assert "## §0 How to use this document (core)" in compact
    assert "- `EX-DATA-001` Never overwrite raw data. (core)" in compact
    assert (
        "- `EX-DATA-002` Store tables as Parquet *Deviate when:* a collaborator needs CSV; write both."
        in compact
    )
    assert "From `EXAMPLE_GUIDELINES.md` 1.2.3." in compact


def test_overrides_are_marked_and_unknown_ids_reported(tmp_path, capsys):
    context = (
        "# Project\n\n## Conventions\n\nSee EX-STEP-002.\n\n## Overrides\n\n"
        "- Adopted: EXAMPLE_GUIDELINES.md 1.2.3.\n- `EX-DATA-001`: copy raw data first.\n"
        "- `EX-DATA-002`: CSV only.\n- `EX-OLD-009`: retired.\n\n## Decisions log\n\nEX-STEP-001\n"
    )
    root = write_project(tmp_path, context)
    assert overridden_ids(context) == {"EX-DATA-001", "EX-DATA-002", "EX-OLD-009"}
    assert run(root) == 0
    assert "*Overrides* cites EX-OLD-009, which no adopted guide holds" in capsys.readouterr().err
    out = root / "guidelines" / "routing"
    marker = "*(overridden in `PROJECT_CONTEXT.md`)*"
    assert f"**Never overwrite raw data.** {marker}" in (out / "CORE.md").read_text()
    assert "Overridden: `EX-DATA-001`, `EX-DATA-002`." in (out / "ROUTER.md").read_text()
    compact = (out / "EXAMPLE_GUIDELINES.compact.md").read_text()
    assert re.search(rf"`EX-DATA-002` .*{re.escape(marker)}", compact)
    assert marker not in compact.split("EX-STEP-002")[1]  # cited outside *Overrides* only
    assert "*Overrides* of `PROJECT_CONTEXT.md`" in (out / "CORE.md").read_text()


def test_check_reports_missing_stale_and_extra_files(tmp_path, capsys):
    root = write_project(tmp_path)
    out = root / "guidelines" / "routing"
    assert run(root, "--check") == 1
    assert "CORE.md: missing or stale" in capsys.readouterr().out
    assert run(root) == 0
    assert run(root, "--check") == 0
    (out / "ROUTER.md").write_text("edited", encoding="utf-8")
    (out / "OLD.compact.md").write_text(
        "<!-- Generated by build_core.py: do not edit; regenerate. -->"
    )
    (out / "NOTES.md").write_text("kept: not generated")
    assert run(root, "--check") == 1
    printed = capsys.readouterr().out
    assert "ROUTER.md: missing or stale" in printed
    assert "OLD.compact.md: no longer generated" in printed
    assert "NOTES.md" not in printed
    assert run(root) == 0
    assert not (out / "OLD.compact.md").exists() and (out / "NOTES.md").exists()


def test_guide_not_in_routing_format_fails(tmp_path, capsys):
    root = write_project(tmp_path)
    path = root / "guidelines" / "EXAMPLE_GUIDELINES.md"
    path.write_text(GUIDE.replace("*Read when:* you run the steps.\n", ""), encoding="utf-8")
    assert run(root) == 1
    assert "section without a '*Read when:*' line" in capsys.readouterr().out
    assert not (root / "guidelines" / "routing").exists()


def test_every_section_and_rule_of_the_real_guides_is_reachable():
    active = {
        line.split("\t")[0]
        for line in (ROOT / "RULE_IDS.tsv").read_text().splitlines()
        if "\tactive\t" in line
    }
    found = set()
    for path in sorted((ROOT / "guidelines").glob("*_GUIDELINES.md")):
        guide, problems = parse_guide(path.name, path.read_text(encoding="utf-8"))
        assert problems == []
        numbered = re.findall(r"^## (\d+)\. ", path.read_text(encoding="utf-8"), re.M)
        assert [s.number for s in guide.sections] == numbered
        assert all(s.read_when for s in guide.sections)
        found |= {r.rule_id for s in guide.sections for r in s.rules if r.headline}
    assert found == active


def test_core_rules_of_one_section_share_one_heading(tmp_path):
    root = write_project(tmp_path)
    path = root / "guidelines" / "EXAMPLE_GUIDELINES.md"
    path.write_text(
        GUIDE.replace(
            "  * *Why:* types survive.", "  * *Read when:* always.\n  * *Why:* types survive."
        ),
        encoding="utf-8",
    )
    assert run(root) == 0
    core = (root / "guidelines" / "routing" / "CORE.md").read_text()
    assert core.count("### EXAMPLE_GUIDELINES.md §1 Data (core rules only)") == 1
    assert core.index("`EX-DATA-001`") < core.index("`EX-DATA-002`")
