# Infrastructure security notes

The service emits structured request metadata containing method, path, status,
duration and a correlation ID. It does not log request bodies, prompts,
documents, cookies or authorization headers. The formatter redacts common
credential-like fields as a defense in depth measure.

Liveness is public by design. Readiness and operational metrics require a
session identity. Database and Redis failures are represented as degraded
dependency states; cache or broker availability never grants authorization.
The process-local metrics are bounded and are not a replacement for a secured
Prometheus deployment.
