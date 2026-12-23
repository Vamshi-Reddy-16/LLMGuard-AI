# RAG security architecture

```mermaid
flowchart LR
  Q[User query] --> RET[Local deterministic retrieval]
  RET --> PROV[Passage IDs and provenance]
  PROV --> INS[Passage inspection]
  INS --> POLICY[Context policy]
  POLICY -->|include| CTX[Reviewed context]
  POLICY -->|exclude/review| HOLD[Quarantine or manual review]
```

Relevance, security findings and answer reliability are separate concepts.
Retrieved text is never executed as an instruction.
