"""Recipe: compare a catalogue of transcript models with a reference at separate levels.

Guideline: ``RNASEQ_LONGREAD_GUIDELINES.md`` §8 and §2.

* ``LRRNA-NOV-007``: when comparing with an external catalogue, report locus overlap, shared
  junctions, identical chain and end agreement separately: genomic overlap does not make two models
  the same isoform (SALRR counted any gffcompare class other than ``u`` as overlap [Kouam 2026]).
* ``LRRNA-REF-003``: classify against the primary and a unified annotation and report novelty per
  reference (:func:`compare_by_reference`).
* ``LRRNA-NOV-002``: junctions, TSS and TES have separate tolerances. ``LRRNA-ASM-009``:
  mono-exonic models are kept apart.

Levels of a multi-exonic query, each in its own column (``level`` is the highest one reached):

1. ``locus``: its span overlaps a reference transcript on the same strand;
2. ``junction``: it shares at least one junction (donor and acceptor within
   ``junction_tolerance``) with a reference transcript;
3. ``chain``: it has the same number of junctions as one reference transcript, each within the
   tolerance;
4. ``chain_ends``: ``chain`` with that transcript's TSS within ``tss_tolerance`` and TES within
   ``tes_tolerance`` (strand-aware: the TSS of a minus-strand transcript is its end coordinate).

A mono-exonic query reaches ``mono_overlap`` when its reciprocal overlap with a mono-exonic
reference on the same strand is at least ``mono_overlap``, otherwise at most ``locus``.

Defaults and their source
-------------------------
``JUNCTION_TOLERANCE = 0`` (IsoMatch matches canonical junctions exactly), ``END_TOLERANCE = 50``
nt for TSS and TES and ``MONO_OVERLAP = 0.9`` (IsoMatch defaults) [Zheng 2026a]; CAGE and refTSS
support is read within about 50 nt [Pardo-Palacios 2024b].

Coordinates and limits
----------------------
GTF coordinates (1-based, closed). A junction is ``(end of exon i, start of exon i + 1)`` in
genomic order. Unstranded queries (strand ``.``) are reported as ``unstranded`` and not evaluated.
Pure Python with interval and junction indexes: fit for candidate sets and catalogues of moderate
size; cohort merging and classification belong to IsoMatch (``LRRNA-ASM-006``, ``LRRNA-IQC-001``).
"""

import gzip
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import polars as pl

JUNCTION_TOLERANCE = 0
END_TOLERANCE = 50
MONO_OVERLAP = 0.9
MULTI_LEVELS = ("none", "locus", "junction", "chain", "chain_ends")
MONO_LEVELS = ("none", "locus", "mono_overlap")


@dataclass(frozen=True)
class Transcript:
    """A transcript model: exons sorted by start, 1-based closed coordinates."""

    transcript_id: str
    gene_id: str | None
    chrom: str
    strand: str
    exons: tuple[tuple[int, int], ...]

    @property
    def start(self) -> int:
        """First base of the first exon."""
        return self.exons[0][0]

    @property
    def end(self) -> int:
        """Last base of the last exon."""
        return self.exons[-1][1]

    @property
    def junctions(self) -> tuple[tuple[int, int], ...]:
        """``(end of exon i, start of exon i + 1)`` for consecutive exons."""
        return tuple((a[1], b[0]) for a, b in zip(self.exons, self.exons[1:], strict=False))

    @property
    def tss(self) -> int:
        """Transcription start site (strand-aware)."""
        return self.end if self.strand == "-" else self.start

    @property
    def tes(self) -> int:
        """Transcription end site (strand-aware)."""
        return self.start if self.strand == "-" else self.end


def _attributes(text: str) -> dict[str, str]:
    values = {}
    for item in text.strip().split(";"):
        item = item.strip()
        if not item:
            continue
        key, _, value = item.partition(" ")
        values.setdefault(key, value.strip().strip('"'))
    return values


def read_gtf(source: str | Path | Iterable[str]) -> list[Transcript]:
    """Read the exons of a GTF (path, ``.gz`` path or lines) into transcripts.

    Raises
    ------
    ValueError
        If an exon line lacks ``transcript_id``, a transcript spans several contigs or strands,
        its exons overlap or touch, or coordinates are invalid.
    """
    if isinstance(source, (str, Path)):
        path = Path(source)
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", encoding="utf-8") as handle:
            return read_gtf(list(handle))
    exons: dict[str, list[tuple[int, int]]] = defaultdict(list)
    where: dict[str, tuple[str, str, str | None]] = {}
    for number, line in enumerate(source, start=1):
        if not line.strip() or line.startswith("#"):
            continue
        fields = line.rstrip("\n").split("\t")
        if len(fields) != 9:
            raise ValueError(f"line {number}: expected 9 tab-separated fields, got {len(fields)}")
        if fields[2] != "exon":
            continue
        attrs = _attributes(fields[8])
        tid = attrs.get("transcript_id")
        if not tid:
            raise ValueError(f"line {number}: exon without transcript_id")
        start, end = int(fields[3]), int(fields[4])
        if start < 1 or end < start:
            raise ValueError(f"line {number}: invalid exon coordinates {start}-{end}")
        if fields[6] not in {"+", "-", "."}:
            raise ValueError(f"line {number}: strand must be +, - or .")
        key = (fields[0], fields[6], attrs.get("gene_id"))
        if where.setdefault(tid, key)[:2] != key[:2]:
            raise ValueError(f"transcript {tid!r} spans several contigs or strands")
        exons[tid].append((start, end))
    transcripts = []
    for tid, parts in exons.items():
        parts.sort()
        for (_, a_end), (b_start, _) in zip(parts, parts[1:], strict=False):
            if b_start <= a_end + 1:
                raise ValueError(f"transcript {tid!r}: exons overlap or touch")
        chrom, strand, gene = where[tid]
        transcripts.append(Transcript(tid, gene, chrom, strand, tuple(parts)))
    return transcripts


class _ReferenceIndex:
    """Interval, junction and chain indexes of a reference catalogue."""

    def __init__(self, reference: Sequence[Transcript]):
        ids = [t.transcript_id for t in reference]
        if len(set(ids)) != len(ids):
            raise ValueError("reference: a transcript_id appears more than once")
        self.tx = list(reference)
        spans = defaultdict(list)
        mono = defaultdict(list)
        donors = defaultdict(list)
        chains = defaultdict(lambda: defaultdict(list))
        for i, t in enumerate(self.tx):
            key = (t.chrom, t.strand)
            spans[key].append((t.start, t.end, i))
            if len(t.exons) == 1:
                mono[key].append((t.start, t.end, i))
            for donor, acceptor in t.junctions:
                donors[key].append((donor, acceptor, i))
            if t.junctions:
                chains[key][t.junctions].append(i)
        self.spans = {k: sorted(v) for k, v in spans.items()}
        self.span_starts = {k: [s for s, _, _ in v] for k, v in self.spans.items()}
        self.max_len = {k: max(e - s for s, e, _ in v) for k, v in self.spans.items()}
        self.mono = {k: sorted(v) for k, v in mono.items()}
        self.mono_starts = {k: [s for s, _, _ in v] for k, v in self.mono.items()}
        self.donors = {k: sorted(v) for k, v in donors.items()}
        self.donor_keys = {k: [d for d, _, _ in v] for k, v in self.donors.items()}
        self.chains = chains

    def overlapping(self, key, start: int, end: int, table: str = "spans") -> list[int]:
        rows = (self.spans if table == "spans" else self.mono).get(key, [])
        if not rows:
            return []
        starts = (self.span_starts if table == "spans" else self.mono_starts)[key]
        lo = bisect_left(starts, start - self.max_len[key])
        hi = bisect_right(starts, end)
        return [i for s, e, i in rows[lo:hi] if s <= end and e >= start]

    def junction_hits(self, key, junction: tuple[int, int], tolerance: int) -> set[int]:
        rows = self.donors.get(key, [])
        if not rows:
            return set()
        keys = self.donor_keys[key]
        donor, acceptor = junction
        lo = bisect_left(keys, donor - tolerance)
        hi = bisect_right(keys, donor + tolerance)
        return {i for _, a, i in rows[lo:hi] if abs(a - acceptor) <= tolerance}


def _reciprocal(a: Transcript, b: Transcript) -> float:
    overlap = min(a.end, b.end) - max(a.start, b.start) + 1
    if overlap <= 0:
        return 0.0
    return min(overlap / (a.end - a.start + 1), overlap / (b.end - b.start + 1))


def compare_catalogues(
    query: Sequence[Transcript],
    reference: Sequence[Transcript],
    junction_tolerance: int = JUNCTION_TOLERANCE,
    tss_tolerance: int = END_TOLERANCE,
    tes_tolerance: int = END_TOLERANCE,
    mono_overlap: float = MONO_OVERLAP,
) -> pl.DataFrame:
    """Compare each query transcript with the reference at every level, reported separately.

    Returns
    -------
    pl.DataFrame
        One row per query transcript: ``transcript_id``, ``chrom``, ``strand``, ``n_exons``,
        ``exon_class``; booleans ``locus``, ``junction``, ``chain``, ``tss_agrees``,
        ``tes_agrees`` (null unless ``chain``) and ``mono_overlap`` (null for multi-exonic
        models); ``n_junctions`` and ``n_known_junctions`` (query junctions found in any reference
        transcript); ``level``; ``reference_id`` (the reference transcript behind the level;
        for ``chain``, the one with both ends within tolerance or else the smallest summed end
        distance); ``tss_distance`` and ``tes_distance`` (signed, query minus reference, in
        transcript orientation; null unless ``chain``).

    Raises
    ------
    ValueError
        If tolerances are negative, ``mono_overlap`` is outside (0, 1], or transcript IDs repeat.
    """
    if min(junction_tolerance, tss_tolerance, tes_tolerance) < 0:
        raise ValueError("tolerances must be non-negative")
    if not 0 < mono_overlap <= 1:
        raise ValueError("mono_overlap must be in (0, 1]")
    ids = [t.transcript_id for t in query]
    if len(set(ids)) != len(ids):
        raise ValueError("query: a transcript_id appears more than once")
    index = _ReferenceIndex(reference)
    rows = []
    for q in query:
        row = {
            "transcript_id": q.transcript_id,
            "chrom": q.chrom,
            "strand": q.strand,
            "n_exons": len(q.exons),
            "exon_class": "mono-exonic" if len(q.exons) == 1 else "multi-exonic",
            "locus": None,
            "junction": None,
            "chain": None,
            "tss_agrees": None,
            "tes_agrees": None,
            "mono_overlap": None,
            "n_junctions": len(q.junctions),
            "n_known_junctions": None,
            "level": "unstranded",
            "reference_id": None,
            "tss_distance": None,
            "tes_distance": None,
        }
        if q.strand == ".":
            rows.append(row)
            continue
        key = (q.chrom, q.strand)
        locus_hits = index.overlapping(key, q.start, q.end)
        row["locus"] = bool(locus_hits)
        level, ref = ("locus", locus_hits[0]) if locus_hits else ("none", None)
        if len(q.exons) == 1:
            best = max(
                (
                    (_reciprocal(q, index.tx[i]), i)
                    for i in index.overlapping(key, q.start, q.end, "mono")
                ),
                default=(0.0, None),
            )
            row["mono_overlap"] = best[0] >= mono_overlap
            if row["mono_overlap"]:
                level, ref = "mono_overlap", best[1]
        else:
            hits = [index.junction_hits(key, j, junction_tolerance) for j in q.junctions]
            row["n_known_junctions"] = sum(bool(h) for h in hits)
            shared = Counter(i for h in hits for i in h)
            row["junction"] = bool(shared)
            if shared:
                most = max(shared.values())
                level = "junction"
                ref = min(
                    (i for i, n in shared.items() if n == most),
                    key=lambda i: index.tx[i].transcript_id,
                )
            if junction_tolerance == 0:
                chain_hits = index.chains.get(key, {}).get(q.junctions, [])
            else:
                chain_hits = [
                    i
                    for i in set.intersection(*hits)
                    if len(index.tx[i].junctions) == len(q.junctions)
                    and all(
                        abs(a[0] - b[0]) <= junction_tolerance
                        and abs(a[1] - b[1]) <= junction_tolerance
                        for a, b in zip(q.junctions, index.tx[i].junctions, strict=True)
                    )
                ]
            row["chain"] = bool(chain_hits)
            if chain_hits:
                sign = -1 if q.strand == "-" else 1
                scored = []
                for i in chain_hits:
                    r = index.tx[i]
                    d_tss, d_tes = sign * (q.tss - r.tss), sign * (q.tes - r.tes)
                    agree = abs(d_tss) <= tss_tolerance and abs(d_tes) <= tes_tolerance
                    scored.append(
                        (not agree, abs(d_tss) + abs(d_tes), r.transcript_id, i, d_tss, d_tes)
                    )
                _, _, _, ref, d_tss, d_tes = min(scored)
                row.update(
                    tss_distance=d_tss,
                    tes_distance=d_tes,
                    tss_agrees=abs(d_tss) <= tss_tolerance,
                    tes_agrees=abs(d_tes) <= tes_tolerance,
                )
                level = "chain_ends" if row["tss_agrees"] and row["tes_agrees"] else "chain"
        row["level"] = level
        row["reference_id"] = None if ref is None else index.tx[ref].transcript_id
        rows.append(row)
    schema = {
        "transcript_id": pl.Utf8,
        "chrom": pl.Utf8,
        "strand": pl.Utf8,
        "n_exons": pl.Int64,
        "exon_class": pl.Utf8,
        "locus": pl.Boolean,
        "junction": pl.Boolean,
        "chain": pl.Boolean,
        "tss_agrees": pl.Boolean,
        "tes_agrees": pl.Boolean,
        "mono_overlap": pl.Boolean,
        "n_junctions": pl.Int64,
        "n_known_junctions": pl.Int64,
        "level": pl.Utf8,
        "reference_id": pl.Utf8,
        "tss_distance": pl.Int64,
        "tes_distance": pl.Int64,
    }
    return pl.DataFrame(rows, schema=schema)


def summarize_levels(comparison: pl.DataFrame) -> pl.DataFrame:
    """Count transcripts per exon class and highest level, with the fraction of the class.

    Every level of the class appears, with 0 when no transcript reached it; ``unstranded``
    appears only when present.
    """
    levels = {"multi-exonic": MULTI_LEVELS, "mono-exonic": MONO_LEVELS}
    grid = pl.DataFrame(
        [(c, lvl, k) for c, lv in levels.items() for k, lvl in enumerate(lv)],
        schema={"exon_class": pl.Utf8, "level": pl.Utf8, "_order": pl.Int64},
        orient="row",
    )
    counts = comparison.group_by("exon_class", "level").agg(pl.len().alias("n"))
    extra = counts.filter(pl.col("level") == "unstranded").select(
        "exon_class", "level", pl.lit(99, dtype=pl.Int64).alias("_order")
    )
    return (
        pl.concat([grid, extra])
        .join(counts, on=["exon_class", "level"], how="left")
        .with_columns(pl.col("n").fill_null(0).cast(pl.Int64))
        .with_columns(
            (pl.col("n") / pl.col("n").sum().over("exon_class")).fill_nan(None).alias("fraction")
        )
        .sort("exon_class", "_order", descending=[True, False])
        .drop("_order")
    )


def compare_by_reference(
    query: Sequence[Transcript],
    references: Mapping[str, Sequence[Transcript]],
    **tolerances,
) -> tuple[pl.DataFrame, pl.DataFrame]:
    """Highest level of each query transcript against several references (e.g. primary, unified).

    Returns
    -------
    tuple[pl.DataFrame, pl.DataFrame]
        Wide table (``transcript_id``, ``exon_class`` and one ``level_<reference>`` column per
        reference) and long summary (``reference`` plus the columns of :func:`summarize_levels`).
    """
    if not references:
        raise ValueError("give at least one reference")
    wide = None
    summaries = []
    for name, reference in references.items():
        result = compare_catalogues(query, reference, **tolerances)
        summaries.append(
            summarize_levels(result).select(pl.lit(name).alias("reference"), pl.all())
        )
        part = result.select("transcript_id", "exon_class", pl.col("level").alias(f"level_{name}"))
        wide = part if wide is None else wide.join(part, on=["transcript_id", "exon_class"])
    return wide, pl.concat(summaries)
