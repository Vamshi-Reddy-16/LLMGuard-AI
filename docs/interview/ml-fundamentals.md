# ML fundamentals used in LLMGuard-AI

| Topic | How to explain it in this project |
|---|---|
| TF-IDF | Sparse word/character weighting creates an inspectable lexical baseline. |
| Linear SVM | A margin-based classifier is fast and strong on sparse text features. |
| Logistic regression | Provides a simple linear comparison and score output. |
| Naive Bayes | A probabilistic baseline with a strong independence assumption. |
| DeBERTa | A pretrained contextual classifier used locally with pinned revision. |
| MiniLM | An optional semantic embedding experiment, not an automatic production detector. |
| Precision/recall/F1 | Precision reflects false alarms; recall reflects missed suspicious examples. |
| Calibration | A score is not a probability until validation-based calibration is measured. |
| Leakage | Group-aware splits prevent template families crossing train and test. |
| Bootstrap CI | Resamples paired outcomes to show uncertainty around a metric. |

The reported public benchmark is historical evidence, not a guarantee of real
world security effectiveness.
