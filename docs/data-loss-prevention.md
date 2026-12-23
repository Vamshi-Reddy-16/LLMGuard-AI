# Data-loss prevention

The local DLP layer detects likely emails, phone numbers, JWT-like values,
private-key markers, common synthetic API-key formats and password fields. It
returns categories, rule IDs, character positions and safe replacements; it
does not return matched values or verify them against external services.

`POST /api/v1/privacy/inspect` requires a human session. Raw matches are not
persisted by the inspector. Results are suspected sensitive data, not proof of
a live credential.
