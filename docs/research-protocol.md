# Research protocol

## Objectives and questions

This protocol studies lexical, semantic and transformer-based prompt-injection
risk classification while keeping authorization deterministic. RQ1–RQ6 cover
cross-source generalization, semantic representations, calibration/review cost,
controlled language variation, runtime trade-offs and reviewer usefulness.

## Experimental discipline

Synthetic-v2 is used for development. The neuralchemy/prompt-injection-binary
test partition is treated as independent and is never used for training,
threshold selection or stacking. Group-aware splits, fixed seeds, provenance,
content hashes and untouched final tests are mandatory. Results report sample
counts, dataset versions, latency and limitations. A detector score is not a
probability unless calibrated on validation data, and no model result grants
authorization.

## Metrics and limitations

Accuracy, balanced accuracy, precision, recall, macro F1, MCC, FPR/FNR,
ROC-AUC, PR-AUC, calibration error and latency are reported where valid.
Bootstrap intervals require a sufficiently sized eligible partition. Public
benchmark overlap with pretrained model training data is unknown. Controlled
fixture results are not evidence of real-world security effectiveness.
