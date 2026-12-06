"""Recipe: the host-removal QC table and its invariants.

Guideline: ``MICROBIAL_PROFILING_GUIDELINES.md`` §4. ``MPROF-HOST-004``: per library, reads after
each host-removal step and, per profiler, reads classified, assigned to the host and unclassified.
``MPROF-HOST-006``: the table is built by one tested function and its invariants are checked on
every run; a failed invariant stops the analysis.

Inputs (long tables):

* ``steps``: ``sample``, ``step``, ``reads``: reads remaining after each step, in the order given
  by ``step_order`` (e.g. ``["raw", "trimmed", "host_pass_1", "host_pass_2"]``); * ``profilers``:
  ``sample``, ``profiler``, ``input_reads``, ``host``, ``nonhost``, ``unclassified``.

Invariants checked: reads never increase along ``step_order``; every step is present for every
sample; per profiler, ``host + nonhost + unclassified == input_reads``; a profiler's input does not
exceed the reads of the last step; all counts are non-negative integers.
"""

import numpy as np
import pandas as pd


INT64_LIMIT = 2.0**63  # smallest float that does not fit in int64


class QCInvariantError(ValueError):
    """Raised when the host-removal QC table violates an invariant."""


def qc_problems(steps: pd.DataFrame, step_order: list[str], profilers: pd.DataFrame) -> list[str]:
    """Return a list of invariant violations (empty when the table is consistent)."""
    problems: list[str] = []
    for frame, columns, name in (
        (steps, ("sample", "step", "reads"), "steps"),
        (
            profilers,
            ("sample", "profiler", "input_reads", "host", "nonhost", "unclassified"),
            "profilers",
        ),
    ):
        missing = set(columns) - set(frame.columns)
        if missing:
            return [f"{name} is missing columns {sorted(missing)}"]
    for frame, columns in (
        (steps, ["reads"]),
        (profilers, ["input_reads", "host", "nonhost", "unclassified"]),
    ):
        values = frame[columns].to_numpy(dtype=float)
        if (
            not np.all(np.isfinite(values))
            or (values < 0).any()
            or np.any(values >= INT64_LIMIT)
            or np.any(values != np.round(values))
        ):
            problems.append(f"{columns} must be non-negative integers")
    if steps.duplicated(["sample", "step"]).any():
        dups = steps.loc[steps.duplicated(["sample", "step"]), ["sample", "step"]].values.tolist()
        problems.append(f"steps has duplicate (sample, step) rows: {dups[:5]}")
    if profilers.duplicated(["sample", "profiler"]).any():
        dups = profilers.loc[
            profilers.duplicated(["sample", "profiler"]), ["sample", "profiler"]
        ].values.tolist()
        problems.append(f"profilers has duplicate (sample, profiler) rows: {dups[:5]}")
    unknown = set(steps["step"]) - set(step_order)
    if unknown:
        problems.append(f"steps not in step_order: {sorted(unknown)}")
    wide = steps.pivot_table(index="sample", columns="step", values="reads", aggfunc="first")
    for sample, row in wide.reindex(columns=step_order).iterrows():
        absent = [step for step in step_order if pd.isna(row[step])]
        if absent:
            problems.append(f"{sample}: missing steps {absent}")
            continue
        for before, after in zip(step_order, step_order[1:], strict=False):
            if row[after] > row[before]:
                problems.append(
                    f"{sample}: reads increase from {before} ({row[before]:.0f}) "
                    f"to {after} ({row[after]:.0f})"
                )
    total = profilers["host"] + profilers["nonhost"] + profilers["unclassified"]
    for idx in profilers.index[total != profilers["input_reads"]]:
        row = profilers.loc[idx]
        problems.append(
            f"{row['sample']}/{row['profiler']}: host + nonhost + unclassified = {total[idx]:.0f} "
            f"!= input_reads = {row['input_reads']:.0f}"
        )
    unmatched = sorted(set(profilers["sample"]) - set(steps["sample"]))
    if unmatched:
        problems.append(f"profilers contains samples absent from steps: {unmatched[:5]}")
    last = wide.reindex(columns=step_order).iloc[:, -1] if step_order else pd.Series(dtype=float)
    for _, row in profilers.iterrows():
        limit = last.get(row["sample"], np.nan)
        if pd.notna(limit) and row["input_reads"] > limit:
            problems.append(
                f"{row['sample']}/{row['profiler']}: input_reads {row['input_reads']:.0f} "
                f"exceed the "
                f"reads after {step_order[-1]} ({limit:.0f})"
            )
    return problems


def host_removal_qc(
    steps: pd.DataFrame, step_order: list[str], profilers: pd.DataFrame
) -> pd.DataFrame:
    """Return the per-library QC table after checking the invariants.

    Returns
    -------
    pd.DataFrame
        One row per sample: reads after each step, fraction kept by each step, and per profiler the
        fractions assigned to host, non-host and unclassified (columns ``<profiler>_<field>``).

    Raises
    ------
    QCInvariantError
        Listing every violated invariant.
    """
    problems = qc_problems(steps, step_order, profilers)
    if problems:
        raise QCInvariantError("host-removal QC invariants failed:\n" + "\n".join(problems))
    table = steps.pivot_table(index="sample", columns="step", values="reads", aggfunc="first")[
        step_order
    ]
    for before, after in zip(step_order, step_order[1:], strict=False):
        table[f"kept_{after}"] = table[after] / table[before].where(table[before] > 0)
    for field in ("host", "nonhost", "unclassified"):
        share = profilers.assign(
            value=profilers[field] / profilers["input_reads"].where(profilers["input_reads"] > 0)
        )
        wide = share.pivot_table(
            index="sample", columns="profiler", values="value", aggfunc="first"
        )
        wide.columns = [f"{profiler}_{field}_fraction" for profiler in wide.columns]
        table = table.join(wide)
    return table
