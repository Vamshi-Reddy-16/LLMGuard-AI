# Semantic classification

The optional `EmbeddingProvider` targets the Apache-2.0 licensed
`sentence-transformers/all-MiniLM-L6-v2` model, but standard CI does not
download weights. In this local Phase 16 run, the pinned revision
`1110a243fdf4706b3f48f1d95db1a4f5529b4d41` loaded successfully on CPU, produced
384-dimensional normalized finite embeddings, and was evaluated on the grouped
synthetic-v2 test partition. Results are stored in
`reports/embedding-evaluation.json`; they are not independent-benchmark
results. The provider is separate from production authorization.
