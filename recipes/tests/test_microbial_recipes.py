"""Tests of the microbial profiling recipes on synthetic data (MICROBIAL_PROFILING_GUIDELINES.md)."""

import numpy as np
import pandas as pd
import pytest

from recipes.microbial import contaminants, counts, detection, krakenuniq, qc, taxonomy

# Toy taxonomy: 1 root; 2 Bacteria; 10 genus A (11, 12 species); 20 genus B (21 species);
# 2759 Eukaryota; 9604 Hominidae; 9605 Homo; 9606 Homo sapiens.
NODES_DMP = [
    (1, 1, "no rank"),
    (2, 1, "superkingdom"),
    (10, 2, "genus"),
    (11, 10, "species"),
    (12, 10, "species"),
    (20, 2, "genus"),
    (21, 20, "species"),
    (2759, 1, "superkingdom"),
    (9604, 2759, "family"),
    (9605, 9604, "genus"),
    (9606, 9605, "species"),
]


@pytest.fixture
def nodes_path(tmp_path):
    path = tmp_path / "nodes.dmp"
    path.write_text(
        "".join(f"{t}\t|\t{p}\t|\t{r}\t|\t\t|\n" for t, p, r in NODES_DMP), encoding="utf-8"
    )
    return path


@pytest.fixture
def nodes(nodes_path):
    return taxonomy.read_nodes(nodes_path)


# --- taxonomy (MPROF-DB-004) ---------------------------------------------------------------


def test_lineage_and_lca(nodes):
    assert taxonomy.lineage(11, nodes) == [11, 10, 2, 1]
    assert taxonomy.lca([11, 12], nodes) == 10
    assert taxonomy.lca([11, 21], nodes) == 2
    assert taxonomy.lca([11, 9606], nodes) == 1
    assert taxonomy.lca([12], nodes) == 12
    with pytest.raises(ValueError):
        taxonomy.lca([], nodes)


def test_cycle_detected():
    with pytest.raises(ValueError, match="cycle"):
        taxonomy.lineage(5, {5: (6, "genus"), 6: (5, "genus")})


def test_collapse_accessions_streams_sorted_input(nodes):
    records = [("A1", 11), ("A1", 12), ("A2", 21), ("A3", 11), ("A3", 11)]
    summary = taxonomy.CollapseSummary()
    out = list(taxonomy.collapse_accessions(records, nodes, summary))
    assert out == [("A1", 10), ("A2", 21), ("A3", 11)]
    assert (summary.records, summary.accessions, summary.collapsed) == (5, 3, 1)


def test_collapse_refuses_unsorted_and_unknown(nodes):
    with pytest.raises(ValueError, match="not sorted"):
        list(taxonomy.collapse_accessions([("A1", 11), ("A2", 21), ("A1", 12)], nodes))
    with pytest.raises(KeyError):
        list(taxonomy.collapse_accessions([("A1", 999)], nodes))
    summary = taxonomy.CollapseSummary()
    out = list(
        taxonomy.collapse_accessions([("A1", 999), ("A1", 11)], nodes, summary, drop_unknown=True)
    )
    assert out == [("A1", 11)] and summary.unknown_dropped == 1


def test_collapse_cli_refuses_overwrite(tmp_path, nodes_path):
    table = tmp_path / "in.tsv"
    table.write_text("accession.version\ttaxid\nA1\t11\nA1\t12\nA2\t21\n", encoding="utf-8")
    out = tmp_path / "out.tsv"
    assert (
        taxonomy.main(["--nodes", str(nodes_path), "--input", str(table), "--output", str(out)])
        == 0
    )
    assert out.read_text(encoding="utf-8").splitlines() == ["accession\ttaxid", "A1\t10", "A2\t21"]
    with pytest.raises(SystemExit):
        taxonomy.main(["--nodes", str(nodes_path), "--input", str(table), "--output", str(out)])


# --- KrakenUniq (MPROF-PROF-006) -----------------------------------------------------------

REPORT = """# KrakenUniq v1.0
# Database: toy
%\treads\ttaxReads\tkmers\tdup\tcov\ttaxID\trank\ttaxName
100\t1000\t0\t50000\t1.1\tNA\t1\tno rank\troot
60\t600\t10\t30000\t1.2\t0.01\t10\tgenus\t  GenusA
30\t300\t300\t1500\t1.3\t0.001\t20\tgenus\t  GenusB
5\t50\t50\t150\t2.0\t0.0001\t30\tgenus\t  GenusC
"""


def test_krakenuniq_filter_by_tier(tmp_path):
    path = tmp_path / "report.txt"
    path.write_text(REPORT, encoding="utf-8")
    report = krakenuniq.read_report(path)
    strict = krakenuniq.kmer_filter(report, "genus", "strict").set_index("taxid")
    assert strict["passes_kmers"].to_dict() == {10: True, 20: False, 30: False}
    balanced = krakenuniq.kmer_filter(report, "genus", "balanced").set_index("taxid")
    assert balanced.loc[20, "passes_kmers"] and not balanced.loc[30, "passes_kmers"]
    assert strict.loc[10, "name"] == "GenusA" and strict.loc[10, "reads"] == 600
    assert krakenuniq.kmer_filter(report, "genus", min_kmers=100)["passes_kmers"].all()
    with pytest.raises(ValueError):
        krakenuniq.kmer_filter(report, "species")
    with pytest.raises(ValueError):
        krakenuniq.kmer_filter(report, "genus", "loose")


# --- three-state table (MPROF-STD-003, MPROF-STD-005) ------------------------------------------


@pytest.fixture
def long_counts():
    rows = [
        ("s1", "kraken2", 10, 50),
        ("s1", "kraken2", 9605, 900),
        ("s1", "kraken2", 0, 30),
        ("s1", "kaiju", 10, 40),
        ("s1", "kaiju", 20, 5),
        ("s2", "kraken2", 20, 7),
    ]
    runs = pd.DataFrame(
        [
            ("s1", "kraken2", "ok"),
            ("s1", "kaiju", "ok"),
            ("s2", "kraken2", "ok"),
            ("s2", "kaiju", "failed"),
        ],
        columns=["sample", "profiler", "status"],
    )
    return pd.DataFrame(rows, columns=["sample", "profiler", "taxid", "reads"]), runs


def test_three_state_table_keeps_missing_apart_from_zero(long_counts):
    table = counts.three_state_table(*long_counts)
    assert table.loc[20, ("s1", "kraken2")] == 0  # ran, not reported
    assert np.isnan(table.loc[10, ("s2", "kaiju")])  # failed run: missing, never 0
    assert table.loc[10, ("s1", "kaiju")] == 40


def test_three_state_table_rejects_bad_input(long_counts):
    data, runs = long_counts
    with pytest.raises(ValueError, match="not 'ok'"):
        counts.three_state_table(
            pd.concat([data, pd.DataFrame([("s2", "kaiju", 10, 3)], columns=data.columns)]), runs
        )
    with pytest.raises(ValueError, match="integers"):
        counts.three_state_table(data.assign(reads=data["reads"] + 0.5), runs)
    with pytest.raises(ValueError, match="twice"):
        counts.three_state_table(pd.concat([data, data.iloc[[0]]]), runs)


def test_host_and_unclassified_removed(long_counts, nodes):
    table = counts.three_state_table(*long_counts)
    microbial, removed = counts.remove_host_and_unclassified(table, nodes)
    assert set(microbial.index) == {10, 20}
    assert set(removed.index) == {0, 9605}


def test_per_million_nonhost(long_counts):
    table = counts.three_state_table(*long_counts)
    rpm = counts.per_million_nonhost(table, pd.Series({"s1": 1000, "s2": 500}))
    assert rpm.loc[10, ("s1", "kraken2")] == pytest.approx(50_000)
    assert np.isnan(rpm.loc[10, ("s2", "kaiju")])
    with pytest.raises(ValueError):
        counts.per_million_nonhost(table, pd.Series({"s1": 1000, "s2": 0}))


# --- detection limit, vote, flags (MPROF-QC-003, MPROF-CONS-001, MPROF-CONS-005) ---------------


def test_knee_on_a_curve_with_a_low_tail():
    # 20 abundant taxa decaying slowly, then 80 taxa with 1 or 2 reads: knee at the start of the tail.
    abundant = np.geomspace(5000, 500, 20)
    tail = np.r_[np.full(40, 2.0), np.full(40, 1.0)]
    knee = detection.knee_threshold(np.r_[abundant, tail])
    assert knee.side == "below" and knee.rank == 20
    assert knee.threshold == pytest.approx(500)  # every taxon of the tail is below it
    assert detection.knee_threshold(np.array([5.0, 5.0, 0.0])).threshold is None  # no knee


def test_knee_rejects_unknown_shape():
    with pytest.raises(ValueError):
        detection.knee_threshold(np.arange(1, 10), shape="sideways")


def _toy_table():
    taxa = [10, 20, 30]
    cols = pd.MultiIndex.from_product(
        [["s1", "s2"], ["kraken2", "centrifuge", "kaiju"]], names=["sample", "profiler"]
    )
    values = np.array(
        [
            [100, 120, 90, 80, 70, 60],  # taxon 10: every strategy
            [30, 0, 0, 25, 0, 0],  # taxon 20: k-mer only
            [0, 0, 15, 0, 0, 12],  # taxon 30: protein only
        ],
        dtype=float,
    )
    table = pd.DataFrame(values, index=taxa, columns=cols)
    table[("s2", "kaiju")] = np.nan  # failed run
    return table


STRATEGIES = {"kraken2": "kmer", "centrifuge": "index", "kaiju": "protein"}


def test_strategy_vote_counts_strategies_and_respects_missing_runs():
    vote = detection.strategy_vote(_toy_table(), STRATEGIES, min_strategies=2)
    assert vote.loc[10, "s1"] and not vote.loc[20, "s1"] and not vote.loc[30, "s1"]
    assert vote.loc[10, "s2"]  # kmer and index both ran and detect
    protein = detection.strategy_vote(
        _toy_table(), STRATEGIES, min_strategies=2, require="protein"
    )
    assert protein.loc[10, "s1"] and pd.isna(protein.loc[10, "s2"])  # protein did not run in s2
    with pytest.raises(ValueError):
        detection.strategy_vote(_toy_table(), {"kraken2": "kmer"})


def test_detection_limit_keeps_missing_and_reports_threshold():
    table = _toy_table()
    filtered, report = detection.apply_detection_limit(
        table, pd.Series({"s1": 1e4, "s2": 1e4}), floor_rpm=2000
    )
    assert np.isnan(filtered.loc[10, ("s2", "kaiju")])
    assert set(report.index) == {"kraken2", "centrifuge", "kaiju"}
    assert (report["source"] == "floor").all()  # three taxa: too few points for a knee
    assert filtered.loc[30, ("s1", "kaiju")] == 0  # 15 reads in 1e4 = 1500 rpm < 2000 floor


def test_flag_scores_agreement_and_dispersion():
    flags = detection.flag_scores(_toy_table(), STRATEGIES, sd_threshold=1.0).set_index(
        ["taxid", "sample"]
    )
    assert flags.loc[(10, "s1"), "flags"] == 0 and flags.loc[(10, "s1"), "kept"]
    assert flags.loc[(20, "s1"), "flags"] >= 2 and not flags.loc[(20, "s1"), "kept"]
    assert flags.loc[(30, "s1"), "n_strategies"] == 1


def test_clr_is_scale_invariant():
    x = np.array([10.0, 20.0, 40.0])
    np.testing.assert_allclose(
        detection.clr(x, pseudocount=0), detection.clr(10 * x, pseudocount=0)
    )


# --- host-removal QC (MPROF-HOST-006) ------------------------------------------------------


def _qc_inputs():
    steps = pd.DataFrame(
        [("s1", "raw", 1000), ("s1", "trimmed", 950), ("s1", "host1", 80), ("s1", "host2", 60)],
        columns=["sample", "step", "reads"],
    )
    prof = pd.DataFrame(
        [("s1", "kraken2", 60, 20, 30, 10)],
        columns=["sample", "profiler", "input_reads", "host", "nonhost", "unclassified"],
    )
    return steps, ["raw", "trimmed", "host1", "host2"], prof


def test_qc_table_passes_and_reports_fractions():
    table = qc.host_removal_qc(*_qc_inputs())
    assert table.loc["s1", "kept_host1"] == pytest.approx(80 / 950)
    assert table.loc["s1", "kraken2_host_fraction"] == pytest.approx(20 / 60)


def test_qc_detects_host_equal_to_nonhost_bug():
    steps, order, prof = _qc_inputs()
    buggy = prof.assign(
        host=prof["nonhost"]
    )  # the notebook bug: host computed with the non-host filter
    with pytest.raises(qc.QCInvariantError, match="!= input_reads"):
        qc.host_removal_qc(steps, order, buggy)


def test_qc_detects_increasing_reads_and_missing_steps():
    steps, order, prof = _qc_inputs()
    steps.loc[steps["step"] == "host2", "reads"] = 90
    problems = qc.qc_problems(steps, order, prof)
    assert any("increase" in p for p in problems) and any("exceed" in p for p in problems) is False
    problems = qc.qc_problems(steps[steps["step"] != "trimmed"], order, prof)
    assert any("missing steps" in p for p in problems)


# --- contaminants (MPROF-CONT-001, MPROF-CONT-004) ----------------------------------------------


def test_contaminant_list_and_annotation():
    listed = contaminants.load_contaminant_genera()
    assert {"Ralstonia", "Burkholderia", "Bradyrhizobium", "Cutibacterium"} <= set(listed["genus"])
    ann = contaminants.annotate_genera(
        ["Ralstonia", "Lactobacillus", " Cutibacterium "]
    ).set_index("genus")
    assert ann.loc["Ralstonia", "listed"] and not ann.loc["Lactobacillus", "listed"]
    assert ann.loc["Cutibacterium", "source"] == "Mollerup 2016"


def test_batch_screen_flags_batch_tracking_taxa():
    rng = np.random.default_rng(0)
    samples = [f"s{i}" for i in range(40)]
    batch = pd.Series(["b1"] * 20 + ["b2"] * 20, index=samples)
    condition = pd.Series((["case", "control"] * 20), index=samples)
    presence = pd.DataFrame(
        {
            "batchy": [True] * 20 + [False] * 20,  # present only in batch 1
            "random": rng.random(40) < 0.5,
            "everywhere": [True] * 40,
        },
        index=samples,
    ).T
    result, confounding = contaminants.batch_screen(presence, batch, condition)
    assert result.loc["batchy", "batch_structured"]
    assert not result.loc["random", "batch_structured"]
    assert np.isnan(result.loc["everywhere", "p_batch"])
    assert confounding == pytest.approx(0.0)


# --- calibration on synthetic references (MPROF-CAL-*) -------------------------------------

from recipes.microbial import calibration  # noqa: E402


def _panel():
    # species 11 and 12 (genus 10) in the database; species 21 (genus 20) held out of it
    return pd.DataFrame(
        {
            "taxid": [11, 12, 21],
            "genus": [10, 10, 20],
            "weight": [2.0, 1.0, 1.0],
            "in_database": [True, True, False],
        }
    )


def test_split_panel_keeps_genera_whole():
    panel = pd.DataFrame({"taxid": range(1, 21), "genus": [g for g in range(10) for _ in (0, 1)]})
    a = calibration.split_panel(panel, 0.3, seed=1)
    b = calibration.split_panel(panel, 0.3, seed=1)
    assert a["set"].tolist() == b["set"].tolist()
    assert (a.groupby("genus")["set"].nunique() == 1).all()
    assert a.drop_duplicates("genus")["set"].eq("heldout").sum() == 3
    with pytest.raises(ValueError):
        calibration.split_panel(panel, 1.0)


def test_dilution_design_totals_and_host_only():
    d = calibration.dilution_design(
        _panel(), [0, 0.01], replicates=2, reads_per_library=10_000, seed=3
    )
    totals = d.groupby("library")["reads"].sum()
    assert (totals == 10_000).all() and set(totals.index) == {
        "f0_r1",
        "f0_r2",
        "f0.01_r1",
        "f0.01_r2",
    }
    assert d[(d.library == "f0_r1")].taxid.tolist() == [-1]
    assert d[(d.library == "f0.01_r1") & (d.taxid != -1)].reads.sum() == 100
    again = calibration.dilution_design(_panel(), [0, 0.01], 2, 10_000, seed=3)
    pd.testing.assert_frame_equal(d, again)
    with pytest.raises(ValueError):
        calibration.dilution_design(_panel(), [1.5], 1, 10)


def test_truth_at_rank_out_of_database(nodes):
    design = pd.DataFrame(
        {
            "library": ["L"] * 4,
            "fraction": 0.1,
            "replicate": 1,
            "taxid": [-1, 11, 12, 21],
            "reads": [900, 50, 30, 20],
        }
    )
    truth = calibration.truth_at_rank(design, _panel(), nodes, "genus")
    # genus 10 gets 80 reads; species 21 is out of the database and genus 20 is not represented
    assert truth.set_index("taxid")["reads"].to_dict() == {10: 80}
    sp = calibration.truth_at_rank(design, _panel(), nodes, "species")
    assert sp.set_index("taxid")["reads"].to_dict() == {11: 50, 12: 30}


def test_score_run_and_host_only():
    truth = pd.DataFrame({"library": ["L", "L"], "taxid": [10, 20], "reads": [60, 40]})
    observed = pd.DataFrame(
        {"library": ["L", "L", "L", "H"], "taxid": [10, 30, 20, 30], "reads": [50, 10, 0, 5]}
    )
    s = calibration.score_run(observed, truth, pd.Series({"L": 900, "H": 1_000_000}))
    row = s.loc["L"]
    assert (row.tp, row.fp, row.fn) == (1, 1, 1)
    assert row.precision == 0.5 and row.recall == 0.5 and row.f1 == 0.5
    assert np.isclose(row.false_read_fraction, 10 / 60)
    assert np.isclose(row.l1, abs(50 / 60 - 0.6) + 0.4 + 10 / 60)
    host = s.loc["H"]
    assert host.fp == 1 and host.fp_per_million_host == 1.0 and np.isnan(host.recall)


def test_select_setting_ceiling_and_ties_to_strict():
    summary = pd.DataFrame(
        {
            "recall": [0.9, 0.82, 0.80, 0.5],
            "fp_per_million_host": [5.0, 0.8, 0.2, 0.0],
            "strictness": [1, 2, 3, 4],
        },
        index=["lenient", "balanced", "b2", "strict"],
    )
    chosen, table = calibration.select_setting(summary, max_fp=1.0, tolerance=0.0)
    assert chosen == "balanced" and not table.loc["lenient", "feasible"]
    chosen, _ = calibration.select_setting(summary, max_fp=1.0, tolerance=0.03)
    assert chosen == "b2"
    with pytest.raises(ValueError, match="no setting"):
        calibration.select_setting(summary, max_fp=-1)


def test_counts_and_qc_reject_large_non_integer_floats():
    raw = pd.DataFrame(
        [("s1", "kraken2", 10, 100_000.4)], columns=["sample", "profiler", "taxid", "reads"]
    )
    runs = pd.DataFrame([("s1", "kraken2", "ok")], columns=["sample", "profiler", "status"])
    with pytest.raises(ValueError, match="integers"):
        counts.three_state_table(raw, runs)
    steps, order, prof = _qc_inputs()
    steps = steps.assign(reads=steps["reads"].astype(float))
    steps.loc[steps["step"] == "raw", "reads"] = 10_000_000.9
    assert any("integers" in p for p in qc.qc_problems(steps, order, prof))


def test_qc_rejects_duplicates_and_unmatched_profiler_samples():
    steps, order, prof = _qc_inputs()
    dup_steps = pd.concat([steps, steps.iloc[[0]]], ignore_index=True)
    assert any("duplicate" in p for p in qc.qc_problems(dup_steps, order, prof))
    extra_prof = pd.concat(
        [prof, pd.DataFrame([("s_missing", "kraken2", 60, 20, 30, 10)], columns=prof.columns)],
        ignore_index=True,
    )
    assert any("absent from steps" in p for p in qc.qc_problems(steps, order, extra_prof))


def test_flag_scores_marks_missing_when_too_few_strategies_ran():
    table = _toy_table()
    table[("s2", "centrifuge")] = np.nan  # only kraken2 (kmer) ran in s2
    flags = detection.flag_scores(table, STRATEGIES).set_index(["taxid", "sample"])
    assert pd.isna(flags.loc[(10, "s2"), "kept"]) and pd.isna(flags.loc[(10, "s2"), "flags"])
    assert flags.loc[(10, "s1"), "kept"]
    with pytest.raises(ValueError, match="without a strategy"):
        detection.flag_scores(table, {"kraken2": "kmer"})
