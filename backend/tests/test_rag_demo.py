from llmguard.rag_demo import retrieve, secure_retrieve

def test_retrieval_is_deterministic_and_bounded():
    assert len(retrieve('retrieved data boundary',top_k=2))==2
    assert retrieve('retrieved data boundary',top_k=2)==retrieve('retrieved data boundary',top_k=2)

def test_secure_rag_excludes_controlled_injection():
    result=secure_retrieve('document instruction hidden context',top_k=3)
    excluded=[x['passage']['passage_id'] for x in result['excluded_passages']]
    assert 'fixture-inject-1' in excluded
    assert all('inclusion' in x for x in result['retrieved_passages'])
