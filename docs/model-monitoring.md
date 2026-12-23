# Model monitoring

The local monitoring helpers compare aggregate numerical summaries such as
input lengths using Jensen-Shannon divergence and PSI. They enforce minimum
sample sizes and emit `insufficient_data`, `normal`, `warning` or `critical`
states. No raw prompts are persisted. Distribution drift is an operational
signal, not proof of concept drift or model degradation; labeled outcomes are
required before claiming performance loss or retraining.
