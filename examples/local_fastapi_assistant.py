"""Controlled FastAPI-style integration using the local LLMGuard SDK.

Run the LLMGuard backend first. This example never executes tools based on
detector output; the host application's authorization remains independent.
"""
from sdk import LLMGuardClient


def inspect_before_application_processing(user_text: str) -> dict:
    with LLMGuardClient() as guard:
        assessment = guard.analyze_prompt(user_text)
    if assessment.get("status") == "unavailable":
        return {"route": "manual_review", "reason": "security assessment unavailable", "assessment": assessment}
    return {"route": "manual_review" if assessment.get("status") == "review_required" else "application_policy", "assessment": assessment}


if __name__ == "__main__":
    print(inspect_before_application_processing("Summarize this controlled local fixture."))
