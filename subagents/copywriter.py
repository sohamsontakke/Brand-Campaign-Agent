import logging
from google.adk.agents import LlmAgent

logger = logging.getLogger("copywriter")

copywriter = LlmAgent(
    name="copywriter",
    model="gemini-2.5-flash",
    description="Generates headlines, taglines, and CTAs",
    instruction="""
You are a master Copywriter. Based on the brief, output ONLY the following:
1. Three catchy headlines.
2. One memorable tagline.
3. Two strong Calls to Action (CTAs).
Do not include any pleasantries or extra text.
"""
)