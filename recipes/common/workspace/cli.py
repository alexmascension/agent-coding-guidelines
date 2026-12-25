"""Command line of :mod:`recipes.common.workspace`."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

from .core import (
    DEFAULT_MAX_CELL_LINES,
    DEFAULT_MAX_OPEN_DAYS,
    Finding,
    WorkspaceError,
    _rel,
    _today,
    find_root,
)
from .data import RAW_DIR, bundle_run, verify_raw
from .notebooks import (
    check_notebooks,
    update_index,
)
from .project import check_project
from .research import (
    REPRODUCIBILITY,
    VERDICTS,
    check_exploration,
    decision_entry,
    init_exploration,
)
from .runs import (
    execute,
    mark_key,
    new_run,
    run_status,
    seal,
    supersede,
)
from .session import DEFAULT_STALE_DAYS, session_report

DESCRIPTION = "Exploration, notebook and run workflow of an analysis project."


def _report(findings: list[Finding], strict: bool) -> int:
    for finding in findings:
        print(finding)
    errors = [f for f in findings if f.level == "ERROR" or strict]
    if not findings:
        print("OK")
    return 1 if errors else 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="workspace", description=DESCRIPTION)
    parser.add_argument(
        "--root", type=Path, default=None, help="project root (default: found from here)"
    )
    groups = parser.add_subparsers(dest="group", required=True)

    research = groups.add_parser("research", help="exploratory work in _research/ and _sandbox/")
    rcmd = research.add_subparsers(dest="command", required=True)
    for name, text in (("init", "create _research/YYYYMMDD_<topic>/notes.md"),
                       ("init-env", "create _sandbox/YYYYMMDD_<name>/notes.md")):  # fmt: skip
        sub = rcmd.add_parser(name, help=text)
        sub.add_argument("topic")
        sub.add_argument("--date")
    check = rcmd.add_parser(
        "check", help="check that the maintained analysis ignores exploratory work"
    )
    check.add_argument("--strict", action="store_true")
    decision = rcmd.add_parser("decision", help="print a decisions-log entry (CODE-PROJ-009)")
    decision.add_argument("--date")
    decision.add_argument("--title", required=True)
    decision.add_argument("--question", required=True)
    decision.add_argument("--verdict", choices=VERDICTS, required=True)
    decision.add_argument("--reason", default="")
    decision.add_argument("--folder", default="")
    decision.add_argument("--inputs", default="")
    decision.add_argument("--procedure", default="")
    decision.add_argument("--outcome", default="")
    decision.add_argument("--after-seeing-data", choices=("yes", "no"))
    decision.add_argument("--reproducibility", choices=REPRODUCIBILITY, default="")
    decision.add_argument("--commit", default="")
    decision.add_argument("--promoted-path", default="")

    notebooks = groups.add_parser("notebooks", help="maintained notebooks in src/notebooks/")
    ncmd = notebooks.add_subparsers(dest="command", required=True)
    ncheck = ncmd.add_parser(
        "check", help="names, outputs, parameters cell, anti-patterns, README route"
    )
    ncheck.add_argument("--max-cell-lines", type=int, default=DEFAULT_MAX_CELL_LINES)
    ncheck.add_argument("--allow-two-digit", action="store_true", help="accept legacy 01_ names")
    ncheck.add_argument("--strict", action="store_true")
    nindex = ncmd.add_parser("index", help="check or rewrite the README notebook route")
    nindex.add_argument("--write", action="store_true")

    runs = groups.add_parser("runs", help="run directories, RUNS.tsv and sealing")
    ucmd = runs.add_subparsers(dest="command", required=True)
    new = ucmd.add_parser("new", help="create results/YYYYMMDD_<descriptor>/ and its open row")
    new.add_argument("descriptor")
    new.add_argument("--date")
    run = ucmd.add_parser(
        "execute", help="run notebooks with papermill into a run and export HTML"
    )
    run.add_argument("notebooks", nargs="+")
    run.add_argument("--run", required=True)
    run.add_argument(
        "-p", "--parameter", nargs=2, action="append", default=[], metavar=("NAME", "VALUE")
    )
    run.add_argument("--overwrite", action="store_true")
    run.add_argument(
        "--yes-heavy", action="store_true", help="the user approved running heavy notebooks"
    )
    run.add_argument("--kernel")
    sealp = ucmd.add_parser("seal", help="seal a run: check HTML, make read-only, update RUNS.tsv")
    sealp.add_argument("run_id")
    sealp.add_argument("--reason", required=True)
    sealp.add_argument("--link", default="")
    sealp.add_argument("--tag", action="append", default=[])
    sealp.add_argument("--key", action="store_true", help="milestone run: never deleted")
    sealp.add_argument("--promote", action="store_true", help="with --key, copy to ARCHIVE")
    keyp = ucmd.add_parser(
        "key", help="mark a sealed run as a milestone; its files stay as they are"
    )
    keyp.add_argument("run_id")
    keyp.add_argument("--reason", default="")
    keyp.add_argument("--promote", action="store_true", help="copy it to ARCHIVE")
    sup = ucmd.add_parser(
        "supersede", help="move a run to results/_superseded/ with DO_NOT_USE.md"
    )
    sup.add_argument("run_id")
    replacement = sup.add_mutually_exclusive_group(required=True)
    replacement.add_argument("--by", help="the active run that replaces it")
    replacement.add_argument(
        "--no-replacement", action="store_true", help="withdraw it without a successor"
    )
    sup.add_argument("--reason", required=True)
    stat_ = ucmd.add_parser("status", help="check RUNS.tsv, sealed runs and cited runs")
    stat_.add_argument("--registry-only", action="store_true", help="for CI: no results/ needed")
    stat_.add_argument("--max-open-days", type=int, default=DEFAULT_MAX_OPEN_DAYS)
    stat_.add_argument("--strict", action="store_true")
    bundle = ucmd.add_parser("bundle", help="write deposits/<run>/MANIFEST.tsv for a sealed run")
    bundle.add_argument("run_id")
    bundle.add_argument(
        "--out", type=Path, help="manifest path (default deposits/<run>/MANIFEST.tsv)"
    )
    bundle.add_argument(
        "--with-source", action="store_true", help="include the code patches of source/"
    )

    data = groups.add_parser("data", help="raw inputs of record")
    dcmd = data.add_subparsers(dest="command", required=True)
    verify = dcmd.add_parser("verify", help="check the copy of record against its manifest")
    verify.add_argument(
        "--dir", default=RAW_DIR, help="copy of record (archive/data/raw on a cluster)"
    )
    verify.add_argument(
        "--manifest", type=Path, help="sha256sum manifest (default from PROJECT_CONTEXT.md)"
    )
    verify.add_argument(
        "--write", action="store_true", help="record files not in the manifest yet"
    )
    verify.add_argument("--strict", action="store_true")

    project = groups.add_parser("project", help="documentation, PROJECT_CONTEXT.md and hygiene")
    pcmd = project.add_subparsers(dest="command", required=True)
    pcheck = pcmd.add_parser(
        "check", help="documents, sections, guide versions, ignores, lockfile, paths, deviations"
    )
    pcheck.add_argument(
        "--online", action="store_true", help="evaluate pipeline return conditions on GitHub"
    )
    pcheck.add_argument("--strict", action="store_true")

    session = groups.add_parser("session", help="live state next to the handoffs (start and end)")
    session.add_argument("--stale-days", type=int, default=DEFAULT_STALE_DAYS)
    return parser


def _yaml_scalar(value: str) -> object:
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line; return the exit status."""
    args = _parser().parse_args(argv)
    root = args.root.resolve() if args.root else find_root()
    try:
        if args.group == "research":
            if args.command in ("init", "init-env"):
                folder = init_exploration(
                    root, args.topic, date=args.date, env=args.command == "init-env"
                )
                print(_rel(root, folder))
                return 0
            if args.command == "check":
                return _report(check_exploration(root), args.strict)
            seen = None if args.after_seeing_data is None else args.after_seeing_data == "yes"
            print(
                decision_entry(
                    date=args.date or _today().isoformat(),
                    title=args.title,
                    question=args.question,
                    verdict=args.verdict,
                    folder=args.folder,
                    reason=args.reason,
                    inputs=args.inputs,
                    procedure=args.procedure,
                    outcome=args.outcome,
                    after_seeing_data=seen,
                    reproducibility=args.reproducibility,
                    commit=args.commit,
                    promoted_path=args.promoted_path,
                ),
                end="",
            )
            return 0
        if args.group == "notebooks":
            if args.command == "check":
                findings = check_notebooks(
                    root, max_cell_lines=args.max_cell_lines, allow_two_digit=args.allow_two_digit
                )
                return _report(findings, args.strict)
            return _report(update_index(root, write=args.write), False)
        if args.group == "data":
            manifest = args.manifest.resolve() if args.manifest else None
            return _report(
                verify_raw(root, directory=args.dir, manifest=manifest, write=args.write),
                args.strict,
            )
        if args.group == "runs" and args.command == "bundle":
            out = args.out.resolve() if args.out else None
            target, findings = bundle_run(root, args.run_id, out=out, with_source=args.with_source)
            print(_rel(root, target))
            for finding in findings:
                print(finding)
            return 0
        if args.group == "project":
            return _report(check_project(root, online=args.online), args.strict)
        if args.group == "session":
            print("\n".join(session_report(root, stale_days=args.stale_days)))
            return 0
        if args.command == "new":
            print(new_run(root, args.descriptor, date=args.date))
            return 0
        if args.command == "execute":
            parameters = {name: _yaml_scalar(value) for name, value in args.parameter}
            for html in execute(
                root,
                args.notebooks,
                args.run,
                parameters=parameters,
                overwrite=args.overwrite,
                allow_heavy=args.yes_heavy,
                kernel=args.kernel,
            ):
                print(_rel(root, html))
            return 0
        if args.command == "seal":
            for message in seal(
                root,
                args.run_id,
                reason=args.reason,
                link=args.link,
                tags=args.tag,
                key=args.key,
                promote=args.promote,
            ):
                print(message)
            return 0
        if args.command == "key":
            for message in mark_key(root, args.run_id, reason=args.reason, promote=args.promote):
                print(message)
            return 0
        if args.command == "supersede":
            print(_rel(root, supersede(root, args.run_id, by=args.by, reason=args.reason)))
            return 0
        return _report(
            run_status(root, registry_only=args.registry_only, max_open_days=args.max_open_days),
            args.strict,
        )
    except (WorkspaceError, FileExistsError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as exc:
        print(
            f"ERROR: command failed ({exc.returncode}): {' '.join(map(str, exc.cmd))}",
            file=sys.stderr,
        )
        return 2
