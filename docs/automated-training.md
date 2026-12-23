# Automated training

`train_candidate.py` runs eight bounded Optuna trials on the synthetic-v2
training/validation partitions. The independent benchmark test labels are not
accessed. Trial history and the selected development configuration are written
to `reports/optuna-training.json`; this does not imply that the candidate is
ready for activation.
