"""Tests of the BibTeX checks of ``tools/check_guides.py``."""

from tools.check_guides import bib_problems, routing_problems

BIB = (
    "@article{Smith_2020, title={A}, author={Smith, Ann and Lee, Bo}, year={2020}, month=sep, "
    "DOI={10.1/ABC} }\n"
    "@article{Jones_1986, title={B}, author={{Some Consortium} and Jones, Cy}, year={1986}, "
    "month={Oct}, DOI={10.1016/0197-2456(86)90046-2} }\n"
)
MD = (
    "- **[Smith 2020]** Smith & Lee (2020). A. *J*. [doi:10.1/abc](https://doi.org/10.1/abc)  \n"
    "  Note.\n"
    "- **[Jones 1986]** Jones (1986). B. *J*. "
    "[doi:10.1016/0197-2456(86)90046-2](https://doi.org/10.1016/0197-2456(86)90046-2)  \n"
)


def test_consistent_files_have_no_problems():
    assert bib_problems("X", BIB, MD) == []


def test_reports_key_used_twice():
    bib = BIB.replace("Jones_1986", "Smith_2020")
    assert bib_problems("X", bib, MD) == ["X.bib: key Smith_2020 used more than once"]


def test_reports_doi_listed_in_markdown_only():
    md = MD + "- **[New 2021]** New (2021). C. *J*. [doi:10.2/new](https://doi.org/10.2/new)  \n"
    assert bib_problems("X", BIB, md) == ["X.md: DOI 10.2/new has no entry in X.bib"]


def test_reports_doi_listed_in_bibtex_only():
    md = MD.split("- **[Jones")[0]
    assert bib_problems("X", BIB, md) == [
        "X.bib: DOI 10.1016/0197-2456(86)90046-2 has no entry in X.md"
    ]


def test_reports_doi_in_two_bibtex_entries():
    bib = (
        BIB
        + "@article{Smith_2020b, title={A}, author={Smith, Ann}, year={2020}, DOI={10.1/abc} }\n"
    )
    assert bib_problems("X", bib, MD) == ["X.bib: DOI 10.1/abc in more than one entry"]


def test_reports_empty_author_left_by_group_author():
    bib = BIB.replace("author={Smith", "author={ and Smith")
    assert bib_problems("X", bib, MD) == ["X.bib:1: empty author name"]


def test_reports_month_that_is_not_a_macro():
    bib = BIB.replace("month=sep", "month=Sept")
    assert bib_problems("X", bib, MD) == ["X.bib:1: month=Sept is not a BibTeX month macro"]


ROUTED_GUIDE = """## 1. Data

*Read when:* you load data.

* `SC-DATA-001` **Store counts in a layer**: raw counts in
  `layers["counts"]`.
  * *Why:* named layers make the content explicit.
* `SC-DATA-002` **Keep the raw counts
  unchanged.**
"""


def test_routed_guide_without_problems():
    assert routing_problems("X.md", ROUTED_GUIDE) == []


def test_reports_section_without_read_when():
    guide = ROUTED_GUIDE.replace("*Read when:* you load data.", "Text.")
    assert routing_problems("X.md", guide) == ["X.md:1: section without a '*Read when:*' line"]


def test_reports_rule_without_headline():
    guide = ROUTED_GUIDE.replace("**Store counts in a layer**", "Store counts in a layer")
    assert routing_problems("X.md", guide) == [
        "X.md:5: SC-DATA-001 does not open with a bold headline"
    ]


def test_reports_long_headline():
    guide = ROUTED_GUIDE.replace("Store counts in a layer", " ".join(["word"] * 26))
    assert routing_problems("X.md", guide) == ["X.md:5: SC-DATA-001 headline longer than 25 words"]


def test_ignores_code_blocks():
    guide = ROUTED_GUIDE + "\n```\n## 2. Not a section\n* `SC-DATA-003` not a rule\n```\n"
    assert routing_problems("X.md", guide) == []


def test_link_and_rule_id_problems(tmp_path):
    from tools.check_guides import link_problems, rule_id_problems

    (tmp_path / "ok.md").write_text("# OK\n", encoding="utf-8")
    doc = tmp_path / "doc.md"
    doc.write_text(
        "[good](ok.md) [missing](nope.md) [web](https://example.com)\n"
        "```\n[ignored](missing_in_fence.md)\n```\n",
        encoding="utf-8",
    )
    assert link_problems(doc, root=tmp_path) == ["doc.md:1: broken link nope.md"]
    statuses = {"SC-QC-001": "active", "SC-QC-099": "retired"}
    text = "See `SC-QC-001`, `SC-QC-099`, `SC-QC-777`.\n```\n`SC-QC-099`\n```\n"
    assert rule_id_problems("X.md", text, statuses) == [
        "X.md:1: retired rule ID SC-QC-099 cited",
        "X.md:1: unknown rule ID SC-QC-777",
    ]
