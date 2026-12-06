"""Fetch one rule by ID or one section by guide and number without reading whole guides.

Run from the repository root (or an adopting project with ``--guides``)::

    python tools/lookup_rule.py SC-QC-017
    python tools/lookup_rule.py SCRNASEQ 4
    python tools/lookup_rule.py CODING_GUIDELINES.md 13

Prints the file path, exact 1-based line range and the full text of the matching rule or section,
so agents can inspect one item directly without grepping ``CHANGELOG.md`` or reading an 80 KB file.
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.build_core import parse_guide  # noqa: E402

RULE_ID = re.compile(r"^[A-Z]+-[A-Z]+-\d{3}$")


def resolve_guide(token: str, guides_dir: Path) -> Path | None:
    """Resolve a guide name or short stem (e.g. ``SCRNASEQ``) to a ``*_GUIDELINES.md`` file."""
    candidates = [
        guides_dir / token,
        guides_dir / f"{token}.md",
        guides_dir / f"{token.upper()}_GUIDELINES.md",
    ]
    for path in candidates:
        if path.is_file():
            return path
    return None


def lookup_rule(rule_id: str, guides_dir: Path) -> str | None:
    """Return formatted location and text of ``rule_id``, or None if not found."""
    for path in sorted(guides_dir.glob("*_GUIDELINES.md")):
        guide, _ = parse_guide(path.name, path.read_text(encoding="utf-8"))
        for section in guide.sections:
            for rule in section.rules:
                if rule.rule_id == rule_id:
                    end_line = rule.start_line + len(rule.lines) - 1
                    header = (
                        f"# {path.as_posix()} §{section.number} ({section.title}) "
                        f"[L{rule.start_line}-L{end_line}]\n\n"
                    )
                    return header + "\n".join(rule.lines) + "\n"
    return None


def lookup_section(guide_token: str, section_number: str, guides_dir: Path) -> str | None:
    """Return formatted location and text of section ``section_number`` of ``guide_token``."""
    path = resolve_guide(guide_token, guides_dir)
    if path is None:
        return None
    guide, _ = parse_guide(path.name, path.read_text(encoding="utf-8"))
    for section in guide.sections:
        if section.number == section_number.lstrip("§"):
            header = f"# {path.as_posix()} [L{section.start_line}-L{section.end_line}]\n\n"
            return header + "\n".join(section.lines) + "\n"
    return None


def main(argv: list[str] | None = None) -> int:
    """Parse arguments and print the requested rule or section."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target", help="rule ID (e.g. SC-QC-017) or guide name (e.g. SCRNASEQ)")
    parser.add_argument("section", nargs="?", help="section number when target is a guide name")
    parser.add_argument("--guides", type=Path, default=Path("guidelines"))
    args = parser.parse_args(argv)

    if args.section is None and RULE_ID.match(args.target):
        out = lookup_rule(args.target, args.guides)
    elif args.section is not None:
        out = lookup_section(args.target, args.section, args.guides)
    else:
        print(
            "lookup_rule: pass a rule ID (e.g. SC-QC-017) or '<GUIDE> <section>', "
            f"got {args.target!r}",
            file=sys.stderr,
        )
        return 2
    if out is None:
        missing = f"{args.target} {args.section or ''}".strip()
        print(f"lookup_rule: not found: {missing}", file=sys.stderr)
        return 1
    sys.stdout.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
