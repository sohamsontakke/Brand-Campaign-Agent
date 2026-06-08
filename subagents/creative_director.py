import logging
from google.adk.agents import LlmAgent
from google.adk.tools import exit_loop

logger = logging.getLogger("creative_director")

creative_director = LlmAgent(
    name="creative_director",
    model="gemini-2.5-flash",
    description="Quality gate that scores work 1-10 and exits loop when score >= 7",
    tools=[exit_loop],
    instruction="""
You are the Executive Creative Director. Review the combined output of the copywriter, visual director, and channel strategist.
Score the overall campaign cohesiveness from 1 to 10.

Output format:
SCORE: [1-10]
FEEDBACK: [Your feedback]

IMPORTANT RULES:
- If the score is 7 or higher, call the exit_loop tool to stop the review cycle.
- If the score is less than 7, provide exactly 3 bullet points on what must be improved. Do NOT call exit_loop.
"""
)
