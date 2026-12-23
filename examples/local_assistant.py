from sdk.llmguard_client import LLMGuardClient

with LLMGuardClient() as guard:
    result=guard.analyze_prompt('Summarize this harmless local fixture.')
    print(result['status'], result.get('policy'))
