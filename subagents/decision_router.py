import logging
from google.adk.agents import LlmAgent

logger = logging.getLogger("decision_router")

decision_router = LlmAgent(
    name="decision_router",
    model="gemini-2.5-flash",
    description="Routes approved campaigns based on budget and risk",
    instruction="""
You are the Strategy Partner. Decide the launch path based on the campaign details.
STRICT RULE: Output ONLY one of the following exact words:
LAUNCH (for standard campaigns)
SOFT-LAUNCH (for niche or high-risk campaigns)
CLIENT-REVIEW (for massive budgets or sensitive topics)
"""
)