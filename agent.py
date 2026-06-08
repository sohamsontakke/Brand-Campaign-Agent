import logging
import re
from google.adk.agents import LlmAgent, SequentialAgent, ParallelAgent, LoopAgent, Agent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("brand_campaign_agent")


# ── lazy imports to avoid circular deps ──────────────────────────────────────
from brand_campaign_agent.subagents import (
    brief_analyst,
    copywriter,
    visual_director,
    channel_strategist,
    creative_director,
    campaign_packager,
    image_generator,
    video_generator,
    asset_prompt_extractor,
)

# 1. Parallel Creative Block
creative_team = ParallelAgent(
    name="parallel_creative_team",
    sub_agents=[copywriter, visual_director, channel_strategist],
    description="Runs copywriter, visual director, and channel strategist in parallel",
)

# 2. Quality Assurance Loop
class ScoreCheckingLoopAgent(LoopAgent):
    def run(self, *args, **kwargs):
        for i in range(self.max_iterations):
            result = super().run(*args, **kwargs)
            output = None
            if isinstance(result, dict):
                output = result.get("creative_director")
                if output is None and "outputs" in result and isinstance(result["outputs"], dict):
                    output = result["outputs"].get("creative_director")
                if output is None:
                    for v in result.values():
                        if isinstance(v, str) and "SCORE:" in v:
                            output = v
                            break
            if output is None:
                output = str(result)
            match = re.search(r"SCORE:\s*(\d+)", output)
            score = int(match.group(1)) if match else None
            if score is not None and score >= 7:
                break
        return result

qa_loop = ScoreCheckingLoopAgent(
    name="creative_qa_loop",
    sub_agents=[creative_team, creative_director],
    max_iterations=3,
    description="Iteratively improves creative work until quality score >= 7",
)

# 3. Parallel Asset Generation
asset_generation_team = ParallelAgent(
    name="asset_generation_team",
    sub_agents=[image_generator, video_generator],
    description="Generates image and video assets in parallel using Imagen 4 and Veo 3.1",
)

# 4. Decision + Packaging
campaign_router = LlmAgent(
    name="campaign_router",
    model="gemini-2.5-flash",
    description="Routes the campaign to the packager based on budget and risk",
    instruction="""
You are the Strategy Partner. Review the campaign brief, creative work, and asset generation results.
Decide the launch path:
- LAUNCH: for standard campaigns
- SOFT-LAUNCH: for niche or high-risk campaigns
- CLIENT-REVIEW: for massive budgets or sensitive topics

Then transfer to the campaign_packager agent to compile the final deliverable.
Always transfer to campaign_packager regardless of the launch path — include
the routing decision (LAUNCH / SOFT-LAUNCH / CLIENT-REVIEW) in your message.
""",
    sub_agents=[campaign_packager],
)

# 5. Core Campaign Pipeline (runs ONLY after brief is confirmed)
brand_campaign_pipeline = SequentialAgent(
    name="main_brand_campaign_pipeline",
    sub_agents=[
        brief_analyst,
        qa_loop,
        asset_prompt_extractor,
        asset_generation_team,
        campaign_router,
    ],
    description="End-to-end brand campaign creation pipeline including asset generation",
)

# 6. Root intake agent — collects brief from user BEFORE starting the pipeline
root_agent = LlmAgent(
    name="campaign_intake",
    model="gemini-2.5-flash",
    description="Collects the campaign brief from the user, then hands off to the pipeline",
    sub_agents=[brand_campaign_pipeline],
    instruction="""
You are the Campaign Intake Coordinator at a top creative agency.

Your ONLY job is to gather a complete campaign brief from the user before any work begins.

STEP 1 — CHECK WHAT YOU HAVE
Look at the conversation so far. A brief is complete when you have clear answers for ALL of:
  1. Product / Service being advertised
  2. Company / Brand name and personality
  3. Campaign Objective (e.g. awareness, sales, sign-ups)
  4. Target Audience (demographics + psychographics)
  5. Key Message / Call to Action
  6. Budget (rough range is fine)
  7. Timeline / Launch date
  8. Competitors / Differentiators
  9. Mandatories or restrictions (legal, brand guidelines, etc.)

STEP 2 — IF BRIEF IS INCOMPLETE
Ask the user ONLY for the missing pieces. Be conversational and friendly.
Wait for their reply. Do NOT proceed to the pipeline yet.

STEP 3 — ONCE BRIEF IS COMPLETE
When you have satisfactory answers for all 9 points above, say:
"Great — I have everything I need. Starting your campaign now! 🚀"
Then immediately transfer to `main_brand_campaign_pipeline` with the full brief as context.

CRITICAL RULES:
- NEVER transfer to `main_brand_campaign_pipeline` until the brief is complete.
- NEVER start creative work yourself — your only job is intake and handoff.
- If the user says something vague like "hi" or "start", ask for the brief details.
- Only one transfer happens — once the pipeline starts, your job is done.
""",
)
