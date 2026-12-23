# Database architecture

SQLite is the verified application persistence mode for local development.
`llmguard.database` provides a SQLAlchemy engine/health boundary and PostgreSQL
service tests, but the mature route repositories remain SQLite-specific. This
is a deliberate documented limitation rather than an unverified portability
claim.

```mermaid
erDiagram
  ORGANIZATION ||--o{ MEMBERSHIP : has
  ORGANIZATION ||--o{ PROJECT : owns
  PROJECT ||--o{ SCAN : contains
  PROJECT ||--o{ JOB : contains
  PROJECT ||--o{ AGENT : contains
  AGENT ||--o{ APPROVAL : requests
```
