"""Recipe: in silico positive and negative controls with InSilicoSeq.

Guideline: ``MICROBIAL_PROFILING_GUIDELINES.md`` §3 (``MPROF-CTRL-003``, ``MPROF-CTRL-004``) and
§6, *Calibration on synthetic references*. ``calibration.dilution_design`` says how many reads of
each taxon and of the host each synthetic library holds; this module turns one library of that
design into InSilicoSeq inputs, runs it, spikes the result into real host reads when asked, and
reads back from the FASTQ what was actually simulated.

* :func:`record_readcounts`: the reads of each taxon split over its source records (transcripts:
  rRNA operons, coding sequences), optionally with a fixed rRNA share per taxon; the host rows
  (``taxid`` -1) go to host transcripts, or are left for :func:`spike_into_host`. Counts are in
  read pairs (fragments) for paired-end libraries.
* :func:`write_readcount_file` and :func:`iss_generate_command`: the ``--readcount_file`` and the
  ``iss generate`` command; :func:`iss_model_command` builds an error model from a BAM of the
  study's own reads (``MPROF-CTRL-003`` item 1).
* :func:`run_tool`: runs a command after checking the executable, logs it with the tool version and
  raises with the tail of stderr on failure (``CODE-EXT-001`` to ``CODE-EXT-004``).
* :func:`spike_into_host`: draws host read pairs from the study's host reads (``MPROF-CTRL-003``
  item 2) and writes them with the simulated pairs, keeping mates in step.
* :func:`simulated_truth`: reads per taxon recovered from the read names of the FASTQ, to compare
  with the design: the truth table of the scoring is what was simulated, not what was asked for.

Host-only libraries (fraction 0 of the design, or the host transcripts alone) are the negative
control of ``MPROF-CTRL-004``: every taxon reported on them is a false positive.

InSilicoSeq 2.0.1 (checked 2026-12-04): ``--readcount_file`` takes ``record<TAB>reads`` and counts
both mates of a pair, so a record with 100 reads gives 50 pairs; read names are
``<record>_<i>_<j>/1`` and ``/2``; the built-in ``HiSeq`` model writes 126-base reads; a run leaves
a ``<output>.iss.tmp.*.vcf`` next to the output. Re-check at a new release.
"""

import gzip
import logging
import re
import shutil
import subprocess
from collections.abc import Iterator
from pathlib import Path

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

HOST_TAXID = -1
READ_NAME = re.compile(r"^(?P<record>.+)_\d+_\d+(?:/[12])?$")
STDERR_TAIL = 20


def record_readcounts(
    library: pd.DataFrame,
    sources: pd.DataFrame,
    rrna_share: float | None = None,
    host_records: bool = True,
    seed: int = 0,
) -> pd.DataFrame:
    """Split the reads of one synthetic library over the source records of each taxon.

    Parameters
    ----------
    library : pd.DataFrame
        The rows of one library of ``calibration.dilution_design``: ``taxid`` and ``reads`` (read
        pairs for paired-end libraries); the host row has ``taxid`` -1.
    sources : pd.DataFrame
        One row per source record (FASTA identifier): ``record``, ``taxid`` (-1 for host
        transcripts), ``weight`` (relative expression, positive) and ``kind`` (``rRNA`` or
        ``mRNA``).
    rrna_share : float | None
        Share of each taxon's reads drawn from its rRNA records (the weights then apply within
        each kind); None uses the weights across kinds. A taxon without records of one kind takes
        all its reads from the other.
    host_records : bool
        Simulate the host reads from host records (``taxid`` -1 in ``sources``); False leaves them
        out, to be drawn from real host reads by :func:`spike_into_host`.
    seed : int
        Seed of the multinomial split.

    Returns
    -------
    pd.DataFrame
        ``record``, ``taxid``, ``kind``, ``reads`` (pairs), one row per record with reads.

    Raises
    ------
    ValueError
        If a taxon (or the host, with ``host_records``) has reads but no source record, a weight is
        not positive, a kind is unknown or ``rrna_share`` is outside [0, 1].
    """
    if (sources["weight"] <= 0).any():
        raise ValueError("source weights must be positive")
    unknown = sorted(set(sources["kind"]) - {"rRNA", "mRNA"})
    if unknown:
        raise ValueError(f"unknown kinds {unknown}; expected rRNA or mRNA")
    if rrna_share is not None and not 0 <= rrna_share <= 1:
        raise ValueError("rrna_share must be in [0, 1]")
    rng = np.random.default_rng(seed)
    rows = []
    for taxid, reads in library.groupby("taxid")["reads"].sum().items():
        if reads == 0 or (taxid == HOST_TAXID and not host_records):
            continue
        records = sources[sources["taxid"] == taxid]
        if records.empty:
            raise ValueError(f"taxid {taxid} has {reads} reads but no source record")
        groups = [records]
        totals = [int(reads)]
        kinds = set(records["kind"])
        if rrna_share is not None and taxid != HOST_TAXID and kinds == {"rRNA", "mRNA"}:
            n_rrna = int(rng.binomial(int(reads), rrna_share))
            groups = [records[records["kind"] == "rRNA"], records[records["kind"] == "mRNA"]]
            totals = [n_rrna, int(reads) - n_rrna]
        for group, total in zip(groups, totals, strict=True):
            p = group["weight"].to_numpy(dtype=float)
            draw = rng.multinomial(total, p / p.sum())
            rows.extend(
                (r, int(taxid), k, int(n))
                for r, k, n in zip(group["record"], group["kind"], draw, strict=True)
                if n
            )
    return pd.DataFrame(rows, columns=["record", "taxid", "kind", "reads"])


def write_readcount_file(counts: pd.DataFrame, path: Path, paired: bool = True) -> Path:
    """Write the ``--readcount_file`` of InSilicoSeq (reads per record; 2 per pair)."""
    factor = 2 if paired else 1
    lines = [f"{r}\t{n * factor}" for r, n in zip(counts["record"], counts["reads"], strict=True)]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def iss_generate_command(
    sources_fasta: Path,
    readcount_file: Path,
    output: Path,
    model: str | Path,
    seed: int,
    cpus: int = 1,
    compress: bool = True,
    fragment_length: int | None = None,
    fragment_length_sd: int | None = None,
) -> list[str]:
    """Return the ``iss generate`` command for one library.

    ``model`` is a built-in model (``HiSeq``, ``NextSeq``, ``NovaSeq``, ``MiSeq``) or the ``.npz``
    of :func:`iss_model_command`; the guide prefers a model learned from the study's reads, and the
    read length follows the model. Fragment length and SD, when given, should match the library.
    """
    command = [
        "iss",
        "generate",
        "--genomes",
        str(sources_fasta),
        "--readcount_file",
        str(readcount_file),
        "--model",
        str(model),
        "--seed",
        str(seed),
        "--cpus",
        str(cpus),
        "--output",
        str(output),
        "--quiet",
    ]
    if compress:
        command.append("--compress")
    if fragment_length is not None:
        command += ["--fragment-length", str(fragment_length)]
    if fragment_length_sd is not None:
        command += ["--fragment-length-sd", str(fragment_length_sd)]
    return command


def iss_model_command(bam: Path, output: Path) -> list[str]:
    """Return the ``iss model`` command that learns an error model from a BAM of real reads."""
    return ["iss", "model", "--bam", str(bam), "--output", str(output)]


def run_tool(command: list[str], timeout: float | None = None) -> str:
    """Run an external command and return its stdout.

    Checks that the executable exists before starting, logs the command line and the tool
    version (``<tool> --version``), and raises with the last ``STDERR_TAIL`` lines of stderr when
    the command fails or times out.

    Raises
    ------
    FileNotFoundError
        If the executable is not on ``PATH``.
    RuntimeError
        If the command exits with a non-zero status or exceeds ``timeout`` seconds.
    """
    executable = shutil.which(command[0])
    if executable is None:
        raise FileNotFoundError(f"{command[0]} not found on PATH; install it to run {command[:2]}")
    version = subprocess.run(
        [executable, "--version"], capture_output=True, text=True, check=False
    )
    logger.info(f"{(version.stdout or version.stderr).strip()}: {' '.join(command)}")
    try:
        result = subprocess.run(
            [executable, *command[1:]], capture_output=True, text=True, timeout=timeout
        )
    except subprocess.TimeoutExpired as error:
        raise RuntimeError(f"{command[0]} exceeded {timeout} s: {' '.join(command)}") from error
    if result.returncode != 0:
        tail = "\n".join(result.stderr.splitlines()[-STDERR_TAIL:])
        raise RuntimeError(f"{' '.join(command)} exited with {result.returncode}:\n{tail}")
    return result.stdout


def _open(path: Path, mode: str = "rt"):
    if str(path).endswith(".gz"):
        return gzip.open(path, mode, encoding="utf-8")
    return open(path, mode, encoding="utf-8")


def _records(path: Path) -> Iterator[list[str]]:
    """Yield FASTQ records as lists of four lines (with newlines)."""
    with _open(path) as handle:
        while True:
            record = [handle.readline() for _ in range(4)]
            if not record[0]:
                return
            if (
                not record[3]
                or not record[0].startswith("@")
                or not record[2].startswith("+")
                or len(record[1].rstrip("\r\n")) != len(record[3].rstrip("\r\n"))
            ):
                raise ValueError(f"{path}: malformed FASTQ record {record[0].strip()!r}")
            yield record


def _pair_names(first: str, second: str) -> bool:
    """Return whether two read headers name the mates of one pair."""
    strip = lambda h: h.split()[0].removesuffix("/1").removesuffix("/2")  # noqa: E731
    return strip(first) == strip(second)


def spike_into_host(
    simulated: tuple[Path, Path],
    host: tuple[Path, Path],
    n_host: int,
    output: tuple[Path, Path],
    seed: int = 0,
) -> int:
    """Write ``n_host`` host read pairs, drawn at random, followed by the simulated pairs.

    Host pairs are drawn by reservoir sampling from the study's host reads (e.g. reads removed as
    host), so mates stay together and the host file is read once.

    Returns
    -------
    int
        The number of host pairs written (fewer than ``n_host`` when the host files hold fewer).

    Raises
    ------
    ValueError
        If the two files of a pair are out of step (different read names or lengths).
    """
    rng = np.random.default_rng(seed)
    reservoir: list[tuple[list[str], list[str]]] = []
    seen = 0
    pairs = zip(_records(host[0]), _records(host[1]), strict=True)
    for first, second in pairs:
        if not _pair_names(first[0], second[0]):
            raise ValueError(f"host files out of step at {first[0].strip()!r}")
        seen += 1
        if len(reservoir) < n_host:
            reservoir.append((first, second))
        else:
            slot = int(rng.integers(0, seen))
            if slot < n_host:
                reservoir[slot] = (first, second)
    if seen < n_host:
        logger.warning(f"host files hold {seen} pairs; {n_host} requested")
    with _open(output[0], "wt") as out1, _open(output[1], "wt") as out2:
        for first, second in reservoir:
            out1.writelines(first)
            out2.writelines(second)
        for first, second in zip(_records(simulated[0]), _records(simulated[1]), strict=True):
            if not _pair_names(first[0], second[0]):
                raise ValueError(f"simulated files out of step at {first[0].strip()!r}")
            out1.writelines(first)
            out2.writelines(second)
    return len(reservoir)


def simulated_truth(fastq: Path, sources: pd.DataFrame, spiked: bool = False) -> pd.DataFrame:
    """Count the reads (pairs, from the first-mate file) of each taxon in an InSilicoSeq FASTQ.

    A read whose name gives a record of ``sources`` counts for that record's taxon. With
    ``spiked``, every other read is a host read spiked in by :func:`spike_into_host` (``taxid``
    -1); without it, such a read raises, so a renamed or foreign record is not counted silently.

    Returns
    -------
    pd.DataFrame
        ``taxid`` and ``reads``, sorted by ``taxid``.
    """
    taxon_of = dict(zip(sources["record"].astype(str), sources["taxid"], strict=True))
    counts: dict[int, int] = {}
    for record in _records(fastq):
        name = record[0].split()[0].removeprefix("@")
        match = READ_NAME.match(name)
        if match is not None and match["record"] in taxon_of:
            taxid = int(taxon_of[match["record"]])
        elif spiked:
            taxid = HOST_TAXID
        else:
            raise ValueError(f"read {name!r} names no record of sources")
        counts[taxid] = counts.get(taxid, 0) + 1
    return pd.DataFrame(sorted(counts.items()), columns=["taxid", "reads"])
