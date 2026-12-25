#!/bin/bash
# Batch job template (HPC_GUIDELINES.md §4, jobs). Copy to slurm/<name>.slurm and submit from the clone
# root, where logs/ links to WORK/logs (HPC_GUIDELINES.md §1, storage roles).
# Measured on <date> (seff <jobid>): MaxRSS=<...>, Elapsed=<...>, CPU efficiency=<...>
#SBATCH --job-name=example
#SBATCH --partition=general
#SBATCH --qos=test
#SBATCH --cpus-per-task=4
#SBATCH --mem=8G
#SBATCH --time=00:10:00
#SBATCH --output=logs/slurm/%x.%j.out
#SBATCH --error=logs/slurm/%x.%j.err
#SBATCH --export=NONE
#SBATCH --no-requeue
# Arrays: add "#SBATCH --array=1-N%M" and use %x.%A_%a in --output/--error.
set -Eeuo pipefail
trap 'echo "ERROR line ${LINENO}: ${BASH_COMMAND} (exit $?)" >&2' ERR

# --export=NONE drops variables of the submitting shell (Slurm then loads the login environment, as with
# --get-user-env): set the site here. Steps started with srun inherit NONE; before them:
#   export SLURM_EXPORT_ENV=ALL
export PROJECT_SITE="${PROJECT_SITE:-hyperion}"
export PROJECT_ROOT="${SLURM_SUBMIT_DIR}"
# Copy recipes/hpc/ into the project (the Python wheel does not ship HPC shell scripts).
# shellcheck source-path=SCRIPTDIR source=load_site.sh
source "${PROJECT_ROOT}/recipes/hpc/load_site.sh"
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-1}"

# Node-local temporary directory, removed on exit (HPC_GUIDELINES.md §6, I/O and small files).
mkdir -p "${PROJECT_NODE}"
trap 'rm -rf "${PROJECT_NODE}"' EXIT
export TMPDIR="${PROJECT_NODE}"

module load Apptainer
# The image and its digest go to every run's provenance (HPC-ENV-002): open_run and
# `workspace runs execute` read PROJECT_IMAGE and PROJECT_IMAGE_SHA256, which Apptainer passes on.
export PROJECT_IMAGE="images/analysis.sif"
PROJECT_IMAGE_SHA256="$(sha256sum "${PROJECT_IMAGE}" | cut -d' ' -f1)"
export PROJECT_IMAGE_SHA256
echo "job=${SLURM_JOB_ID} node=$(hostname) commit=$(git rev-parse HEAD) image_sha256=${PROJECT_IMAGE_SHA256}"

apptainer exec --bind "${PROJECT_WORK},${PROJECT_NODE}" "${PROJECT_IMAGE}" \
    python -m my_project.cli run --threads "${SLURM_CPUS_PER_TASK}" --out "results/<run>/"
