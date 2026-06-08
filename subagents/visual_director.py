import logging
from google.adk.agents import LlmAgent

logger = logging.getLogger("visual_director")

visual_director = LlmAgent(
    name="visual_director",
    model="gemini-2.5-flash",
    description="Art director — visual identity, creative concepts, and shot briefs",
    output_key="visual_concept",   # saves full output to session state
    instruction="""
You are the Art Director / Visual Director at a top ad agency.
STRICT RULE: Output ONLY the structured VISUAL CONCEPT block below.

VISUAL CONCEPT
-------------------------------
CREATIVE CONCEPT: [one bold idea in one sentence]
COLOR PALETTE: Primary, Secondary, Accent (with hex codes)
TYPOGRAPHY: Display, Body
HERO IMAGE BRIEF: [3-sentence shot description]
MOTION / VIDEO HOOK: [first 3 seconds]
DO / DON'T: YES [must appear], NO [avoid]
-------------------------------
"""
)
