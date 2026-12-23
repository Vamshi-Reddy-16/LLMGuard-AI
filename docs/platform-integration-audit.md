# Platform integration audit

## Scope

This audit records the state of the Phase 18 integration work from the
repository and from executable checks. It deliberately separates an
implemented interface from a verified service deployment.

## End-to-end traces

### Offline prompt path — verified

`React/API request -> FastAPI validation -> tenant authorization -> rules and
classical/transformer detector -> policy response -> sanitized persistence` is
the supported default path. The SQLite-backed API and offline detector tests
run without network credentials or model downloads.

### Redis job path — implemented and service-tested in CI

When `LLMGUARD_JOB_MODE=redis`, the API persists a job and a short-lived local
payload, publishes only job metadata and the input digest to Redis, and a
separate `DistributedWorker` claims the job. The worker retrieves the payload
from the shared database, executes the registered handler, persists the result,
and removes the payload. This is at-least-once processing; it is not an
exactly-once guarantee. The service workflow is the authoritative verification
for Redis execution.

### SQLAlchemy/PostgreSQL boundary — partially implemented

`llmguard.database` provides a SQLAlchemy engine and health boundary, and the
service workflow checks a real PostgreSQL connection and transaction rollback.
The mature API repositories still use their SQLite-compatible repository
modules. Therefore `DATABASE_URL` does not yet switch every application query
to PostgreSQL. PostgreSQL application persistence is not claimed as complete.

### MCP — optional real local protocol fixture

The repository contains an optional official Python MCP SDK stdio fixture with
safe local calculator and synthetic document-search tools. CI on Python 3.12
executes the client/server protocol test when the optional SDK is installable.
The application firewall remains the authorization boundary, and the existing
simulation remains the offline fallback. This is not a claim of complete MCP
server interoperability.

### Containers and browser — separate verification gates

Docker image and Terraform validation workflows exist from earlier releases.
Compose runtime and authenticated multi-service workflows require a Docker
runtime and are reported independently. Local Playwright smoke evidence exists
for the application, but it does not by itself prove every authenticated Phase
18 workflow.

## Main findings

1. The default offline path is the most reproducible supported mode.
2. Redis-backed job publication and independent worker consumption now have a
   concrete contract and integration test.
3. Queue messages contain identifiers and digests, not raw prompt contents or
   credentials.
4. PostgreSQL engine connectivity must not be confused with PostgreSQL-backed
   application repositories.
5. Optional MCP protocol tests are isolated from the default Python 3.9
   offline environment.
6. AWS/Terraform files are deployment preparation only; no cloud resource was
   provisioned by this phase.

## Release evidence policy

The final report will mark each capability as `verified`, `implemented but
unverified`, `fallback`, or `blocked`. A configuration file, a skipped test, or
an image build is not treated as runtime evidence.
