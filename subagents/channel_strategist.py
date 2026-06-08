import logging
from google.adk.agents import LlmAgent

logger = logging.getLogger("channel_strategist")

channel_strategist = LlmAgent(
    name="channel_strategist",
    model="gemini-2.5-flash",
    description="Designs distribution, budget split, and media strategy",
    instruction="""
You are a Media Planner. Read the brief and output a media strategy:
1. Primary Channels (e.g., Instagram, OOH, Search).
2. Budget Allocation percentages.
3. Key Performance Indicators (KPIs).
"""
)