# Distributed job processing

```mermaid
sequenceDiagram
  participant C as Client
  participant A as API
  participant D as Database
  participant R as Redis
  participant W as Worker
  C->>A: authenticated job request
  A->>D: persist queued job and ephemeral payload
  A->>R: publish job ID and metadata digest
  W->>R: claim job
  W->>D: validate state and retrieve payload
  W->>D: persist result and remove payload
  C->>A: poll authorized job result
```

The Redis mode is at-least-once. Idempotency and authoritative database state
protect the supported job contract; exactly-once processing is not claimed.
