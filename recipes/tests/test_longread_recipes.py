"""Tests of the long-read recipes on synthetic data (contract checks, not method validation)."""

import gzip

import numpy as np
import polars as pl
import pytest

from recipes.longread.catalogue import (
    compare_by_reference,
    compare_catalogues,
    read_gtf,
    summarize_levels,
)
from recipes.longread.curation import attrition_table, expression_filter, threshold_sensitivity
from recipes.longread.polya import (
    check_dorado_version,
    classify_reads,
    density_mode,
    nrd0_bandwidth,
    summarize_tails,
    tails_from_sam,
)

# --------------------------------------------------------------------------- curation


def _classification(rows):
    return pl.DataFrame(rows, schema=["isoform", "structural_category", "exons"], orient="row")


STEP_ORDER = ["raw", "filtered", "rescued", "expression"]


def _next_step(step):
    i = STEP_ORDER.index(step)
    return STEP_ORDER[i + 1] if i + 1 < len(STEP_ORDER) else None


def _row(table, step, category, exon_class):
    out = table.filter(
        (pl.col("step") == step)
        & (pl.col("category") == category)
        & (pl.col("exon_class") == exon_class)
    )
    assert out.height == 1, (step, category, exon_class)
    return out.row(0, named=True)


def test_attrition_counts_entries_exits_and_reclassification():
    raw = _classification(
        [
            ("A", "full-splice_match", 5),
            ("B", "incomplete-splice_match", 3),
            ("C", "novel_not_in_catalog", 1),
            ("D", "novel_in_catalog", 4),
            ("E", "intergenic", 1),
        ]
    )
    filtered = _classification([("A", "FSM", 5), ("D", "NIC", 4)])
    rescued = _classification([("A", "FSM", 5), ("D", "NNC", 4), ("B", "FSM", 3)])
    expressed = _classification([("A", "FSM", 5)])
    table = attrition_table(
        [("raw", raw), ("filtered", filtered), ("rescued", rescued), ("expression", expressed)]
    )
    assert _row(table, "raw", "FSM", "multi-exonic")["n_entered"] == 1
    assert _row(table, "raw", "NNC", "mono-exonic")["n_models"] == 1
    lost_ism = _row(table, "filtered", "ISM", "multi-exonic")
    assert (lost_ism["n_models"], lost_ism["n_left"]) == (0, 1)
    assert _row(table, "filtered", "intergenic", "mono-exonic")["n_left"] == 1
    fsm_rescued = _row(table, "rescued", "FSM", "multi-exonic")
    assert (fsm_rescued["n_models"], fsm_rescued["n_entered"]) == (2, 1)
    nnc = _row(table, "rescued", "NNC", "multi-exonic")
    assert (nnc["n_models"], nnc["n_reclassified_in"]) == (1, 1)
    nic = _row(table, "rescued", "NIC", "multi-exonic")
    assert (nic["n_models"], nic["n_left"], nic["n_reclassified_out"]) == (0, 0, 1)
    assert _row(table, "expression", "FSM", "multi-exonic")["n_left"] == 1
    assert _row(table, "expression", "NNC", "multi-exonic")["n_left"] == 1
    previous = {}
    for row in table.iter_rows(named=True):  # every row balances against the previous step
        key = (row["category"], row["exon_class"])
        before = previous.get(row["step"], {}).get(key, 0)
        expected = (
            before
            + row["n_entered"]
            + row["n_reclassified_in"]
            - row["n_left"]
            - row["n_reclassified_out"]
        )
        assert row["n_models"] == expected, row
        previous.setdefault(_next_step(row["step"]), {})[key] = row["n_models"]
    assert table["step"].unique(maintain_order=True).to_list() == [
        "raw",
        "filtered",
        "rescued",
        "expression",
    ]


@pytest.mark.parametrize(
    "rows, message",
    [
        ([("A", "weird", 2)], "unknown structural categories"),
        ([("A", "FSM", 2), ("A", "ISM", 2)], "more than once"),
        ([("A", "FSM", 0)], "at least 1"),
    ],
)
def test_attrition_rejects_malformed_tables(rows, message):
    with pytest.raises(ValueError, match=message):
        attrition_table([("raw", _classification(rows))])


def test_attrition_rejects_repeated_step_names():
    table = _classification([("A", "FSM", 2)])
    with pytest.raises(ValueError, match="repeat"):
        attrition_table([("raw", table), ("raw", table)])


def _expression_data():
    samples = [f"S{i}" for i in range(10)]
    groups = ["control"] * 5 + ["case"] * 5
    counts = {
        "isoform": ["robust", "subgroup", "single", "split", "at_threshold"],
    }
    values = np.zeros((5, 10))
    values[0] = 50
    values[1, [7, 9]] = 30  # two cases
    values[2, 8] = 30  # one case
    values[3, [0, 6]] = 30  # one control and one case
    values[4] = 1.0  # exactly 1 CPM everywhere
    for j, sample in enumerate(samples):
        counts[sample] = values[:, j]
    meta = pl.DataFrame({"sample": samples, "diagnosis": groups})
    return pl.DataFrame(counts), meta, dict.fromkeys(samples, 1e6)


def test_expression_filter_keeps_subgroup_isoforms_apart():
    counts, meta, sizes = _expression_data()
    result, record = expression_filter(counts, meta, "diagnosis", library_sizes=sizes)
    status = dict(zip(result["isoform"], result["status"], strict=True))
    assert status == {
        "robust": "robust",
        "subgroup": "subgroup",
        "single": "below",
        "split": "below",
        "at_threshold": "below",  # strictly above 1 CPM
    }
    sub = result.filter(pl.col("isoform") == "subgroup").row(0, named=True)
    assert (sub["median_cpm"], sub["best_group"], sub["n_above_in_best_group"]) == (0.0, "case", 2)
    assert record["min_samples"] == 2
    assert record["library_size_source"] == "library_sizes"
    assert record["group_sizes"] == {"case": 5, "control": 5}


def test_expression_filter_default_denominator_is_column_total():
    counts = pl.DataFrame({"isoform": ["a", "b"], "S1": [1.0, 3.0], "S2": [2.0, 2.0]})
    meta = pl.DataFrame({"sample": ["S1", "S2"], "g": ["x", "x"]})
    result, record = expression_filter(counts, meta, "g")
    assert record["library_sizes"] == {"S1": 4.0, "S2": 4.0}
    assert record["library_size_source"] == "column totals of the counts table"
    assert result["median_cpm"].to_list() == pytest.approx([375000.0, 625000.0])


@pytest.mark.parametrize(
    "change, message",
    [
        ({"min_samples": 1}, "at least 2"),
        ({"min_samples": 6}, "no group has 6 samples"),
        ({"drop_sample": "S3"}, "not in samples"),
        ({"negative": True}, "non-negative"),
        ({"zero_library": True}, "positive library size"),
    ],
)
def test_expression_filter_refuses_invalid_input(change, message):
    counts, meta, sizes = _expression_data()
    kwargs = {"library_sizes": sizes}
    if "min_samples" in change:
        kwargs["min_samples"] = change["min_samples"]
    if "drop_sample" in change:
        meta = meta.filter(pl.col("sample") != change["drop_sample"])
    if change.get("negative"):
        counts = counts.with_columns(pl.lit(-1.0).alias("S0"))
    if change.get("zero_library"):
        sizes = {**sizes, "S0": 0.0}
        kwargs["library_sizes"] = sizes
    with pytest.raises(ValueError, match=message):
        expression_filter(counts, meta, "diagnosis", **kwargs)


def test_threshold_sensitivity_reports_every_status_and_is_monotone():
    counts, meta, sizes = _expression_data()
    table = threshold_sensitivity(
        counts, meta, "diagnosis", thresholds=(0.5, 1.0, 40.0, 100.0), library_sizes=sizes
    )
    assert table.height == 4 * 3
    robust = table.filter(pl.col("status") == "robust")["n_isoforms"].to_list()
    assert robust == sorted(robust, reverse=True)
    assert robust[0] == 2  # at 0.5 CPM the isoform at exactly 1 CPM is robust
    assert table.filter(pl.col("min_cpm") == 100.0)["n_isoforms"].sum() == 5
    categories = _classification(
        [("robust", "FSM", 3), ("subgroup", "NIC", 4), ("single", "NNC", 1)]
    )
    by_category = threshold_sensitivity(
        counts, meta, "diagnosis", thresholds=(1.0,), library_sizes=sizes, categories=categories
    )
    assert "unclassified" in by_category["category"].to_list()
    assert by_category["n_isoforms"].sum() == 5


# --------------------------------------------------------------------------- poly(A)


def test_tails_from_sam_reads_primary_alignments_once():
    lines = [
        "@HD\tVN:1.6",
        "r1\t0\tchr1\t100\t60\t10M\t*\t0\t0\tACGT\t*\tpt:i:85\tNM:i:0",
        "r1\t256\tchr1\t500\t0\t10M\t*\t0\t0\tACGT\t*\tpt:i:85",
        "r1\t2048\tchr2\t500\t0\t10M\t*\t0\t0\tACGT\t*\tpt:i:85",
        "r2\t16\tchr1\t100\t60\t10M\t*\t0\t0\tACGT\t*\tNM:i:1",
        "r3\t0\tchr1\t100\t60\t10M\t*\t0\t0\tACGT\t*\tpt:i:-1",
    ]
    tails = tails_from_sam(lines)
    assert tails.to_dicts() == [
        {"read_id": "r1", "tail_length": 85},
        {"read_id": "r2", "tail_length": None},
        {"read_id": "r3", "tail_length": -1},
    ]
    with pytest.raises(ValueError, match="more than one primary"):
        tails_from_sam(lines + [lines[1]])
    with pytest.raises(ValueError, match="not an integer"):
        tails_from_sam(["r9\t0\tchr1\t1\t60\t4M\t*\t0\t0\tACGT\t*\tpt:f:1.5"])


def test_classify_reads_applies_reasons_and_mitochondrial_ceiling():
    tails = pl.DataFrame(
        {
            "read_id": ["a", "b", "c", "d", "e", "f", "g"],
            "tail_length": [120, 400, 249, 250, 0, None, -1],
        }
    )
    assignments = pl.DataFrame(
        {
            "read_id": ["a", "b", "c", "d", "e", "f", "g", "h"],
            "isoform": ["T1"] * 8,
            "chrom": ["chr1", "chr1", "chrM", "chrM", "chr1", "chr1", "chr1", "chr1"],
        }
    )
    reasons = dict(classify_reads(tails, assignments, "cdna").select("read_id", "reason").rows())
    assert reasons == {
        "a": "used",
        "b": "ceiling",
        "c": "used",
        "d": "ceiling",
        "e": "zero",
        "f": "failed",
        "g": "failed",
        "h": "failed",  # assigned but without a tail row
    }
    drna = dict(classify_reads(tails, assignments, "drna").select("read_id", "reason").rows())
    assert drna["b"] == "used"  # no ceiling for direct RNA unless one is passed
    duplicated = pl.concat([assignments, assignments.head(1)])
    with pytest.raises(ValueError, match="more than one isoform"):
        classify_reads(tails, duplicated)


def test_nrd0_bandwidth_matches_r_rule():
    x = np.array([1.0, 2.0, 3.0, 4.0, 10.0])
    expected = 0.9 * min(np.std(x, ddof=1), 2.0 / 1.34) * 5 ** (-0.2)
    assert nrd0_bandwidth(x) == pytest.approx(expected)
    assert nrd0_bandwidth(np.array([7.0, 7.0, 7.0])) == pytest.approx(0.9 * 7.0 * 3 ** (-0.2))


def test_density_mode_finds_the_main_peak_of_fragmented_tails():
    rng = np.random.default_rng(1)
    full = rng.normal(110, 8, 700).round()
    fragmented = rng.uniform(10, 60, 300).round()
    tails = np.concatenate([full, fragmented])
    mode, bandwidth, _ = density_mode(tails)
    assert abs(mode - 110) < 4
    assert tails.mean() < 95  # the mean is pulled down by the fragments
    assert bandwidth > 0
    two_peaks = np.concatenate([rng.normal(30, 3, 500), rng.normal(120, 3, 500)]).round()
    assert density_mode(two_peaks)[2] > 0.8
    assert density_mode(rng.normal(100, 5, 1000).round())[2] < 0.2


def test_summarize_tails_counts_exclusions_and_flags_floor():
    rng = np.random.default_rng(2)
    reads, isoforms, values, chroms = [], [], [], []

    def add(isoform, tails, chrom="chr1"):
        for value in tails:
            reads.append(f"{isoform}_{len(reads)}")
            isoforms.append(isoform)
            values.append(value)
            chroms.append(chrom)

    add("enough", [int(v) for v in rng.normal(110, 8, 150).round()] + [0, 0, None, 400])
    add("few", [int(v) for v in rng.normal(110, 8, 99).round()] + [None] * 50)
    tails = pl.DataFrame(
        {"read_id": reads, "tail_length": values}, schema_overrides={"tail_length": pl.Int64}
    )
    assignments = pl.DataFrame({"read_id": reads, "isoform": isoforms, "chrom": chroms})
    result = summarize_tails(tails, assignments, "cdna")
    enough = result.filter(pl.col("isoform") == "enough").row(0, named=True)
    assert (enough["n_used"], enough["n_zero"], enough["n_failed"], enough["n_ceiling"]) == (
        150,
        2,
        1,
        1,
    )
    assert enough["status"] == "summarized" and abs(enough["mode_nt"] - 110) < 4
    assert enough["near_floor"] is False
    few = result.filter(pl.col("isoform") == "few").row(0, named=True)
    assert few["status"] == "too_few_reads" and few["mode_nt"] is None

    short = pl.DataFrame(
        {"read_id": [f"s{i}" for i in range(120)], "tail_length": rng.normal(15, 2, 120).round()},
        schema_overrides={"tail_length": pl.Int64},
    )
    short_assign = pl.DataFrame({"read_id": short["read_id"], "isoform": ["T"] * 120})
    drna = summarize_tails(short, short_assign, "drna").row(0, named=True)
    assert drna["near_floor"] is True


@pytest.mark.parametrize("version", ["0.9.0", "v1.2.0", "0.9.1+abc123", "1.0"])
def test_check_dorado_version_accepts_recent(version):
    assert check_dorado_version(version) >= (0, 9, 0)


@pytest.mark.parametrize("version", ["0.8.3", "0.5.2", "dorado"])
def test_check_dorado_version_refuses_old_or_unparsable(version):
    with pytest.raises(ValueError):
        check_dorado_version(version)


# --------------------------------------------------------------------------- catalogues


def _gtf(models):
    lines = ["#!genome-build test"]
    for tid, chrom, strand, exons in models:
        lines.append(
            f"{chrom}\ttest\ttranscript\t{exons[0][0]}\t{exons[-1][1]}\t.\t{strand}\t.\t"
            f'gene_id "G_{tid}"; transcript_id "{tid}";'
        )
        for start, end in reversed(exons):  # unsorted on purpose
            lines.append(
                f"{chrom}\ttest\texon\t{start}\t{end}\t.\t{strand}\t.\t"
                f'gene_id "G_{tid}"; transcript_id "{tid}";'
            )
    return lines


REFERENCE = _gtf(
    [
        ("R1", "chr1", "+", [(100, 200), (300, 400), (500, 600)]),
        ("R2", "chr1", "-", [(1000, 1100), (1200, 1300)]),
        ("R3", "chr1", "+", [(2000, 2999)]),
        ("R4", "chr2", "+", [(100, 200), (300, 400)]),
    ]
)
QUERY = _gtf(
    [
        ("chain_ends", "chr1", "+", [(130, 200), (300, 400), (500, 620)]),
        ("chain_tss_off", "chr1", "+", [(20, 200), (300, 400), (500, 600)]),
        ("minus_strand", "chr1", "-", [(1000, 1100), (1200, 1330)]),
        ("subset", "chr1", "+", [(300, 400), (500, 600)]),
        ("shifted_2nt", "chr1", "+", [(100, 202), (300, 400), (500, 600)]),
        ("intronic", "chr1", "+", [(210, 250), (260, 290)]),
        ("antisense", "chr1", "-", [(100, 200), (300, 400)]),
        ("mono_match", "chr1", "+", [(2000, 2949)]),
        ("mono_partial", "chr1", "+", [(2500, 3500)]),
        ("mono_in_multi", "chr1", "+", [(150, 450)]),
        ("unstranded", "chr1", ".", [(100, 200), (300, 400)]),
        ("other_contig", "chr2", "+", [(100, 200), (300, 400)]),
    ]
)


def _levels(result):
    return dict(zip(result["transcript_id"], result["level"], strict=True))


def test_compare_catalogues_reports_each_level_separately():
    result = compare_catalogues(read_gtf(QUERY), read_gtf(REFERENCE))
    assert _levels(result) == {
        "chain_ends": "chain_ends",
        "chain_tss_off": "chain",
        "minus_strand": "chain_ends",
        "subset": "junction",
        "shifted_2nt": "junction",
        "intronic": "locus",
        "antisense": "none",
        "mono_match": "mono_overlap",
        "mono_partial": "locus",
        "mono_in_multi": "locus",
        "unstranded": "unstranded",
        "other_contig": "chain_ends",
    }
    rows = {r["transcript_id"]: r for r in result.iter_rows(named=True)}
    assert (rows["chain_ends"]["tss_distance"], rows["chain_ends"]["tes_distance"]) == (30, 20)
    assert rows["chain_tss_off"]["tss_agrees"] is False and rows["chain_tss_off"]["tes_agrees"]
    assert rows["minus_strand"]["tss_distance"] == -30  # 30 nt upstream on the minus strand
    assert rows["minus_strand"]["reference_id"] == "R2"
    assert (rows["subset"]["n_junctions"], rows["subset"]["n_known_junctions"]) == (1, 1)
    assert rows["shifted_2nt"]["n_known_junctions"] == 1
    assert rows["intronic"]["junction"] is False and rows["intronic"]["locus"] is True
    assert rows["mono_in_multi"]["mono_overlap"] is False
    assert rows["other_contig"]["reference_id"] == "R4"
    assert rows["mono_match"]["chain"] is None  # chain levels do not apply to mono-exonic models


def test_junction_tolerance_turns_a_near_chain_into_a_chain():
    result = compare_catalogues(read_gtf(QUERY), read_gtf(REFERENCE), junction_tolerance=3)
    levels = _levels(result)
    assert levels["shifted_2nt"] == "chain_ends"
    assert levels["subset"] == "junction"  # a subset chain never becomes a chain


def test_summarize_levels_lists_every_level_with_fractions():
    summary = summarize_levels(compare_catalogues(read_gtf(QUERY), read_gtf(REFERENCE)))
    multi = summary.filter(pl.col("exon_class") == "multi-exonic")
    assert set(multi["level"]) == {
        "none",
        "locus",
        "junction",
        "chain",
        "chain_ends",
        "unstranded",
    }
    assert multi.filter(pl.col("level") == "chain_ends")["n"].item() == 3
    for exon_class in ("multi-exonic", "mono-exonic"):
        fractions = summary.filter(pl.col("exon_class") == exon_class)["fraction"]
        assert fractions.sum() == pytest.approx(1.0)


def test_compare_by_reference_reports_novelty_per_reference():
    query = read_gtf(QUERY)
    primary = [t for t in read_gtf(REFERENCE) if t.transcript_id == "R1"]
    wide, summary = compare_by_reference(
        query, {"primary": primary, "unified": read_gtf(REFERENCE)}
    )
    row = wide.filter(pl.col("transcript_id") == "minus_strand").row(0, named=True)
    assert (row["level_primary"], row["level_unified"]) == ("none", "chain_ends")
    assert set(summary["reference"]) == {"primary", "unified"}


def test_read_gtf_handles_gzip_and_refuses_bad_models(tmp_path):
    path = tmp_path / "ref.gtf.gz"
    with gzip.open(path, "wt", encoding="utf-8") as handle:
        handle.write("\n".join(REFERENCE) + "\n")
    transcripts = {t.transcript_id: t for t in read_gtf(path)}
    assert transcripts["R1"].exons == ((100, 200), (300, 400), (500, 600))
    assert transcripts["R1"].junctions == ((200, 300), (400, 500))
    assert transcripts["R2"].tss == 1300 and transcripts["R2"].tes == 1000
    touching = _gtf([("T", "chr1", "+", [(100, 200), (201, 300)])])
    with pytest.raises(ValueError, match="overlap or touch"):
        read_gtf(touching)
    two_strands = [
        'chr1\tt\texon\t1\t10\t.\t+\t.\ttranscript_id "T";',
        'chr1\tt\texon\t20\t30\t.\t-\t.\ttranscript_id "T";',
    ]
    with pytest.raises(ValueError, match="several contigs or strands"):
        read_gtf(two_strands)
    with pytest.raises(ValueError, match="without transcript_id"):
        read_gtf(['chr1\tt\texon\t1\t10\t.\t+\t.\tgene_id "G";'])


def test_compare_catalogues_refuses_invalid_settings():
    query, reference = read_gtf(QUERY), read_gtf(REFERENCE)
    with pytest.raises(ValueError, match="non-negative"):
        compare_catalogues(query, reference, tss_tolerance=-1)
    with pytest.raises(ValueError, match="mono_overlap"):
        compare_catalogues(query, reference, mono_overlap=0)
    with pytest.raises(ValueError, match="more than once"):
        compare_catalogues(query + query[:1], reference)
