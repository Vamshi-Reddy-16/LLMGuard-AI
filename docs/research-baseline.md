# Research baseline

The stored external report contains 3,211 evaluated rows from
`neuralchemy/prompt-injection-binary`. It reports ProtectAI DeBERTa accuracy
0.948303 and macro F1 0.935129; the stored OR ensemble reports accuracy
0.952040 and macro F1 0.939562. These are historical measured artifacts, not
new experiments in Phase 15.

The stored synthetic classical report uses a 128-example grouped fixture. Its
Linear SVM reaches 1.0 on that small held-out partition, which is consistent
with templated, label-pure vocabulary and is not evidence of production
generalization. The majority result in the external report is a descriptive
evaluation-set comparator, not a trainable model selected using test labels.
