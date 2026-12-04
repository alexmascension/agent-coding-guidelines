"""Tests for recipes/microbial/validation.py: read-level validation pooled across samples
(MPROF-CONS-006, MPROF-VAL-001)."""

import numpy as np
import pandas as pd
import pytest

from recipes.microbial.validation import (
    competitive_assignment,
    coverage_evidence,
    gini,
    mask_from_bed,
    pool_depth,
    read_depth,
    validate_taxa,
)

LENGTH = 20_000
READ = 100


def _depth(starts: np.ndarray, length: int = LENGTH) -> np.ndarray:
    """Per-base depth (1-based positions 1..length) of reads starting at 0-based ``starts``."""
    change = np.zeros(length + 1)
    np.add.at(change, starts, 1)
    np.add.at(change, np.minimum(starts + READ, length), -1)
    return np.cumsum(change)[:length].astype(int)


def _samtools_text(contig: str, *columns: np.ndarray) -> str:
    """Text as written by ``samtools depth -a`` for one contig and several BAMs."""
    lines = []
    for i in range(columns[0].size):
        lines.append("\t".join([contig, str(i + 1), *(str(int(c[i])) for c in columns)]))
    return "\n".join(lines) + "\n"


def _starts(rng, n, low=0, high=LENGTH - READ):
    return rng.integers(low, high, n)


CONTIGS = pd.DataFrame(
    {
        "contig": ["presentA", "spuriousB", "hostlikeC", "chr1", "vec"],
        "origin": ["taxon", "taxon", "taxon", "host", "vector"],
        "taxon": [1, 2, 3, None, None],
        "genome": ["GA", "GB", "GC", "host", "vector"],
    }
)


def _evidence():
    """Pooled depth for three candidate taxa over two samples, and their read assignments."""
    rng = np.random.default_rng(0)
    present = [_depth(_starts(rng, 200)) for _ in range(2)]  # spread over the genome
    spurious = [_depth(_starts(rng, 200, 5000, 5500)) for _ in range(2)]  # piled on 600 bp
    hostlike = [_depth(_starts(rng, 40)) for _ in range(2)]
    text = "".join(
        _samtools_text(name, *cols)
        for name, cols in (("presentA", present), ("spuriousB", spurious), ("hostlikeC", hostlike))
    )
    depth = read_depth(text, samples=["s1", "s2"])
    assignments = pd.DataFrame(
        {
            "read": [f"r{i}" for i in range(1000)],
            "taxon": [1] * 400 + [2] * 400 + [3] * 200,
            "contig": ["presentA"] * 390
            + ["chr1"] * 10
            + ["spuriousB"] * 400
            + ["hostlikeC"] * 80
            + ["chr1"] * 110
            + ["vec"] * 10,
            "mapq": 60,
        }
    )
    return depth, assignments


def test_read_depth_parses_one_column_per_bam_and_pools_them():
    depth = read_depth("c\t1\t2\t3\nc\t2\t0\t1\n", samples=["a", "b"])
    assert depth.columns.tolist() == ["contig", "pos", "a", "b"]
    pooled = pool_depth(depth)
    assert pooled["pooled"].tolist() == [5, 1]
    grouped = pool_depth(depth, {"a": "g1", "b": "g2"})
    assert grouped[["g1", "g2"]].to_numpy().tolist() == [[2, 3], [0, 1]]
    with pytest.raises(ValueError, match="without a group"):
        pool_depth(depth, {"a": "g1"})
    with pytest.raises(ValueError, match="sample names"):
        read_depth("c\t1\t2\t3\n", samples=["a"])
    with pytest.raises(ValueError, match="negative"):
        read_depth("c\t1\t-1\n")


def test_competitive_assignment_counts_own_host_vector_and_other_taxa():
    _, assignments = _evidence()
    table = competitive_assignment(assignments, CONTIGS).set_index("taxon")
    assert table.loc[1, ["own", "host", "mapped"]].tolist() == [390, 10, 400]
    assert table.loc[1, "own_fraction"] == pytest.approx(0.975)
    assert table.loc[3, ["own", "host", "vector"]].tolist() == [80, 110, 10]
    other = assignments.assign(contig="presentA", taxon=2)  # reads of taxon 2 on taxon 1
    assert competitive_assignment(other, CONTIGS)["other_taxon"].iloc[0] == 1000
    low = assignments.assign(mapq=[0] * 10 + [60] * 990)
    assert (
        competitive_assignment(low, CONTIGS, min_mapq=1).set_index("taxon").loc[1, "ambiguous"]
        == 10
    )


def test_competitive_assignment_rejects_unknown_contigs_and_origins():
    _, assignments = _evidence()
    with pytest.raises(ValueError, match="not in the reference"):
        competitive_assignment(assignments.assign(contig="nowhere"), CONTIGS)
    with pytest.raises(ValueError, match="unknown origins"):
        competitive_assignment(assignments, CONTIGS.assign(origin="plasmid"))


def test_coverage_separates_a_genome_covered_throughout_from_a_pile_up():
    depth, _ = _evidence()
    coverage = coverage_evidence(pool_depth(depth), CONTIGS).set_index("taxon")
    present, spurious = coverage.loc[1], coverage.loc[2]
    assert present["mean_depth"] == pytest.approx(2.0)  # 2 x 200 reads x 100 bp / 20 kb
    assert present["breadth"] == pytest.approx(present["expected_breadth"], abs=0.05)
    assert present["breadth_ratio"] > 0.9 and spurious["breadth_ratio"] < 0.05
    assert present["max_window_share"] < 0.1 and spurious["max_window_share"] > 0.5
    assert present["window_gini"] < 0.2 < spurious["window_gini"]


def test_mask_uses_bed_coordinates_and_reports_the_share_on_shared_regions():
    depth = read_depth(_samtools_text("presentA", np.array([1, 1, 1, 1])))
    contigs = CONTIGS.iloc[[0]]
    bed = mask_from_bed("presentA\t1\t3\n")  # 0-based half-open [1, 3) = 1-based positions 2-3
    share = coverage_evidence(depth, contigs, column="s1", mask=bed)["masked_share"].iloc[0]
    assert share == pytest.approx(0.5)
    with pytest.raises(ValueError, match="start < end"):
        mask_from_bed("presentA\t5\t5\n")


def test_validate_confirms_present_and_rejects_pile_up_host_like_and_shallow_taxa():
    depth, assignments = _evidence()
    pooled = pool_depth(depth)
    bed = mask_from_bed("spuriousB\t4900\t5700\n")  # the pile-up lies on a host-shared region
    coverage = coverage_evidence(pooled, CONTIGS, mask=bed)
    competitive = competitive_assignment(assignments, CONTIGS)
    result = validate_taxa(competitive, coverage, read_length=READ).set_index("taxon")
    assert result.loc[1, "status"] == "confirmed"
    assert result.loc[2, "status"] == "not_confirmed"
    assert set(result.loc[2, "failed"].split(";")) == {
        "breadth_ratio",
        "masked_share",
        "max_window_share",
    }
    assert result.loc[3, "status"] == "not_confirmed" and result.loc[3, "failed"] == "own_fraction"
    shallow = validate_taxa(competitive, coverage, read_length=READ, min_reads=500)
    assert set(shallow["status"]) == {"insufficient_reads"}
    assert result["min_reads"].unique().tolist() == [50]  # thresholds recorded with the result


def test_expressed_genes_spread_over_the_genome_still_pass():
    rng = np.random.default_rng(1)
    genes = np.arange(10) * 2000  # ten 1.5 kb genes, one every 2 kb
    starts = np.concatenate([rng.integers(g, g + 1400, 40) for g in genes])
    depth = read_depth(_samtools_text("presentA", _depth(starts)))
    coverage = coverage_evidence(depth, CONTIGS.iloc[[0]], column="s1")
    competitive = pd.DataFrame(
        {"taxon": [1], "own": [400], "mapped": [400], "own_fraction": [1.0]}
    )
    assert validate_taxa(competitive, coverage, read_length=READ)["status"].iloc[0] == "confirmed"


def test_gini_extremes_and_taxon_without_coverage():
    assert gini(np.ones(10)) == pytest.approx(0.0)
    assert gini(np.r_[np.zeros(9), 1.0]) == pytest.approx(0.9)
    competitive = pd.DataFrame({"taxon": [9], "own": [80], "mapped": [80], "own_fraction": [1.0]})
    empty = coverage_evidence(read_depth("presentA\t1\t0\n"), CONTIGS.iloc[[0]], column="s1")
    result = validate_taxa(competitive, empty, read_length=READ)
    assert result["status"].iloc[0] == "insufficient_reads"  # no reads on its genomes
    with pytest.raises(ValueError, match="read_length"):
        validate_taxa(competitive, empty, read_length=0)
