# Semantic classification

The optional `EmbeddingProvider` targets the licensed
`sentence-transformers/all-MiniLM-L6-v2` model, but standard CI does not
download weights and this phase does not claim measured embedding performance
unless the model is explicitly acquired and evaluated. The provider reports
availability honestly, uses CPU and normalized embeddings, and is separate from
production authorization.
