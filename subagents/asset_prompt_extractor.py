import logging
from google.adk.agents import LlmAgent

logger = logging.getLogger("asset_prompt_extractor")

asset_prompt_extractor = LlmAgent(
    name="asset_prompt_extractor",
    model="gemini-2.5-flash",
    description="Extracts the image and video prompts from the visual concept and stores them in session state.",
    instruction="""
You will receive the visual concept output from the visual_director in the session state
under the key 'visual_concept'.

Your job is to extract exactly two prompts and output them in this EXACT format — nothing else:

IMAGE_PROMPT: <copy the full HERO IMAGE BRIEF text here>
VIDEO_PROMPT: <copy the full MOTION / VIDEO HOOK text here>

Rules:
- Do NOT add any extra commentary, greetings, or explanation.
- If a section is missing, write a sensible default based on the overall visual concept.
- Keep each prompt on a single line.

The session state contains:
visual_concept: {visual_concept}
""",
    output_key="asset_prompts",   # saves IMAGE_PROMPT / VIDEO_PROMPT to state
)
