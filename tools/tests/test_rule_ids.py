"""Tests of the registry summary of ``tools/rule_ids.py``."""

from tools.rule_ids import summary_of


def test_summary_is_the_headline():
    line = "* `SC-DATA-002` **Do not use `adata.raw`.**"
    assert summary_of(line) == "Do not use adata.raw."


def test_headline_wrapped_over_two_lines():
    line = "* `SC-QUANT-003` **Record STAR version and annotation"
    assert (
        summary_of(line, ("  release.** More text.",))
        == "Record STAR version and annotation release."
    )


def test_rule_without_headline_keeps_first_80_characters():
    line = "* `SC-X-001` " + "a" * 100
    assert summary_of(line) == "a" * 80


def test_long_headline_is_cut():
    line = "* `SC-X-001` **" + "b" * 200 + "**"
    summary = summary_of(line)
    assert len(summary) == 160 and summary.endswith("…")


def test_subtopics_cover_deposits_and_licensing_and_do_not_stick(tmp_path):
    from tools.rule_ids import rule_lines

    guide = tmp_path / "CODING_GUIDELINES.md"
    guide.write_text(
        "## 13. Data\n"
        "### Downloads from public archives\n"
        "* Rule A\n"
        "### Deposits to public archives\n"
        "* Rule B\n"
        "### Other subsection\n"
        "* Rule C\n"
        "## 18. Dependencies\n"
        "### Licensing\n"
        "* Rule D\n",
        encoding="utf-8",
    )
    topics = [topic for _, topic, _ in rule_lines(guide)]
    assert topics == ["DL", "DEPO", "PROV", "LIC"]
