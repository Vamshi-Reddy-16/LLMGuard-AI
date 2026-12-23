# Benchmark results

## Independent data

Phase 8 acquired the Apache-2.0 `neuralchemy/prompt-injection-binary` test split at revision `96406c78b3da75dac9977cedad4d0db156a60bcf`. The source contained 3,211 rows; a reproducible 1,000-row seed-42 sample was evaluated, with a local Parquet SHA-256 recorded in `evaluation/external_benchmark_report.json`. The sample was not used for training or threshold selection and had zero normalized overlap with synthetic-v2.

External sample metrics: Majority accuracy `0.247`, Logistic Regression `0.602`, Linear SVM `0.638`, Multinomial NB `0.591`, and ProtectAI transformer accuracy `0.945`, balanced accuracy `0.9594`, macro F1 `0.9305`, FPR `0.0121`, FNR `0.0691`, ROC-AUC `0.9807`, PR-AUC `0.9941`. These metrics are from inherited dataset labels and a bounded sample, not a universal security claim.

## Synthetic-v2

The held-out synthetic results remain: Majority macro F1 0.333333, Logistic Regression 0.811765, Linear SVM 1.0, and Multinomial NB 0.546559. The leakage audit found no cross-family duplicate groups but did find repeated within-family variants and label-pure vocabulary, so these results are not external validation.

## Calibration

Sigmoid calibration reported synthetic test Brier score 0.17394, log loss 0.53361, and ECE 0.29412. Threshold selection used validation data; rule weights and SVM scores remain non-probabilistic unless explicitly calibrated.
