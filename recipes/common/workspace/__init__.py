r"""Exploration, notebook and run workflow of an analysis project.

One tool for the rules on exploratory work (``AGENTIC_GUIDELINES.md`` §2, ``AGT-EXP-001`` to
``AGT-EXP-003``; ``CODING_GUIDELINES.md`` §13, ``CODE-EXP-001`` and ``CODE-EXP-002``), maintained
notebooks (§22, ``CODE-NB-010`` to ``CODE-NB-014``) and analysis runs (§13, ``CODE-PROV-003`` to
``CODE-PROV-007``). Run it from the project root (or pass ``--root``)::

    python -m recipes.common.workspace research init qc-depth
    python -m recipes.common.workspace research init-env majiq
    python -m recipes.common.workspace research check
    python -m recipes.common.workspace research decision --title ... --verdict clarification ...
    python -m recipes.common.workspace notebooks check
    python -m recipes.common.workspace notebooks index --write
    python -m recipes.common.workspace runs new qc-min100
    python -m recipes.common.workspace runs execute src/notebooks/010_qc.ipynb \
        --run 20261224_qc-min100
    python -m recipes.common.workspace runs seal 20261224_qc-min100 --reason "Figure 2"
    python -m recipes.common.workspace runs key 20261224_qc-min100 --reason "submitted version"
    python -m recipes.common.workspace runs supersede 20261224_qc-min100 --by 20261230_qc-min100 \
        --reason "wrong reference"
    python -m recipes.common.workspace runs status
    python -m recipes.common.workspace runs bundle 20261224_qc-min100
    python -m recipes.common.workspace data verify [--write]
    python -m recipes.common.workspace project check [--online]
    python -m recipes.common.workspace session

Inside notebooks and scripts, write outputs through :func:`open_run`::

    from recipes.common.workspace import open_run
    run = open_run(RUN_ID)  # RUN_ID comes from the cell tagged "parameters"
    table.write_parquet(run.path("filter_retained-samples.parquet"))
    run.call(["samtools", "index", run.dir / "align_sorted.bam"])  # recorded with its version

Only the standard library is required. Reading ``dvc.yaml`` needs PyYAML; ``runs execute`` needs
the ``papermill`` and ``jupyter nbconvert`` commands. Checks print one finding per line and exit
with status 1 when there is an error (or a warning, with ``--strict``).
"""

from .cli import main
from .core import (
    BACKTICK,
    DATED,
    DEFAULT_HEAVY,
    DEFAULT_MAX_CELL_LINES,
    DEFAULT_MAX_OPEN_DAYS,
    DEV_RUN,
    ENV_NOTES_TEMPLATE,
    EXPLORATORY_REF,
    EXPLORATORY_ROOTS,
    HEADER_FIELD,
    LEGACY_PART,
    LINK_SCAN_DIRS,
    MAINTAINED_DIRS,
    MD_LINK,
    NOTEBOOK_DIR,
    NOTEBOOK_PART,
    NOTES_TEMPLATE,
    NUMBER_UNIT,
    PROVENANCE,
    README_END,
    README_START,
    RESULTS,
    RUN_ID,
    RUN_TOKEN,
    RUNS_FILE,
    RUNS_HEADER,
    SKIP_DIRS,
    SLUG,
    STATUSES,
    SUPERSEDED,
    TEXT_SUFFIXES,
    TOPIC,
    UPPER_NAME,
    WORK_LINKS,
    WORKFLOW_PARAMETERS,
    Finding,
    RunClosedError,
    WorkspaceError,
    allowed_tags,
    code_hash,
    find_root,
    heavy_thresholds,
)
from .core import _rel as _rel
from .data import (
    bundle_run,
    read_manifest,
    verify_raw,
)
from .notebooks import (
    Notebook,
    build_index,
    check_notebooks,
    discover_notebooks,
    parameter_defaults,
    resolve_declarations,
    update_index,
)
from .project import (
    check_project,
    load_deviations,
)
from .provenance import (
    ToolError,
    cache_findings,
    input_checksums,
)
from .research import (
    REPRODUCIBILITY,
    VERDICTS,
    check_exploration,
    decision_entry,
    init_exploration,
)
from .runs import (
    Run,
    execute,
    is_heavy,
    mark_key,
    new_run,
    open_run,
    read_registry,
    read_run,
    run_status,
    seal,
    supersede,
    write_registry,
)
from .runs import _record_writer as _record_writer
from .session import session_report

__all__ = [
    "BACKTICK",
    "DATED",
    "DEFAULT_HEAVY",
    "DEFAULT_MAX_CELL_LINES",
    "DEFAULT_MAX_OPEN_DAYS",
    "DEV_RUN",
    "ENV_NOTES_TEMPLATE",
    "EXPLORATORY_REF",
    "EXPLORATORY_ROOTS",
    "Finding",
    "HEADER_FIELD",
    "LEGACY_PART",
    "LINK_SCAN_DIRS",
    "MAINTAINED_DIRS",
    "MD_LINK",
    "NOTEBOOK_DIR",
    "NOTEBOOK_PART",
    "NOTES_TEMPLATE",
    "NUMBER_UNIT",
    "Notebook",
    "PROVENANCE",
    "README_END",
    "README_START",
    "REPRODUCIBILITY",
    "RESULTS",
    "RUNS_FILE",
    "RUNS_HEADER",
    "RUN_ID",
    "RUN_TOKEN",
    "Run",
    "RunClosedError",
    "SKIP_DIRS",
    "SLUG",
    "STATUSES",
    "SUPERSEDED",
    "TEXT_SUFFIXES",
    "TOPIC",
    "ToolError",
    "UPPER_NAME",
    "VERDICTS",
    "WORKFLOW_PARAMETERS",
    "WORK_LINKS",
    "WorkspaceError",
    "allowed_tags",
    "build_index",
    "bundle_run",
    "cache_findings",
    "check_exploration",
    "check_notebooks",
    "check_project",
    "code_hash",
    "decision_entry",
    "discover_notebooks",
    "execute",
    "find_root",
    "heavy_thresholds",
    "init_exploration",
    "input_checksums",
    "is_heavy",
    "load_deviations",
    "main",
    "mark_key",
    "new_run",
    "open_run",
    "parameter_defaults",
    "read_manifest",
    "read_registry",
    "read_run",
    "resolve_declarations",
    "run_status",
    "seal",
    "session_report",
    "supersede",
    "update_index",
    "verify_raw",
    "write_registry",
]
