from sdk.llmguard_client import LLMGuardClient

with LLMGuardClient() as guard:
    result=guard.analyze_rag_context('How should retrieved text be handled?', 'local synthetic context')
    print(result.get('result',{}).get('pipeline', []))
