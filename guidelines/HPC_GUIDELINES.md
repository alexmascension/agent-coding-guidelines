# HPC guidelines

> Source: <https://github.com/alexmascension/agent-coding-guidelines> · Version 1.12.0 (2026-12-25)
>
> Key words **MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, **MAY** follow RFC 2119. Bracketed keys such as
> `[Bonfield 2022]` point to `OMICS_REFERENCES.md` (`references/` upstream, `guidelines/references/` in a project).
> Each rule is followed by its rationale: ***Why***
> (mechanism), ***Trade-off*** (cost) and ***Deviate when*** (situations the rule does not cover; after a MUST rule
> they are outside its scope, not exceptions to it), where they apply.
> A rule without a key word is a default with the force of SHOULD. Rules carry stable identifiers (e.g.
> `HPC-STOR-001`); overrides refer to them (`CODING_GUIDELINES.md` §0, rule identifiers).

## 0. How to use this document

*Read when:* you start work on a shared cluster with a batch scheduler (Slurm), copy this guide or a site profile into a
project, or need the facts of one cluster: mount points, quotas, partitions, QoS or modules.

* Audience: coding agents and people who run analyses on shared clusters with a batch scheduler (Slurm).
* Copy with `CODING_GUIDELINES.md`. This file is site-independent: it defines **roles** of storage and
  conventions for jobs. The facts of one cluster (mount points, quotas, partitions, QoS, modules) are in a **site
  profile**, `hpc_sites/<SITE>.md`, copied into the project (`guidelines/hpc_sites/`, `CODE-USE-001`) and referenced from the *Stack* section of
  `PROJECT_CONTEXT.md`. Site facts change: profiles carry the date they were checked against the centre's
  documentation, and the centre's documentation wins when they disagree.
* Scope: batch analysis (pipelines, R/Python jobs, GPU jobs) of research projects. Not covered: MPI development,
  cluster administration.

## 1. Storage roles and layout

*Read when:* you create a project's directories on a cluster, decide where code, data, results, logs, environments,
caches or exploratory work (`_research/`, `_sandbox/`) go, write paths in code or site files, or run the storage
setup script.

* `HPC-STOR-001` **Every project has the same relative path on every storage area**: `<root>/$USER/<repo>`, where `<repo>` is the
  repository name and `<root>` is the mount point of each role. Roles:

  | Role | Holds | Typical properties |
  |---|---|---|
  | `CODE` | The git clone: code, configuration, small documents | Home; small quota, many-file limit |
  | `WORK` | Everything jobs read and write: staged inputs, intermediates, results, logs, environments, caches | Parallel scratch filesystem; large quota; not permanent, often not backed up |
  | `ARCHIVE` | Raw inputs and promoted final results kept long term | Long-term storage; may be read-only from compute nodes |
  | `NODE` | Temporary files of one job: `<root>/$USER/$SLURM_JOB_ID` | Node-local disk; fastest; deleted (or orphaned) when the job ends |

  * *Why:* with one naming rule, every path of a project is predictable from the role and the repository name, for
    people and for agents; scripts need only the role roots, and two projects never collide.
  * *Deviate when:* a role does not exist on a site (e.g. no `ARCHIVE`); the site profile states the substitute.
* `HPC-STOR-002` **Fixed subdirectories inside each role root** (`<root>/$USER/<repo>/...`): `WORK`: `data/` (staged inputs, same
  relative paths as in `ARCHIVE`, e.g. `data/raw/...`), `work/` (pipeline intermediates), `results/`,
  `_research/` (outputs of exploratory questions) and `_sandbox/` (built trial environments and images,
  `HPC-EXP-001`), `logs/`,
  `images/` (container images), `conda/` (conda environments, if any), `cache/` (package and image
  caches); `ARCHIVE`: `data/raw/` (original inputs, read-only), `results/` (promoted runs), `images/` (images of
  promoted results).
* `HPC-STOR-003` **Code finds the roles through variables, never through absolute paths** (`CODE-CONF-002`): `PROJECT_WORK`,
  `PROJECT_ARCHIVE`, `PROJECT_NODE`, and `PROJECT_ROOT` for the clone (`CODE-CONF-003`). A tracked file per site,
  `config/sites/<site>.env`, defines them from the role roots and `$USER`; `PROJECT_SITE` selects the file, and the
  default site `local` places every role inside the repository (gitignored directories), so a fresh clone runs on a
  laptop (`CODE-CONF-001`).
* `HPC-STOR-004` **The repository exposes the roles as gitignored symbolic links** created by a tracked script
  (`recipes/hpc/setup_storage.sh`): `data/`, `work/`, `results/`, `logs/` and `images/` in the clone point to the
  same directories of `WORK`, `_research_work/` and `_sandbox_work/` point to `WORK/_research/` and
  `WORK/_sandbox/`, and `archive/` points to the `ARCHIVE` root. Code uses project-relative paths
  (`data/raw/...`, `results/<run>/...`) and works unchanged on the cluster and locally; only staging and promotion
  touch `archive/` (see §2, data flow).
  * *Why:* relative paths keep notebooks and scripts identical everywhere; the links make the split across
    filesystems visible with `ls -l`.
  * `workspace project check` reports a missing link or one that points elsewhere when `PROJECT_WORK` is outside
    the clone.
* `HPC-STOR-005` **`CODE` holds the repository only: environments, caches and job output never go there.** Conda
  environments, pip and container caches, Nextflow work directories and job output go to `WORK`.
  * *Why:* home areas have small quotas and file-count limits; one conda environment holds tens of thousands of
    files.

* `HPC-EXP-001` **Use the same exploratory identifier across project storage roles.**
  `_research/YYYYMMDD_<question>/` and `_sandbox/YYYYMMDD_<name>/` hold code, notes and specifications in `CODE`.
  Their outputs, built environments and images go under the same identifier in `WORK`, reached through the
  `_research_work/` and `_sandbox_work/` links (`HPC-STOR-004`). Material that the user decides to keep reaches
  `ARCHIVE` through the normal transfer, never with `recipes/hpc/promote.sh` (`HPC-FLOW-002`); archive status alone
  never makes it canonical. Reserve `NODE` for job-local files.
  * Always warn before a purge can remove wanted work; when the site profile gives no purge period, say that `WORK`
    may be purged without a known notice.
  * With DVC (`CODE-EXP-003`), keep the cache in `WORK` and the remote in separate approved persistent storage.
    Respect job write boundaries and quotas, and verify access from a clean checkout.

## 2. Data flow, staging and backups

*Read when:* you stage, transfer, download, promote, archive or delete data on a cluster; convert BAM to CRAM; plan
backups; or process a dataset larger than the work area in batches.

* `HPC-FLOW-001` **Raw inputs live once in `ARCHIVE/data/raw` and are read-only** (`CODE-PROV-001`). Jobs SHOULD read staged copies
  in `WORK/data/` when `ARCHIVE` is not designed for job I/O (e.g. an NFS filesystem, or read-only from compute
  nodes); staging is an explicit, logged `rsync` step, verified against checksums of the source (`HPC-FLOW-005`).
  * *Trade-off:* staged copies count against the `WORK` quota; stage what the next runs need and remove it after.
    A staged copy is a replica: `CODE-PROV-001` lets it be deleted, or overwritten with the source, once the copy
    of record in `ARCHIVE/data/raw` has been verified to exist and match its checksum; the copy of record itself is
    never modified or deleted. A staged copy that differs from the source does not show which of the two is damaged:
    check the copy of record before replacing the replica (`recipes/hpc/stage.sh` stops unless `--overwrite`).
  * *Deviate when:* large read-only references (e.g. aligner indexes) MAY be read directly from `ARCHIVE` when load
    times measured under the intended concurrency are acceptable; record the measurement.
* `HPC-FLOW-002` **Jobs write only to `WORK` (and `NODE`).** Final results reach `ARCHIVE` through an explicit **promotion** step
  (`recipes/hpc/promote.sh`), run where `ARCHIVE` is writable (e.g. a login node), that copies one run directory
  and writes a promotion manifest (`MANIFEST.sha256` computed on the source before copying and verified on the copy,
  plus `PROMOTION.yaml` with commit and promotion date; job IDs belong to the run's own provenance manifest,
  `HPC-PROV-001`).
  * Exploratory material in `WORK/_research/` or `WORK/_sandbox/` is never promoted as a run: adopt it first
    (`CODE-EXP-002`) and regenerate a run under `WORK/results/`. Promote a run as you mark it `key`
    (`CODE-PROV-007`): `workspace runs key <run> --promote` (or `runs seal --key --promote`) runs
    `promote.sh`, and without `--promote` it prints the command. On a cluster site with `PROJECT_ARCHIVE` set,
    `workspace runs status` lists every `key` run that has no `PROMOTION.yaml` in `ARCHIVE` yet.
  * *Why:* results in `ARCHIVE` are then complete runs with provenance, never half-written outputs of a job that
    failed; and the rule works on sites where `ARCHIVE` is read-only from compute nodes.
  * On a cluster site, `open_run`, `workspace runs new` and `workspace runs execute` refuse a run whose
    `results/` does not resolve into `WORK`. A run is registered before the jobs that write it are submitted
    (`workspace runs new` where `CODE` is writable): inside a job (`SLURM_JOB_ID` set), `open_run` and
    `workspace runs execute` refuse a run ID missing from `RUNS.tsv` and never write the registry, which sits in
    `CODE`. Sealing, marking `key` and superseding run outside jobs.
* `HPC-FLOW-003` **Assume nothing on the cluster is backed up unless the site profile says so.** Code is safe only when pushed to
  the git remote; raw data and promoted results that cannot be regenerated MUST have a copy outside the cluster
  (institutional storage, repository deposit), recorded in `PROJECT_CONTEXT.md`.
* `HPC-FLOW-004` **`WORK` is not storage.** Remove intermediates of finished runs (or archive them as one file); scratch areas
  degrade for everyone when full and may be purged by the centre.
* `HPC-FLOW-005` **Transfers use `rsync`** (`-a`, checksums for verification, `--dry-run` before any `--delete`); large or many
  files are archived (`tar`) before transfer. Verification compares content: `rsync --checksum`, or SHA-256
  checksums computed on the source and checked on the copy. Downloads from public archives follow
  `CODING_GUIDELINES.md` §13 (downloads from public archives).
  * *Why:* by default rsync skips files whose size and modification time match, so a copy that differs from the
    source with the same size and time is kept, and the transfer still succeeds.
  * *Trade-off:* checksums read every file in full on both sides, which can slow a transfer considerably.
* `HPC-FLOW-006` **Alignments that later questions may need SHOULD be archived as CRAM, not deleted.** Convert the
  coordinate-sorted BAM to CRAM against the exact FASTA used for mapping, check that the CRAM holds the content of
  the BAM (below), then delete the BAM (`HPC-BATCH-004`). Set the CRAM version and profile explicitly, chosen by the
  project's priority (recorded in `PROJECT_CONTEXT.md`):
  * **Compatibility with older readers:** CRAM 3.0 (`samtools view -O cram,version=3.0`). Required when any reader
    in use lacks CRAM 3.1 support, e.g. tools built on htsjdk older than 4.3.0 (GATK before 4.7.0.0).
  * **Balance of size and speed** (default once every reader in use is known to read CRAM 3.1): CRAM 3.1 with the
    `normal` profile (`-O cram,version=3.1`).
  * **Minimal volume:** CRAM 3.1 with the `archive` profile (`-O cram,version=3.1,archive`), when encoding and
    decoding time matter less than space; measure the extraction time of region BAMs on a pilot first.

  Equal record counts do not show that names, bases, qualities, positions or tags survived the conversion. Compare
  `samtools checksum -a` of the BAM and of the CRAM (samtools 1.22 or later, the same version for both: the
  checksums of mate fields changed in 1.24). `-a` checksums names, flags, sequences, qualities, positions, mapping
  quality and CIGAR, mate fields and tags (except `MD`, `NM`, `cF`) in record order, and the samtools manual
  documents it for BAM-to-CRAM round trips. Tags removed on purpose change the `+aux` and `combined` columns; every
  other column MUST match. Read a converted file once with the oldest reader in use. Record format, CRAM version
  and profile, writing tool and version, reference path and checksum, the checksum reports, and removed tags in
  provenance. Region BAMs for a list of regions are extracted from the CRAMs (`samtools view -T <fasta> -M -L <bed>`)
  whenever the list changes, without re-mapping.
  Which tags to keep: `SCRNASEQ_GUIDELINES.md` §3 (`SC-QUANT-005`), `RNASEQ_BULK_GUIDELINES.md` §4
  (`BULK-QUANT-005`).
  * *Why:* re-mapping means downloading and aligning again (STARsolo: about 1 h per 150 M reads on 4 CPUs, plus the
    transfer), while the regions, junctions or variants worth reading are often known only after the first results.
    CRAM keeps every read in a fraction of the space (snRNA-seq library of 135 M reads: BAM 6.96 GB; CRAM 3.0
    3.63 GB; without raw-barcode tags 1.99 GB). CRAM 3.1 is about 7–16 % smaller than CRAM 3.0 at the same profile
    [Bonfield 2022]; the `archive` profile adds slower codecs (arithmetic coder, bzip2) and larger containers, which
    slow encoding and decoding and make random access coarser. The version is set explicitly because the default
    depends on the writer: samtools and htslib write CRAM 3.1 by default from 1.22, CRAM 3.0 before; htsjdk writes
    CRAM 3.1 by default from 5.0.0.
  * *Trade-off:* decoding needs the identical reference: archive it with its checksum (`HPC-FLOW-003`) and pass it to
    every reader (`-T`/`--reference`, or `REF_PATH`/`REF_CACHE`); otherwise htslib tries to fetch the sequences from
    the EBI reference registry, which fails or stalls on compute nodes. A CRAM 3.1 archive limits later readers to
    tools that support it; converting back to CRAM 3.0 costs a full decode and encode. Tools that read only BAM need a
    temporary conversion.
  * *Deviate when:* the archive cannot hold the CRAMs (then keep region BAMs, junction tables and fingerprints,
    `HPC-BATCH-005`), or the alignment is cheap to reproduce from inputs kept on the cluster.

### Datasets larger than the work area

* `HPC-BATCH-001` **Process in batches sized to a space budget.** Each batch fetches or stages its inputs, runs the pipeline,
  harvests and validates its results, and deletes its inputs and intermediates before the next batch takes the space.
  The inputs it deletes are replicas (`CODE-PROV-001`): staged copies whose copy of record stays in
  `ARCHIVE/data/raw`, or downloads whose copy of record is the public archive, verified against the archive's
  checksum when fetched (`CODE-DL-001`).
  The budget is the project's share of the `WORK` quota (shared with the user's other projects) minus a free margin;
  a batch waits, for a bounded time, when the budget is exhausted.
* `HPC-BATCH-002` **Calibrate the footprint on a pilot**: peak `WORK` usage divided by input size, measured on a few batches;
  record it in `PROJECT_CONTEXT.md` and size batches from it.
* `HPC-BATCH-003` **Stage markers make a batch restartable**: one marker file per completed stage, written after the stage's outputs
  are complete; a relaunch skips completed stages, and workflow managers resume (`-resume`) with their work
  directory inside the batch.
* `HPC-BATCH-004` **MUST validate before deleting**: count and check the expected outputs of every sample of the batch (and
  promote or harvest them) before any input or intermediate is deleted; on any mismatch, delete nothing and fail.
* `HPC-BATCH-005` **Extract everything that needs an intermediate before deleting it** (e.g. genotype fingerprints and region BAMs
  before a BAM is deleted or converted, `HPC-FLOW-006`; `SAMPLE_IDENTITY_GUIDELINES.md` §4, genotype fingerprints).
  With archived CRAMs they can also be re-extracted later.
* `HPC-BATCH-006` **Concurrent batches MAY be capped without a controller process with `--dependency=singleton`**: one
  job name per slot, so at most one batch per name runs at a time.

## 3. Software environments

*Read when:* you build, pull or choose a container image, conda environment or module for cluster jobs; set cache
locations; record an environment with results; or run GPU jobs.

* `HPC-ENV-001` **Default: one Apptainer (Singularity) image per environment, built from tracked definition files**
  (`envs/<name>.def` and its `environment.yml` or lock file, tracked in the repository), with the built `.sif` in
  `WORK/images/` and, for promoted results, in `ARCHIVE/images/`.
  * *Why:* a conda environment is tens of thousands of small files, slow to activate on parallel filesystems and
    heavy on file-count quotas; an image is one file, and the definition file reproduces it.
  * *Trade-off:* rebuilding the image for every dependency change; building may need a node or machine where
    builds are allowed.
  * *Deviate when:* small or short-lived environments MAY be conda environments created with `--prefix` in
    `WORK/conda/` from a tracked `environment.yml`; the site's own modules MAY be used
    for tools the centre provides (record module names and versions).
* `HPC-ENV-002` **Record the image digest (`sha256sum` of the `.sif`) with every result** (see §7, provenance on the
  cluster); a tag or file name is not enough.
* `HPC-ENV-003` **Redirect every cache to `WORK/cache/`** before building or pulling: `APPTAINER_CACHEDIR`, conda `pkgs_dirs`,
  `PIP_CACHE_DIR`, Nextflow `NXF_HOME` and `NXF_APPTAINER_CACHEDIR` (or `apptainer.cacheDir`). Caches written by
  jobs MUST be writable from compute nodes.
  * `open_run` and `workspace runs execute` warn about each of these variables, and `CONDA_PKGS_DIRS`, that is
    unset or points outside `WORK`.
* `HPC-ENV-004` **GPU jobs run images with `--nv`; the CUDA version of the image MUST be supported by the node
  driver** (check on a test job).

## 4. Jobs

*Read when:* you write, submit, size or restart a Slurm batch script or job array, choose a partition (including
preemptible ones), read `seff` or `sacct`, or work interactively on a cluster.

* `HPC-JOB-001` **Batch scripts are tracked in the repository** (`slurm/` or the workflow manager configuration), take paths and
  parameters as arguments, and start from the template `recipes/hpc/job.slurm`:
  * `#SBATCH --export=NONE` and explicit loading of modules or images inside the script;
  * `set -Eeuo pipefail` and an `ERR` trap that reports the failing line (`CODE-LANG-004`);
  * `--output`/`--error` to `WORK/logs/` with job name and ID (`%x.%j`, arrays `%x.%A_%a`);
  * `--no-requeue` unless the job resumes from checkpoints;
  * thread counts from the allocation (`OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK`, and the tool's own thread option).
  * *Why:* propagating the submission environment makes jobs depend on whatever was loaded in the shell that
    submitted them; automatic requeueing of a job that does not resume restarts it from the beginning and
    overwrites its outputs.
  * *Note:* `--export=NONE` does not start the job from an empty environment. Only `SLURM_*` (and SPANK)
    variables come from the submitting shell, and Slurm then loads the user's login environment on the node, as
    with `--get-user-env` (`--export=NIL` skips that step); what login files set still applies, so the script sets
    what the job needs. Steps started with `srun` inside the job inherit `NONE`: set `SLURM_EXPORT_ENV=ALL` in the
    script before them (or `srun --export=ALL`) so that they receive the environment the script built.
* `HPC-JOB-002` **Resources are requested from measurements**: run once with generous limits on a small input, read `seff` and
  `sacct` (`MaxRSS`, `Elapsed`, CPU efficiency) of completed jobs, then request about 1.2–1.5 times the measured
  peak memory and time. Record the measured values in the job script comments.
  * *Why:* oversized requests wait longer in the queue and waste fair share; undersized ones fail at the end.
* `HPC-JOB-003` **Test before production**: a short run on the test QoS or a reduced input, then the full job.
* `HPC-JOB-004` **Independent tasks use job arrays** with a throttle (`--array=1-500%50`) and one task per sample, not one job per
  sample submitted in a loop.
  * *Why:* an array is submitted, monitored (`squeue` shows its pending tasks on one line) and cancelled
    (`scancel <array ID>`) as one unit, and the scheduler handles thousands of tasks without thousands of separate
    submissions. Each task still counts as a job toward per-user limits such as `MaxJobs` and `MaxSubmitJobs`
    (site profile); the throttle (`%50`) bounds how many tasks run at once.
* `HPC-JOB-005` **Jobs are idempotent and restartable**: each task writes to a temporary name and renames on success, skips work
  whose output already exists and is complete, and never overwrites existing outputs without `--overwrite`
  (`CODE-PROV-005`).
* `HPC-JOB-006` **Preemptible partitions only for jobs that tolerate being killed at any time**: checkpointing jobs or short
  idempotent array tasks.
* `HPC-JOB-007` **Interactive work runs in an allocation** (`salloc`/`srun --pty bash`), never on login nodes.

## 5. Workflow managers

*Read when:* you run Nextflow, Snakemake or an nf-core pipeline on a cluster: launch its controller, set its work
directory, pin versions, write parameter or site configuration files, use Apptainer images, or clean finished runs.

* `HPC-WF-001` **Nextflow, Snakemake or similar submit each step as a job**; the controller process is light but long-lived:
  run it as its own long, low-resource job, or in `tmux`/`screen` on a login node if the site allows it.
* `HPC-WF-002` **Work directory, caches and outputs in `WORK`** (`-w $PROJECT_WORK/work/<pipeline>`); outputs then promoted as in
  §2 (data flow). Use `-resume` after failures instead of restarting from zero.
* `HPC-WF-003` **Pin pipeline and engine versions** (`-r <release>` for nf-core pipelines, the module version of Nextflow). Keep
  three tracked configuration files apart: the site configuration (executor, partition, QoS, container settings), the
  pipeline parameters (`HPC-WF-005`), and the project's configuration of each pipeline (level 2 of
  `CODING_GUIDELINES.md`, `CODE-PIPE-002`). A patched pipeline (level 4) runs from a pinned commit of a fork, never from
  an edited copy in the Nextflow cache (`$NXF_HOME/assets`).
  * *Why:* `nextflow pull` overwrites the cache without warning, and the edit is in no repository.
* `HPC-WF-005` **Pipeline parameters go in a tracked parameters file** (`-params-file params.yaml`), not on the command line.
  * *Why:* the file is the record of the run; and with Nextflow 26, boolean and numeric parameters given on the
    command line reached nf-core schema validation as strings in at least one project, while a YAML file keeps
    their types.
* `HPC-WF-006` **With Apptainer, check that every process uses a prebuilt image.** Some nf-core modules recognise only the
  `singularity` engine and, under `-profile apptainer`, fall back to `docker://` images that are built from layers on
  the fly, which can fail on parallel filesystems; `-profile singularity` (Apptainer provides the `singularity`
  command) selects the prebuilt `.sif` images. Pin individual processes to an image in the site configuration when
  needed.
* `HPC-WF-004` **Clean the work directory of completed runs (`nextflow clean`) once results are promoted.**

## 6. I/O and small files

*Read when:* jobs create many small files, write zarr stores or per-sample outputs, use node-local disk, or many jobs
read the same large input.

* `HPC-IO-001` **Avoid many small files on parallel filesystems**: keep fewer than a few thousand files per directory; pack
  per-sample outputs into archives or single-file formats (HDF5, parquet); use `NODE` for workloads that create
  many temporary files and copy back only the results. A zarr directory store writes one file per chunk: use zarr
  with sharding (zarr format 3, `shards=` in `zarr.create_array`) or in a zip store (`zarr.storage.ZipStore`), with
  chunk and shard shapes matched to access (the chunk is the unit read independently, the shard the unit written
  at once).
  * *Why:* file systems can be slow to store and access many files, files smaller than the block size waste space,
    and sites cap the number of files per user (site profile).
* `HPC-IO-002` **`NODE` directories are created and removed by the job** (`mkdir -p "$PROJECT_NODE"` at the start, cleanup in a
  `trap ... EXIT`), with the job ID in the name; a killed job may leave them behind, so the name must identify them.
* `HPC-IO-003` **Read large inputs sequentially and once per job; avoid many jobs reading the same file from a
  non-parallel filesystem at the same time** (stage it first; §2, data flow).

## 7. Provenance on the cluster

*Read when:* you write a run's manifest, name a run directory, or need to reconstruct how a cluster result was produced.

* `HPC-PROV-001` **Every run directory has a manifest** written by the job or the workflow manager: commit of the repository (and
  whether the tree was clean), parameters, image digest or module versions, Slurm job IDs (and array indices),
  node names, start and end time, and the requested and used resources (`sacct`). The promotion step of
  §2 (data flow) copies it with the results.
  * With `recipes/common/workspace/` the manifest is the run's `provenance.json`: `open_run` and `runs execute`
    record the job, array index, node and image (`PROJECT_IMAGE` and `PROJECT_IMAGE_SHA256`, exported by
    `recipes/hpc/job.slurm`), and `runs seal` adds the `sacct` rows of those jobs.
  * *Why:* a result on a shared cluster depends on the code, the environment and the node it ran on; without the
    manifest none of them can be reconstructed after the scratch area is cleaned.
* `HPC-PROV-002` **Runs are named `YYYYMMDD_<descriptor>` as in `CODE-PROV-003`**; the same name is used in
  `WORK/results/` and in `ARCHIVE/results/`. The commit goes into the manifest, not into the name. A project that
  versions its results with DVC uses the stable paths of `CODE-EXP-003` instead.

## 8. Agents on shared clusters

*Read when:* you, as an agent, run commands on a login node, submit or cancel jobs, use a partition or QoS, delete or
overwrite cluster data, check quotas, or report submitted jobs.

* `HPC-AGENT-001` **MUST NOT run computations on login nodes.** Inspect files, edit, submit, and run light commands only; anything
  that uses noticeable CPU, memory or I/O for more than a few seconds goes into a job. Centres terminate such
  processes and may suspend the account.
* `HPC-AGENT-002` **MUST ask before large submissions, before using an unlisted partition or QoS, and before
  deleting or overwriting anything in `WORK` or `ARCHIVE`** (`CODE-AGENT-004`). A submission is large when it holds
  more than a handful of jobs or a job array larger than the project's agreed threshold; the listed partitions and
  QoS are those in `PROJECT_CONTEXT.md`.
* `HPC-AGENT-003` **Cancel only own jobs, by job ID**; never `scancel -u $USER` without confirmation.
* `HPC-AGENT-004` **Check quotas (size and file count) before jobs that create large outputs, and report usage when it
  exceeds about 80% of a quota.**
  * The site profile names the command in `PROJECT_QUOTA_CMD` (`getquota` on Hyperion), and `workspace session`
    prints its output.
* `HPC-AGENT-005` **Report job IDs, the expected run time and how to monitor them (`squeue`, `sacct`) after
  submitting.**

## 9. What to record in `PROJECT_CONTEXT.md`

*Read when:* you write or update the cluster entries of `PROJECT_CONTEXT.md`: site profile, partitions, images, staging
and promotion rules, off-cluster copies, or thresholds for agents.

1. `HPC-REP-001` **Site profile used and its date; the values of the role roots; partitions and QoS the project may
   use**, including any granted to the group.
2. `HPC-REP-002` **Image names, definition files and digests; modules used.**
3. `HPC-REP-003` **Staging and promotion rules of the project** (which inputs are staged, which outputs are promoted).
4. `HPC-REP-004` **Off-cluster copies of raw data and promoted results.**
5. `HPC-REP-005` **Thresholds for agents** (maximum jobs or array size without confirmation).

## 10. Implementation

*Read when:* you look for the scripts, templates or site files that implement this guide (site roots, storage setup,
staging, promotion, job template), or test them.

| Task | File |
|---|---|
| Role roots of a site (copy to `config/sites/<site>.env`) | `recipes/hpc/sites/local.env`, `recipes/hpc/sites/hyperion.env` |
| Resolve the project root and load the site file (sourced by the scripts below) | `recipes/hpc/load_site.sh` |
| Create role directories and repository links (§1) | `recipes/hpc/setup_storage.sh` |
| Stage raw inputs from `ARCHIVE` to `WORK`, verified against SHA-256 checksums of the source, with a log (§2) | `recipes/hpc/stage.sh` |
| Promote a run from `WORK` to `ARCHIVE`, checked against checksums computed on the run, with a manifest (§2, §7) | `recipes/hpc/promote.sh` |
| Batch job template with `ERR` trap and node-local directory (§4, §6) | `recipes/hpc/job.slurm` |
| Site facts | `hpc_sites/<SITE>.md` (e.g. `hpc_sites/DIPC_HYPERION.md`) |

Tests: `recipes/tests/test_hpc_scripts.py` (temporary directories as role roots; no scheduler needed). The job
template is checked with `shellcheck` only.
