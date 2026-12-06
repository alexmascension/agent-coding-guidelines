r"""Recipe: NCBI taxonomy lineages, lowest common ancestor and LCA collapse of accession maps.

Guideline: ``MICROBIAL_PROFILING_GUIDELINES.md`` §5 (``MPROF-DB-004``): in a protein database, an
accession shared by several taxa is assigned to their lowest common ancestor (LCA) instead of an
arbitrary one of them. Also used to remove the host lineage from count tables (``MPROF-STD-005``,
``recipes/microbial/counts.py``).

Inputs: ``nodes.dmp`` of the NCBI taxonomy dump used to build the databases (``MPROF-DB-001``), and
an accession-to-taxon table **sorted by accession** (e.g. ``prot.accession2taxid`` after ``sort
-k1,1``), so that duplicates are adjacent and the collapse streams in constant memory per
accession.

Command line::

    python -m recipes.microbial.taxonomy --nodes nodes.dmp --input sorted.tsv --output lca.tsv \
        [--accession-column accession.version] [--taxid-column taxid] [--drop-unknown]

The output has the two columns ``accession`` and ``taxid``; a summary (records read, accessions
written, accessions collapsed to an LCA, unknown taxids dropped) is printed. Existing outputs are
not overwritten (``CODING_GUIDELINES.md`` ``CODE-PROV-005``).
"""

import argparse
import csv
import sys
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

ROOT_TAXID = 1


def read_nodes(path: str | Path) -> dict[int, tuple[int, str]]:
    r"""Read ``nodes.dmp`` into ``{taxid: (parent taxid, rank)}``.

    Parameters
    ----------
    path : str | Path
        ``nodes.dmp`` of an NCBI taxonomy dump (fields separated by ``\t|\t``).

    Returns
    -------
    dict[int, tuple[int, str]]
        Parent and rank of every taxon.

    Raises
    ------
    ValueError
        If a line has fewer than three fields or a taxid appears twice.
    """
    nodes: dict[int, tuple[int, str]] = {}
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, start=1):
            fields = [field.strip() for field in line.rstrip("\n").rstrip("|").split("|")]
            if len(fields) < 3:
                raise ValueError(f"{path}:{number}: expected at least 3 fields, got {len(fields)}")
            taxid, parent, rank = int(fields[0]), int(fields[1]), fields[2]
            if taxid in nodes:
                raise ValueError(f"{path}:{number}: taxid {taxid} appears twice")
            nodes[taxid] = (parent, rank)
    return nodes


def lineage(taxid: int, nodes: dict[int, tuple[int, str]]) -> list[int]:
    """Return the lineage of ``taxid`` from the taxon itself up to the root.

    Raises
    ------
    KeyError
        If the taxid (or an ancestor) is not in ``nodes``.
    ValueError
        If the parent links form a cycle.
    """
    path = [taxid]
    seen = {taxid}
    current = taxid
    while current != ROOT_TAXID:
        parent = nodes[current][0]
        if parent == current:  # the root of some dumps points to itself
            break
        if parent in seen:
            raise ValueError(f"cycle in the taxonomy at taxid {parent}")
        path.append(parent)
        seen.add(parent)
        current = parent
    return path


def lca(taxids: Iterable[int], nodes: dict[int, tuple[int, str]]) -> int:
    """Return the lowest common ancestor of ``taxids`` (the taxid itself if only one is given).

    Raises
    ------
    ValueError
        If ``taxids`` is empty.
    KeyError
        If a taxid is not in ``nodes``.
    """
    unique = list(dict.fromkeys(int(t) for t in taxids))
    if not unique:
        raise ValueError("lca() needs at least one taxid")
    first = lineage(unique[0], nodes)
    common = set(first)
    for taxid in unique[1:]:
        common &= set(lineage(taxid, nodes))
    for candidate in first:  # first lineage is ordered from the taxon upwards
        if candidate in common:
            return candidate
    return ROOT_TAXID


def is_descendant(taxid: int, ancestors: Iterable[int], nodes: dict[int, tuple[int, str]]) -> bool:
    """Return True if ``taxid`` is one of ``ancestors`` or lies below one of them."""
    wanted = set(ancestors)
    return any(node in wanted for node in lineage(taxid, nodes))


@dataclass
class CollapseSummary:
    """Counts reported by :func:`collapse_accessions`."""

    records: int = 0
    accessions: int = 0
    collapsed: int = 0
    unknown_dropped: int = 0


def collapse_accessions(
    records: Iterable[tuple[str, int]],
    nodes: dict[int, tuple[int, str]],
    summary: CollapseSummary | None = None,
    drop_unknown: bool = False,
) -> Iterator[tuple[str, int]]:
    """Yield one ``(accession, taxid)`` per accession, the LCA when an accession has several taxa.

    Parameters
    ----------
    records : Iterable[tuple[str, int]]
        Accession and taxid pairs, sorted by accession (duplicates adjacent).
    nodes : dict[int, tuple[int, str]]
        Taxonomy from :func:`read_nodes`.
    summary : CollapseSummary | None
        Filled with counts when given.
    drop_unknown : bool
        Drop taxids absent from ``nodes`` (counted) instead of raising.

    Raises
    ------
    ValueError
        If the input is not sorted (an accession reappears after another one).
    KeyError
        If a taxid is not in ``nodes`` and ``drop_unknown`` is False.
    """
    summary = summary if summary is not None else CollapseSummary()
    current: str | None = None
    taxa: list[int] = []
    finished: set[str] = set()

    def emit() -> Iterator[tuple[str, int]]:
        if current is None or not taxa:
            return
        distinct = set(taxa)
        summary.accessions += 1
        if len(distinct) > 1:
            summary.collapsed += 1
        yield current, lca(distinct, nodes)

    for accession, taxid in records:
        summary.records += 1
        taxid = int(taxid)
        if accession != current:
            yield from emit()
            if current is not None:
                finished.add(current)
            if accession in finished:
                raise ValueError(f"input not sorted by accession: {accession} appears again")
            current, taxa = accession, []
        if taxid not in nodes:
            if not drop_unknown:
                raise KeyError(f"taxid {taxid} of {accession} not in the taxonomy")
            summary.unknown_dropped += 1
            continue
        taxa.append(taxid)
    yield from emit()


def _read_pairs(path: Path, accession_column: str, taxid_column: str) -> Iterator[tuple[str, int]]:
    with open(path, encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        missing = {accession_column, taxid_column} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path}: missing columns {sorted(missing)}")
        for row in reader:
            yield row[accession_column], int(row[taxid_column])


def main(argv: list[str] | None = None) -> int:
    """Run the LCA collapse from the command line."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--nodes", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path, help="TSV sorted by accession")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--accession-column", default="accession.version")
    parser.add_argument("--taxid-column", default="taxid")
    parser.add_argument("--drop-unknown", action="store_true")
    parser.add_argument(
        "--overwrite", action="store_true", help="replace an existing output file"
    )
    args = parser.parse_args(argv)
    if args.output.exists() and not args.overwrite:
        parser.error(f"{args.output} exists; refusing to overwrite (pass --overwrite)")
    nodes = read_nodes(args.nodes)
    summary = CollapseSummary()
    pairs = _read_pairs(args.input, args.accession_column, args.taxid_column)
    tmp = args.output.with_name(args.output.name + ".partial")
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as out:
            out.write("accession\ttaxid\n")
            for accession, taxid in collapse_accessions(pairs, nodes, summary, args.drop_unknown):
                out.write(f"{accession}\t{taxid}\n")
        tmp.replace(args.output)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    print(
        f"records={summary.records} accessions={summary.accessions} "
        f"collapsed_to_lca={summary.collapsed} unknown_dropped={summary.unknown_dropped}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
