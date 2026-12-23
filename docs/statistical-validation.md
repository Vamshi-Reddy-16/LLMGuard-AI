# Statistical validation

`compare_row_predictions.py` consumes sanitized prediction rows containing only
sample hashes, labels and detector outputs. It produces bootstrap accuracy
intervals, detector agreement and continuity-corrected McNemar descriptive
statistics. It does not claim significance without a predeclared threshold or
fresh independence; the public benchmark remains an exploratory evaluation
after prior model development.
