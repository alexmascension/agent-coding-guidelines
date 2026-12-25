r"""Check guides: citations, cross-references, links, rule IDs, recipes, versions and BibTeX.

Run from the repository root: ``python tools/check_guides.py``. Exits with status 1 and a list of
problems if any check fails. Used in CI.

Checks
------
* Every ``[Author Year]`` key in a guide (including ``CODING_GUIDELINES.md``) is a bold key of
  ``OMICS_REFERENCES.md``; every ``[Author Year†]`` key, and every key in
  ``STATISTICS_GUIDELINES.md``, is a bold key of ``STATISTICS_REFERENCES.md``.
* Every ```X_GUIDELINES.md` §N`` reference points to an existing section of an existing guide.
* Guides (``guidelines/*_GUIDELINES.md``), site profiles (``guidelines/hpc_sites/*.md``) and the
  glossary (``guidelines/GLOSSARY.md``) are checked for citations, cross-references, rule IDs and
  recipe paths; reference files are in ``references/``.
* Every relative Markdown link ``[text](path)`` in the guides and top-level docs resolves on disk.
* Every inline rule identifier (``PREFIX-TOPIC-NNN``) cited in guides and docs is ``active`` in
  ``RULE_IDS.tsv``.
* Every ``recipes/...`` path (file or directory) cited in a guide exists.
* Every guide, and the glossary, declares ``Version MAJOR.MINOR.PATCH`` in its header.
* Every ``references/*_REFERENCES.bib`` has unique keys, no empty author names (Crossref exports a
  group author as an empty name) and months written as BibTeX macros (``sep``, not ``Sept``); it
  holds the same DOIs as its Markdown list, one entry per DOI on each side.
* Every ``guidelines/*_GUIDELINES.md`` follows the routing format: every numbered section opens
  with a ``*Read when:*`` line, and every rule opens with a bold headline of at most
  ``HEADLINE_WORDS`` words.
"""

import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEY = re.compile(r"[A-ZÀ-Ž][\w'’\-À-ž &]+ \d{4}[a-z]?†?")
GROUP = re.compile(r"\[([^\]\[]*?\d{4}[a-z]?†?[^\]\[]*?)\]")
XREF = re.compile(r"`(\w+_GUIDELINES\.md)` §(\d+(?:\.\d+)*)")
HEADING = re.compile(r"^#{2,4} (\d+(?:\.\d+)*)\.? ", re.M)
RECIPE = re.compile(r"`(recipes/[\w/.\-]+(?:\.(?:py|R|sh|slurm|env|tsv|md)|/))`")
VERSION = re.compile(r"Version \d+\.\d+\.\d+")
BOLD_KEY = re.compile(r"^- \*\*\[([^\]]+)\]\*\*", re.M)
BIB_KEY = re.compile(r"^@\w+\{([^,\s]+),", re.M)
BIB_DOI = re.compile(r"\bDOI=\{([^}]+)\}", re.I)
MD_DOI = re.compile(r"^- \*\*\[[^\]]+\]\*\*.*?\[doi:([^\]]+)\]", re.M)
EMPTY_AUTHOR = re.compile(r"\bauthor=\{\s*and\s|\sand\s+and\s|\sand\s*\}")
BIB_MONTH = re.compile(r"\bmonth=([A-Za-z]+)\b")
RULE = re.compile(r"^(?:\* |\d+\. )`([A-Z]+-[A-Z]+-\d{3})` ?(.*)$")
RULE_ID = re.compile(r"`([A-Z]+-[A-Z]+-\d{3})`")
MD_LINK = re.compile(r"\[[^\]]*\]\((<[^>]+>|[^)\s]+)\)")
NUMBERED = re.compile(r"^## \d+\. ")
HEADLINE = re.compile(r"\*\*(.+?)\*\*", re.S)
HEADLINE_WORDS = 25
MONTH_MACROS = {"jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"}


def bold_keys(path: Path) -> set[str]:
    """Return the bold keys defined in a references file."""
    return set(BOLD_KEY.findall(path.read_text(encoding="utf-8"))) if path.exists() else set()


def registry_statuses(path: Path) -> dict[str, str]:
    """Return ``rule_id -> status`` from ``RULE_IDS.tsv``."""
    if not path.exists():
        return {}
    statuses: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines()[1:]:
        parts = line.split("\t", 3)
        if len(parts) >= 2:
            statuses[parts[0]] = parts[1]
    return statuses


def repeated(items: list[str]) -> list[str]:
    """Return the items that occur more than once, each once, in order of first repetition."""
    seen, found = set(), []
    for item in items:
        if item in seen and item not in found:
            found.append(item)
        seen.add(item)
    return found


def link_problems(path: Path, root: Path = ROOT) -> list[str]:
    """Return broken relative Markdown links in ``path`` (skipping code fences and web URLs)."""
    problems: list[str] = []
    rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else path.name
    in_code = False
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if line.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
            continue
        if in_code:
            continue
        for match in MD_LINK.finditer(line):
            raw = match.group(1)
            target = raw[1:-1] if raw.startswith("<") else raw
            if (
                re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target)
                or target.startswith("#")
                or "{" in target
                or "<" in target
            ):
                continue
            file_part = urllib.parse.unquote(target.split("#", 1)[0])
            if not file_part:
                continue
            resolved = (path.parent / file_part).resolve()
            if not resolved.exists():
                problems.append(f"{rel}:{number}: broken link {target}")
    return problems


def rule_id_problems(name: str, text: str, statuses: dict[str, str]) -> list[str]:
    """Return inline rule IDs in ``text`` that are absent from or retired in ``RULE_IDS.tsv``."""
    if not statuses:
        return []
    problems: list[str] = []
    in_code = False
    for number, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith(("```", "~~~")):
            in_code = not in_code
            continue
        if in_code:
            continue
        for rule_id in RULE_ID.findall(line):
            status = statuses.get(rule_id)
            if status is None:
                problems.append(f"{name}:{number}: unknown rule ID {rule_id}")
            elif status == "retired":
                problems.append(f"{name}:{number}: retired rule ID {rule_id} cited")
    return problems


def routing_problems(name: str, text: str) -> list[str]:
    """Return sections without a *Read when* line and rules without a short bold headline."""
    problems = []
    lines = text.split("\n")
    in_code = False
    for number, line in enumerate(lines):
        if line.startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        if NUMBERED.match(line):
            following = next((x for x in lines[number + 1 :] if x.strip()), "")
            if not following.startswith("*Read when:* "):
                problems.append(f"{name}:{number + 1}: section without a '*Read when:*' line")
        rule = RULE.match(line)
        if not rule:
            continue
        body = [rule.group(2)]
        for nxt in lines[number + 1 :]:
            if not nxt.startswith("  ") or nxt.lstrip().startswith("* "):
                break
            body.append(nxt.strip())
        joined = " ".join(body)
        headline = HEADLINE.match(joined)
        if not headline:
            problems.append(
                f"{name}:{number + 1}: {rule.group(1)} does not open with a bold headline"
            )
        elif len(headline.group(1).split()) > HEADLINE_WORDS:
            problems.append(
                f"{name}:{number + 1}: {rule.group(1)} headline longer than {HEADLINE_WORDS} words"
            )
    return problems


def bib_problems(name: str, bib: str, md: str) -> list[str]:
    """Return the problems of a BibTeX file and of its agreement with its Markdown list."""
    keys = BIB_KEY.findall(bib)
    problems = [f"{name}.bib: key {key} used more than once" for key in repeated(keys)]
    bib_dois = [doi.lower() for doi in BIB_DOI.findall(bib)]
    md_dois = [doi.lower() for doi in MD_DOI.findall(md)]
    problems += [f"{name}.bib: DOI {doi} in more than one entry" for doi in repeated(bib_dois)]
    problems += [f"{name}.md: DOI {doi} in more than one entry" for doi in repeated(md_dois)]
    for doi in sorted(set(md_dois) - set(bib_dois)):
        problems.append(f"{name}.md: DOI {doi} has no entry in {name}.bib")
    for doi in sorted(set(bib_dois) - set(md_dois)):
        problems.append(f"{name}.bib: DOI {doi} has no entry in {name}.md")
    for number, line in enumerate(bib.splitlines(), start=1):
        if EMPTY_AUTHOR.search(line):
            problems.append(f"{name}.bib:{number}: empty author name")
        for month in BIB_MONTH.findall(line):
            if month.lower() not in MONTH_MACROS:
                problems.append(f"{name}.bib:{number}: month={month} is not a BibTeX month macro")
    return problems


def main() -> int:
    """Run all checks and print the problems found."""
    guides = sorted((ROOT / "guidelines").glob("*_GUIDELINES.md"))
    site_profiles = sorted((ROOT / "guidelines" / "hpc_sites").glob("*.md"))
    companions = [p for p in [ROOT / "guidelines" / "GLOSSARY.md"] if p.exists()]
    omics_keys = bold_keys(ROOT / "references" / "OMICS_REFERENCES.md")
    stats_keys = bold_keys(ROOT / "references" / "STATISTICS_REFERENCES.md")
    statuses = registry_statuses(ROOT / "RULE_IDS.tsv")
    headings = {g.name: set(HEADING.findall(g.read_text(encoding="utf-8"))) for g in guides}
    problems = []
    for guide in [*guides, *site_profiles, *companions]:
        text = guide.read_text(encoding="utf-8")
        if (guide in guides or guide in companions) and not VERSION.search(text[:500]):
            problems.append(f"{guide.name}: no version in header")
        for group in GROUP.findall(text):
            for key in (k.strip() for k in group.split(";")):
                if not KEY.fullmatch(key):
                    continue
                if key.endswith("†") or guide.name == "STATISTICS_GUIDELINES.md":
                    if key.rstrip("†") not in stats_keys:
                        problems.append(f"{guide.name}: [{key}] not in STATISTICS_REFERENCES.md")
                elif key not in omics_keys:
                    problems.append(f"{guide.name}: [{key}] not in OMICS_REFERENCES.md")
        for target, section in XREF.findall(text):
            if target not in headings:
                problems.append(f"{guide.name}: reference to missing guide {target}")
            elif section not in headings[target]:
                problems.append(f"{guide.name}: {target} §{section} does not exist")
        for path in RECIPE.findall(text):
            if not (ROOT / path).exists():
                problems.append(f"{guide.name}: recipe {path} does not exist")
        problems += link_problems(guide)
        problems += rule_id_problems(guide.name, text, statuses)
        if guide in guides:
            problems += routing_problems(guide.name, text)
    top_docs = ("README.md", "CODE_MAP.md", "recipes/README.md", "AGENTS.md", "PROJECT_CONTEXT.md")
    for doc_name in top_docs:
        doc = ROOT / doc_name
        if doc.exists():
            problems += link_problems(doc)
            problems += rule_id_problems(doc_name, doc.read_text(encoding="utf-8"), statuses)
    for bib_path in sorted((ROOT / "references").glob("*_REFERENCES.bib")):
        md_path = bib_path.with_suffix(".md")
        md = md_path.read_text(encoding="utf-8") if md_path.exists() else ""
        problems += bib_problems(bib_path.stem, bib_path.read_text(encoding="utf-8"), md)
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
