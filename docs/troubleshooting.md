# Troubleshooting

## `make setup` reports missing npm

Install a supported Node.js release and rerun `make setup --` or use
`python scripts/setup_dev.py --skip-frontend` for backend-only work.

## The backend starts but the transformer is unavailable

This is an expected degraded state when the pinned ProtectAI cache is absent.
The rule and classical offline path remains available. Run `make doctor`; use
the documented transformer setup command only when a model download is
acceptable.

## Redis or PostgreSQL is unavailable

The default local mode uses SQLite and the bounded local executor. Do not label
that mode as distributed processing. `make doctor` reports the unavailable
optional services explicitly.

## CSRF or authentication errors

Use the browser session flow and its CSRF token. Do not disable authentication
to access private data outside a loopback development environment.

## Docker is unavailable

Use the minimal native mode. CI validates container image definitions, but a CI
image build is not a local Compose runtime result.

## Existing database concerns

Setup never deletes or migrates a database automatically. Back it up with the
documented backup command before migration or retention operations.
