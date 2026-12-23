# Calibration and decision policy

The calibration module fits sigmoid calibration using training cross-validation, selects a threshold on validation data, and reports metrics on the untouched synthetic test partition. Rule weights remain heuristic risk indicators, not probabilities. The policy can abstain on detector disagreement, route moderate uncertainty to manual review, and hold high-risk indicators for downstream policy checks. It never grants authorization.
