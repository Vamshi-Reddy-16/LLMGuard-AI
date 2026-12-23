# Benchmark results

## Independent data

No independent public benchmark was scored in this Phase 7 run. The local environment did not provide a working dataset acquisition API, and the candidate dataset license was not verified for redistribution. `evaluation/external_benchmark_report.json` records this status. The acquisition script requires an operator-reviewed URL, revision, and license and stores downloaded data outside Git.

## Synthetic-v2

The held-out synthetic results remain: Majority macro F1 0.333333, Logistic Regression 0.811765, Linear SVM 1.0, and Multinomial NB 0.546559. The leakage audit found no cross-family duplicate groups but did find repeated within-family variants and label-pure vocabulary, so these results are not external validation.

## Calibration

Sigmoid calibration reported synthetic test Brier score 0.17394, log loss 0.53361, and ECE 0.29412. Threshold selection used validation data; rule weights and SVM scores remain non-probabilistic unless explicitly calibrated.
