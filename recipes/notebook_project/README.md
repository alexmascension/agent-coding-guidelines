# A notebook project with Git and DVC

Copy this directory into an **empty, separate project**. Run the commands from that copy, and keep the path of the
source checkout of `agent-coding-guidelines` at hand: its `workspace` tool checks the notebooks and writes the README
route below (`recipes/common/workspace/`).

This project versions data and results with DVC, so its outputs have stable paths that `dvc repro` overwrites
(`CODE-EXP-003`); it does not use dated run directories.
The tiny counts are synthetic. Git keeps the fixture so the exercise works offline after setup.
In a real project obtain approved inputs separately and track only their DVC metadata in Git.

## Reading order

Inspect and filter can run independently. Both feed the summary. Position 010 occurs twice
because each phase has its own reading order. Stage IDs and output paths stay stable if a
notebook moves. The numbers guide people and the DVC dependencies drive execution.


<!-- notebooks:start -->

| Phase | Notebook | Question | Requires | Writes |
|---|---|---|---|---|
| 010_quality | [010_inspect](src/notebooks/010_quality/010_inspect.ipynb) | What is the starting depth? | Raw input | `results/baseline.json`, `results/notebooks/010_quality/010_inspect.ipynb`, `results/notebooks/010_quality/010_inspect.html` |
| 010_quality | [020_filter](src/notebooks/010_quality/020_filter.ipynb) | Which samples meet the minimum depth? | Raw input | `results/retained.csv`, `results/notebooks/010_quality/020_filter.ipynb`, `results/notebooks/010_quality/020_filter.html` |
| 020_reporting | [010_summarize](src/notebooks/020_reporting/010_summarize.ipynb) | How many reads remain? | [010_inspect](src/notebooks/010_quality/010_inspect.ipynb), [020_filter](src/notebooks/010_quality/020_filter.ipynb) | `results/summary.json`, `results/notebooks/020_reporting/010_summarize.ipynb`, `results/notebooks/020_reporting/010_summarize.html` |

<!-- notebooks:end -->

## First run (Bash, Python 3.12 and Git with a configured identity)

```bash
git init
python -m venv .venv
source .venv/bin/activate
python -m pip install -e . -e "/path/to/agent-coding-guidelines[workspace]"
dvc init
mkdir -p data
cp fixtures/counts.csv data/
dvc add data/counts.csv
python -m recipes.common.workspace notebooks check
dvc repro
cat results/summary.json
python -m pip freeze --exclude qc-demo > requirements.lock
git add .gitignore .dvc .dvcignore README.md pyproject.toml requirements.lock \
  src fixtures params.yaml dvc.yaml dvc.lock
git add data/counts.csv.dvc
git commit -m "Reproduce synthetic depth filtering and summary"
```

Each stage runs its notebook top to bottom in a fresh kernel with papermill and keeps the executed copy and
its HTML under `results/notebooks/`, as declared outputs: the DVC form of `CODE-NB-014` (`CODE-EXP-003`).
Expect A, C and D with 380 of the initial 460 reads (82.6%). Open the notebooks with this environment as kernel.
Use a clean project for interactive runs. If parameters change, run `dvc repro` to refresh
outputs before rereading. DVC owns these outputs and can replace them. Keep manual work elsewhere.

## Share data and verify from a clean clone

Use a dedicated local directory to simulate institutional storage. Keep it outside the checkout.
The example uses a local Git clone. For GitHub, push the Git commit after the data upload
and clone the GitHub URL instead. Each collaborator needs access to the same DVC store.

```bash
store=$(mktemp -d)
echo "Keep this DVC store: $store"
dvc remote add --local -d archive "$store"
dvc push
copy=$(mktemp -d)
git clone . "$copy/project"
deactivate
cd "$copy/project"
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python -m pip install --no-deps -e .
python -m pip install -e "/path/to/agent-coding-guidelines[workspace]"
dvc remote add --local -d archive "$store"
dvc pull data/counts.csv.dvc
python -m recipes.common.workspace notebooks check
dvc repro
git diff --exit-code -- dvc.lock
cat results/summary.json
```

Restore **only the input** here. Pulling all outputs can hide a missing computation.
Use the same platform for this pip snapshot. Review the lock and metadata for private paths
before publishing. Credentials and site paths stay out of Git.

## Try a change

In the clone, set `min_reads: 101` in `params.yaml` and run `dvc repro`. Expect 2 samples
and 280 reads. Review `git diff -- params.yaml dvc.lock`. To retain this version, commit both
files and run `dvc push` before publishing the Git commit. To recover an earlier version,
use a separate checkout of that commit, configure its remote and run `dvc pull`.

## Add a notebook

Explore under `_research/YYYYMMDD_<question>/` (`python -m recipes.common.workspace research init <question>`).
Ask the user whenever placement is uncertain.
When adopting an analysis, extract reusable logic into `src/qc_demo/`, give the notebook a
stable reading position and declare its question, dependencies and outputs in `dvc.yaml`.
Run `python -m recipes.common.workspace notebooks index --write`, review the diff and run
`python -m recipes.common.workspace notebooks check` in CI.
Rebuild from clean inputs and review the scientific result before accepting the change.

Use `NNN_topic.ipynb` directly in `src/notebooks/` or inside one `NNN_phase/` folder.
Start at 010, leave gaps of ten, insert at 015 when useful and keep 001 to 009 for transversal notebooks such
as an introduction or a final summary. A folder and a notebook in the same directory share the same numbering
space.
Names use lower-case letters, digits and underscores. Keep stage IDs independent of filenames.

The checker reads stages that declare exactly one notebook among their deps, with plain project-relative file
lists for deps and outs, and one producer per result. It checks declared file edges, cycles, ordering, relative
inline links and the README; when a notebook header also declares `Inputs:` and `Outputs:` and they disagree with
`dvc.yaml`, it reports both so the code can settle which is stale. It does not parse arbitrary DVC syntax,
Python, hyperlinks in HTML, directory dependencies or external mounts. Review those separately. It never renames
files.

## Review a change

1. Try a draft in `_research/20261224_depth/` and keep any trial outputs there. The maintained code
   must still run with that directory absent. Never edit a managed output as an input.
2. On adoption, update the dependencies and notebook links together. Preserve stable outputs.
3. Check `python -m recipes.common.workspace notebooks check` and inspect the notebook from a fresh kernel. Run the
   clone exercise before relying on a new version. Confirm the read totals, not just exit codes.
4. Read the HTML of each stage in `results/notebooks/` to check plots and their interpretation; it is
   the record of the run that produced the committed `dvc.lock`.
