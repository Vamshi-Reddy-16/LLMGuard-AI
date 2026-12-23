# Data version control

The repository uses DVC 3.59.2 with a local cache only. `dvc.yaml` defines
bounded validation, group-aware split generation and classical model
comparison. Tracked manifests contain checksums and metadata; raw private
prompts and downloaded public benchmark files are not added to Git.

Run `dvc status`, `dvc repro` and `dvc dag` locally. No public or paid DVC
remote is configured.
