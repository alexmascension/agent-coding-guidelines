"""Tests for recipes/microbial/simulation.py: in silico controls with InSilicoSeq
(MPROF-CTRL-003, MPROF-CTRL-004). The run of InSilicoSeq itself is skipped when ``iss`` is not on
PATH."""

import gzip
import logging
import shutil
import sys

import numpy as np
import pandas as pd
import pytest

from recipes.microbial import calibration
from recipes.microbial.simulation import (
    iss_generate_command,
    iss_model_command,
    record_readcounts,
    run_tool,
    simulated_truth,
    spike_into_host,
    write_readcount_file,
)

SOURCES = pd.DataFrame(
    {
        "record": [
            "tax_1_rrn",
            "tax_1_cds_a",
            "tax_1_cds_b",
            "tax_2_cds",
            "host_tx_1",
            "host_tx_2",
        ],
        "taxid": [1, 1, 1, 2, -1, -1],
        "weight": [1.0, 3.0, 1.0, 1.0, 2.0, 1.0],
        "kind": ["rRNA", "mRNA", "mRNA", "mRNA", "mRNA", "mRNA"],
    }
)


def _library(host=1000, t1=400, t2=100):
    return pd.DataFrame({"taxid": [-1, 1, 2], "reads": [host, t1, t2]})


def _fastq(path, names, length=20):
    path.write_text("".join(f"@{n}\n{'A' * length}\n+\n{'F' * length}\n" for n in names))
    return path


def test_record_readcounts_keeps_totals_and_splits_by_weight():
    counts = record_readcounts(_library(), SOURCES, seed=1)
    totals = counts.groupby("taxid")["reads"].sum().to_dict()
    assert totals == {-1: 1000, 1: 400, 2: 100}
    taxon1 = counts[counts["taxid"] == 1].set_index("record")["reads"]
    assert taxon1["tax_1_cds_a"] > taxon1["tax_1_cds_b"]  # weight 3 against 1
    again = record_readcounts(_library(), SOURCES, seed=1)
    assert counts.equals(again)


def test_rrna_share_and_host_left_for_spiking():
    counts = record_readcounts(_library(t1=20_000), SOURCES, rrna_share=0.8, host_records=False)
    assert -1 not in set(counts["taxid"])
    taxon1 = counts[counts["taxid"] == 1]
    share = taxon1.loc[taxon1["kind"] == "rRNA", "reads"].sum() / taxon1["reads"].sum()
    assert share == pytest.approx(0.8, abs=0.01)
    assert counts.loc[counts["taxid"] == 2, "reads"].sum() == 100  # mRNA only: all its reads


def test_record_readcounts_refuses_inconsistent_inputs():
    with pytest.raises(ValueError, match="no source record"):
        record_readcounts(pd.DataFrame({"taxid": [3], "reads": [5]}), SOURCES)
    with pytest.raises(ValueError, match="positive"):
        record_readcounts(_library(), SOURCES.assign(weight=0.0))
    with pytest.raises(ValueError, match="kinds"):
        record_readcounts(_library(), SOURCES.assign(kind="tRNA"))
    with pytest.raises(ValueError, match="rrna_share"):
        record_readcounts(_library(), SOURCES, rrna_share=1.5)


def test_readcount_file_counts_both_mates_and_commands_are_argument_lists(tmp_path):
    counts = pd.DataFrame({"record": ["a", "b"], "taxid": [1, 2], "kind": "mRNA", "reads": [5, 2]})
    path = write_readcount_file(counts, tmp_path / "rc.txt")
    assert path.read_text() == "a\t10\nb\t4\n"
    write_readcount_file(counts, tmp_path / "single.txt", paired=False)
    assert (tmp_path / "single.txt").read_text() == "a\t5\nb\t2\n"
    command = iss_generate_command(
        tmp_path / "src.fa", path, tmp_path / "lib", "HiSeq", seed=7, fragment_length=300
    )
    assert command[:2] == ["iss", "generate"]
    assert command[command.index("--readcount_file") + 1] == str(path)
    assert command[command.index("--seed") + 1] == "7"
    assert "--compress" in command and command[-2:] == ["--fragment-length", "300"]
    assert iss_model_command(tmp_path / "x.bam", tmp_path / "model")[:3] == [
        "iss",
        "model",
        "--bam",
    ]


def test_run_tool_checks_the_executable_and_reports_failures(caplog):
    with pytest.raises(FileNotFoundError, match="not found on PATH"):
        run_tool(["no-such-tool-xyz", "run"])
    python = sys.executable
    with caplog.at_level(logging.INFO, logger="recipes.microbial.simulation"):
        assert run_tool([python, "-c", "print('ok')"]).strip() == "ok"
    assert "Python" in caplog.text  # the version is logged with the command
    failing = [python, "-c", "import sys; print('boom', file=sys.stderr); sys.exit(3)"]
    with pytest.raises(RuntimeError, match="exited with 3:\nboom"):
        run_tool(failing)
    with pytest.raises(RuntimeError, match="exceeded"):
        run_tool([python, "-c", "import time; time.sleep(5)"], timeout=0.5)


def test_spike_into_host_draws_pairs_and_keeps_mates_in_step(tmp_path, caplog):
    host = (
        _fastq(tmp_path / "h1.fq", [f"h{i}/1" for i in range(50)]),
        _fastq(tmp_path / "h2.fq", [f"h{i}/2" for i in range(50)]),
    )
    simulated = (
        _fastq(tmp_path / "s1.fq", ["tax_2_cds_0_0/1", "tax_2_cds_1_0/1"]),
        _fastq(tmp_path / "s2.fq", ["tax_2_cds_0_0/2", "tax_2_cds_1_0/2"]),
    )
    out = (tmp_path / "o1.fq.gz", tmp_path / "o2.fq.gz")
    assert spike_into_host(simulated, host, 10, out, seed=3) == 10
    truth = simulated_truth(out[0], SOURCES, spiked=True).set_index("taxid")["reads"]
    assert truth.to_dict() == {-1: 10, 2: 2}
    first = [line for i, line in enumerate(gzip.open(out[0], "rt")) if i % 4 == 0]
    second = [line for i, line in enumerate(gzip.open(out[1], "rt")) if i % 4 == 0]
    assert [n.split("/")[0] for n in first] == [n.split("/")[0] for n in second]
    with caplog.at_level(logging.WARNING):
        assert spike_into_host(simulated, host, 80, out) == 50
    assert "50 pairs; 80 requested" in caplog.text
    bad = (host[0], _fastq(tmp_path / "bad.fq", [f"x{i}/2" for i in range(50)]))
    with pytest.raises(ValueError, match="out of step"):
        spike_into_host(simulated, bad, 10, out)
    truncated = (host[0], _fastq(tmp_path / "short.fq", [f"h{i}/2" for i in range(40)]))
    with pytest.raises(ValueError):
        spike_into_host(simulated, truncated, 10, out)


def test_simulated_truth_rejects_mismatched_seq_and_qual_lengths(tmp_path):
    bad_qual = tmp_path / "bad_qual.fq"
    bad_qual.write_text("@tax_1_cds_0_0/1\nACGT\n+\nII\n", encoding="utf-8")
    with pytest.raises(ValueError, match="malformed"):
        simulated_truth(bad_qual, SOURCES)


def test_simulated_truth_parses_records_with_underscores_and_refuses_unknown_reads(tmp_path):
    path = _fastq(tmp_path / "r1.fq", ["tax_1_cds_a_3_1/1", "tax_1_rrn_0_0/1", "host_tx_2_5_0/1"])
    truth = simulated_truth(path, SOURCES).set_index("taxid")["reads"].to_dict()
    assert truth == {-1: 1, 1: 2}
    foreign = _fastq(tmp_path / "f.fq", ["SRR1.1 1:N:0"])
    with pytest.raises(ValueError, match="names no record"):
        simulated_truth(foreign, SOURCES)
    malformed = tmp_path / "m.fq"
    malformed.write_text("@a\nAC\nAC\n")
    with pytest.raises(ValueError, match="malformed"):
        simulated_truth(malformed, SOURCES)


@pytest.mark.skipif(shutil.which("iss") is None, reason="InSilicoSeq (iss) not on PATH")
def test_insilicoseq_run_reproduces_the_design(tmp_path):
    rng = np.random.default_rng(0)
    fasta = tmp_path / "sources.fa"
    fasta.write_text(
        "".join(
            f">{record}\n{''.join(rng.choice(list('ACGT'), 2000))}\n"
            for record in SOURCES["record"]
        )
    )
    panel = pd.DataFrame({"taxid": [1, 2], "weight": [3.0, 1.0]})
    design = calibration.dilution_design(panel, [0.1, 0.0], 1, 400, seed=1)
    for name, library in design.groupby("library"):
        counts = record_readcounts(library, SOURCES, rrna_share=0.5, seed=2)
        readcounts = write_readcount_file(counts, tmp_path / f"{name}.txt")
        output = tmp_path / name
        run_tool(iss_generate_command(fasta, readcounts, output, "HiSeq", seed=3), timeout=600)
        truth = simulated_truth(tmp_path / f"{name}_R1.fastq.gz", SOURCES)
        expected = library[library["reads"] > 0][["taxid", "reads"]].sort_values("taxid")
        assert truth.reset_index(drop=True).equals(expected.reset_index(drop=True))
        if (library["taxid"] != -1).sum() == 0:  # host-only negative control
            assert set(truth["taxid"]) == {-1}
