# Explainable AI research

The research explanation endpoint/helper decomposes a lexical Logistic
Regression score into signed TF-IDF/coefficient contributions after DLP
redaction. Rule evidence, statistical features, semantic similarity,
transformer attribution and policy rationale are separate concepts. This
implementation does not treat attention as a complete explanation or claim
causality. Explanations are sanitized and intended to support human review.
