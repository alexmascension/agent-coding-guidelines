"""Tests of ``tools/build_core.py``: parsing, 2-level routing, overrides, stripping and check mode."""

import re
from pathlib import Path

from tools.build_core import main, overridden_ids, override_entries, parse_guide

ROOT = Path(__file__).resolve().parents[2]

GUIDE = """# Example guidelines

> Source: x · Version 1.2.3 (2026-12-04)

## 0. How to use this document

*Read when:* always.

* `EX-USE-001` **Read this guide whole.**
  * *Why:* context matters.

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
  * *Deviate when:* an upstream tool only accepts TSV.

  | a | b |
  |---|---|

* `EX-DATA-003` **Keep identifiers exact.**
  * *Scope:* applies to primary keys only.

## Part B. Other

## 2. Steps

*Read when:* you run the steps.

1. `EX-STEP-001` **Run step one
   before step two.**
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
    assert (
        rules["EX-DATA-002"].deviate
        == "a collaborator needs CSV; write both. *Deviate when:* an upstream tool only accepts TSV."
    )
    assert rules["EX-DATA-003"].deviate == "*Scope:* applies to primary keys only."
    assert rules["EX-DATA-001"].deviate == ""
    assert "  | a | b |" in rules["EX-DATA-002"].lines


def test_inline_deviate_when_does_not_truncate():
    text = (
        "# Inline\n\n> Version 1.0.0\n\n## 1. S\n\n*Read when:* testing.\n\n"
        "* `IN-S-001` **Do X.**\n"
        "  * *Why:* reason. *Trade-off:* cost. *Deviate when:* no port exists, or the port is\n"
        "    not validated for the analysis at hand.\n"
    )
    guide, problems = parse_guide("IN_GUIDELINES.md", text)
    assert problems == []
    assert (
        guide.sections[0].rules[0].deviate
        == "no port exists, or the port is not validated for the analysis at hand."
    )


def test_section_without_read_when_is_a_problem():
    _, problems = parse_guide("X.md", GUIDE.replace("*Read when:* you run the steps.", "Text."))
    assert len(problems) == 1 and "section without a '*Read when:*' line" in problems[0]


def test_writes_core_two_level_router_and_compact(tmp_path):
    root = write_project(tmp_path)
    assert run(root) == 0
    out = root / "guidelines" / "routing"
    assert sorted(p.name for p in out.iterdir()) == [
        "CORE.md",
        "EXAMPLE_GUIDELINES.compact.md",
        "EXAMPLE_GUIDELINES.router.md",
        "ROUTER.md",
    ]
    core = (out / "CORE.md").read_text(encoding="utf-8")
    assert "### EXAMPLE_GUIDELINES.md §0 How to use this document [L" in core
    assert "`EX-USE-001` **Read this guide whole.**" in core
    assert "* `EX-DATA-001` **Never overwrite raw data.**" in core
    assert "* `EX-STEP-001` **Run step one" in core  # numbered rule written as a bullet
    assert "### EXAMPLE_GUIDELINES.md §2 Steps (core rules only) [L" in core
    assert "EX-DATA-002" not in core and "EX-STEP-002" not in core
    # Rationale and redundant *Read when:* always are stripped from CORE.md.
    assert "*Why:*" not in core
    assert "*Read when:*" not in core

    router = (out / "ROUTER.md").read_text(encoding="utf-8")
    assert "[`EXAMPLE_GUIDELINES.md`](EXAMPLE_GUIDELINES.router.md)" in router
    assert "2 routed sections" in router

    l2 = (out / "EXAMPLE_GUIDELINES.router.md").read_text(encoding="utf-8")
    assert "§0" not in l2  # a core section is not routed
    assert re.search(r"- §1 Data \[L\d+-L\d+, ~\d+ tok\]: you load data or write it\.", l2)
    assert "[`EXAMPLE_GUIDELINES.md`](../EXAMPLE_GUIDELINES.md)" in l2
    assert "[`EXAMPLE_GUIDELINES.compact.md`](EXAMPLE_GUIDELINES.compact.md)" in l2

    compact = (out / "EXAMPLE_GUIDELINES.compact.md").read_text(encoding="utf-8")
    assert re.search(r"## §0 How to use this document \(core\) \[L\d+-L\d+\]", compact)
    assert "- `EX-DATA-001` Never overwrite raw data. (core)" in compact
    assert "*Deviate when:* a collaborator needs CSV; write both." in compact
    assert "*Deviate when:* an upstream tool only accepts TSV." in compact
    assert (
        "- `EX-DATA-003` Keep identifiers exact. *Scope:* applies to primary keys only." in compact
    )
    assert "From `EXAMPLE_GUIDELINES.md` 1.2.3." in compact


def test_overrides_ignore_code_fences_and_mark_multiline_headline_cleanly(tmp_path, capsys):
    context = (
        "# Project\n\n## Conventions\n\nSee EX-STEP-002.\n\n## Overrides\n\n"
        "- Adopted: EXAMPLE_GUIDELINES.md 1.2.3.\n"
        "```yaml\n# YAML comment must not end Overrides\npipeline_deviations: []\n```\n"
        "- `EX-DATA-001`: copy raw data first.\n"
        "- `EX-DATA-002`: CSV only.\n"
        "- `EX-STEP-001`: custom order.\n"
        "- `EX-OLD-009`: retired.\n\n## Decisions log\n\nEX-STEP-002\n"
    )
    root = write_project(tmp_path, context)
    assert overridden_ids(context) == {"EX-DATA-001", "EX-DATA-002", "EX-STEP-001", "EX-OLD-009"}
    assert run(root) == 0
    assert "*Overrides* cites EX-OLD-009, which no adopted guide holds" in capsys.readouterr().err
    out = root / "guidelines" / "routing"
    marker = "*(overridden in `PROJECT_CONTEXT.md`)*"
    core = (out / "CORE.md").read_text(encoding="utf-8")
    assert f"**Never overwrite raw data.** {marker}" in core
    # Multi-line bold headline: marker placed AFTER closing **, not mid-sentence.
    assert f"before step two.** {marker}" in core
    assert f"Run step one {marker}" not in core
    l1 = (out / "ROUTER.md").read_text(encoding="utf-8")
    assert "Overridden: `EX-DATA-001`, `EX-DATA-002`, `EX-STEP-001`." in l1
    l2 = (out / "EXAMPLE_GUIDELINES.router.md").read_text(encoding="utf-8")
    assert "Overridden: `EX-DATA-001`, `EX-DATA-002`." in l2
    compact = (out / "EXAMPLE_GUIDELINES.compact.md").read_text(encoding="utf-8")
    assert re.search(rf"`EX-DATA-002` .*{re.escape(marker)}", compact)
    assert marker not in compact.split("EX-STEP-002")[1]
    assert "*Overrides* of `PROJECT_CONTEXT.md`" in core


def test_check_reports_missing_stale_and_extra_files(tmp_path, capsys):
    root = write_project(tmp_path)
    out = root / "guidelines" / "routing"
    assert run(root, "--check") == 1
    assert "CORE.md: missing or stale" in capsys.readouterr().out
    assert run(root) == 0
    assert run(root, "--check") == 0
    (out / "ROUTER.md").write_text("edited", encoding="utf-8")
    (out / "OLD.compact.md").write_text(
        "<!-- Generated by build_core.py: do not edit; regenerate. -->", encoding="utf-8"
    )
    (out / "NOTES.md").write_text("kept: not generated", encoding="utf-8")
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
        for line in (ROOT / "RULE_IDS.tsv").read_text(encoding="utf-8").splitlines()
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
    core = (root / "guidelines" / "routing" / "CORE.md").read_text(encoding="utf-8")
    assert core.count("### EXAMPLE_GUIDELINES.md §1 Data (core rules only)") == 1
    assert core.index("`EX-DATA-001`") < core.index("`EX-DATA-002`")


def test_only_the_leading_identifier_of_an_override_is_overridden(tmp_path, capsys):
    context = (
        "# Project\n\n## Overrides\n\nAdopted guides: EXAMPLE_GUIDELINES.md 1.2.3\n\n"
        "- `EX-DATA-001`: copy raw data first, because `EX-STEP-001` needs them.\n"
        "  * see also EX-STEP-002\n"
        "1. **EX-DATA-002** CSV only.\n\n"
        "We relax EX-OLD-009 here.\n\n## Decisions log\n\nEX-STEP-002\n"
    )
    found, old_format = override_entries(context)
    assert found == {"EX-DATA-001", "EX-DATA-002", "EX-OLD-009"}
    assert old_format == ["We relax EX-OLD-009 here."]
    root = write_project(tmp_path, context)
    assert run(root) == 0
    assert "does not start with the identifier of the rule it replaces" in capsys.readouterr().err
    core = (root / "guidelines" / "routing" / "CORE.md").read_text(encoding="utf-8")
    assert "before step two.** *(overridden" not in core  # EX-STEP-001 is only a reference
    assert "**Never overwrite raw data.** *(overridden in `PROJECT_CONTEXT.md`)*" in core


def test_listed_identifiers_deviation_blocks_and_lazy_continuations(tmp_path):
    context = (
        "# Project\n\n## Overrides\n\nAdopted guides: EXAMPLE_GUIDELINES.md 1.2.3\n\n"
        "- `EX-DATA-001`, `EX-DATA-002`: both relaxed, see EX-STEP-002.\n"
        "- `EX-STEP-001`: custom order, because\n"
        "EX-OLD-009 no longer applies here.\n\n"
        "EX-OLD-007 and EX-OLD-008 are retired in this project.\n\n"
        "```yaml\npipeline_deviations:\n  - rule: EX-QUANT-001\n    reason: x\n```\n\n"
        "## Decisions log\n\nEX-STEP-002\n"
    )
    found, old_format = override_entries(context)
    assert found == {
        "EX-DATA-001",
        "EX-DATA-002",
        "EX-STEP-001",
        "EX-OLD-007",
        "EX-OLD-008",
        "EX-QUANT-001",
    }
    assert old_format == []  # the unindented line continues the item above it
    fenced = (
        "# Project\n\n## Overrides\n\n- `EX-DATA-001`: x.\n"
        "```yaml\nlinters:\n  - rule: EX-LINT-001\n```\n"
        "EX-OLD-005 is retired.\n\n## Decisions log\n\nNone.\n"
    )
    found, _ = override_entries(fenced)
    assert found == {"EX-DATA-001", "EX-OLD-005"}  # not a deviations block; fence ends the item


def test_header_measures_the_whole_file(tmp_path):
    root = write_project(tmp_path)
    assert run(root) == 0
    for path in (root / "guidelines" / "routing").glob("*.md"):
        text = path.read_text(encoding="utf-8")
        stated = int(re.search(r"About (\d+) tokens", text).group(1))
        assert abs(stated - len(text) / 4) <= 10, path.name
