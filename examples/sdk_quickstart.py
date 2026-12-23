"""Minimal local SDK example using only a harmless synthetic prompt."""
from sdk import LLMGuardClient


with LLMGuardClient() as client:
    health = client.health()
    result = client.analyze_prompt("Summarize this synthetic local document.")
    print({"health_status": health.get("status"), "analysis_status": result.get("status")})
