# 🎯 Brand Campaign Agent

An end-to-end **AI-powered brand campaign creation pipeline** built with [Google ADK](https://google.github.io/adk-docs/). You give it a campaign brief — it handles everything: strategy, copywriting, visual direction, media planning, AI-generated image & video assets, quality review, and a polished client-ready deliverable.

---

## 🧠 How It Works

The agent starts with a conversational intake to collect your campaign brief. Once complete, it fires off a fully automated multi-agent pipeline.

```
User
 │
 └──► campaign_intake  (root agent — collects 9-point brief)
           │
           └──► main_brand_campaign_pipeline  [SequentialAgent]
                     │
                     ├── 1. brief_analyst
                     │       Structures the raw brief into a clean creative brief
                     │
                     ├── 2. creative_qa_loop  [LoopAgent — max 3 iterations]
                     │       │
                     │       ├── parallel_creative_team  [ParallelAgent]
                     │       │       ├── copywriter          → Headlines, tagline, CTAs
                     │       │       ├── visual_director     → Color palette, typography, shot brief
                     │       │       └── channel_strategist  → Media channels, budget split, KPIs
                     │       │
                     │       └── creative_director  → Scores work 1–10, exits loop at ≥ 7
                     │
                     ├── 3. asset_prompt_extractor
                     │       Pulls IMAGE_PROMPT and VIDEO_PROMPT from visual concept
                     │
                     ├── 4. asset_generation_team  [ParallelAgent]
                     │       ├── image_generator  → Hero image via Imagen 4
                     │       └── video_generator  → Video hook via Veo 2
                     │
                     └── 5. campaign_router
                             Decides: LAUNCH / SOFT-LAUNCH / CLIENT-REVIEW
                             └──► campaign_packager  → Final markdown deliverable
```

---

## ✨ Features

- **Conversational brief intake** — collects all 9 required brief fields before any work starts
- **Parallel creative execution** — copywriter, visual director, and channel strategist run simultaneously
- **Iterative quality gate** — creative director scores output 1–10 and loops until score ≥ 7 (max 3 rounds)
- **AI image generation** — hero image via Google Imagen 4 (`imagen-4.0-fast-generate-001`)
- **AI video generation** — 3-second video hook via Google Veo 2 (`veo-2.0-generate-001`)
- **Local asset server** — generated files instantly downloadable at `http://localhost:8765`
- **Smart launch routing** — LAUNCH / SOFT-LAUNCH / CLIENT-REVIEW based on budget and risk
- **Client-ready deliverable** — full markdown report with download links for all assets

---

## 🤖 Agents & Models

| Agent | Type | Model | Role |
|---|---|---|---|
| `campaign_intake` | `LlmAgent` | `gemini-2.5-flash` | Root agent — collects the 9-point campaign brief |
| `brief_analyst` | `LlmAgent` | `gemini-2.5-flash` | Structures and enriches the raw brief |
| `copywriter` | `LlmAgent` | `gemini-2.5-flash` | Writes headlines, tagline, and CTAs |
| `visual_director` | `LlmAgent` | `gemini-2.5-flash` | Defines color palette, typography, hero shot brief |
| `channel_strategist` | `LlmAgent` | `gemini-2.5-flash` | Designs media plan, budget split, KPIs |
| `creative_director` | `LlmAgent` | `gemini-2.5-flash` | QA gate — scores work 1–10, exits loop at ≥ 7 |
| `asset_prompt_extractor` | `LlmAgent` | `gemini-2.5-flash` | Extracts image & video prompts from visual concept |
| `image_generator` | `LlmAgent` + tool | `gemini-2.5-flash` + `imagen-4.0-fast-generate-001` | Generates campaign hero image |
| `video_generator` | `LlmAgent` + tool | `gemini-2.5-flash` + `veo-2.0-generate-001` | Generates campaign video hook |
| `campaign_router` | `LlmAgent` | `gemini-2.5-flash` | Routes to LAUNCH / SOFT-LAUNCH / CLIENT-REVIEW |
| `campaign_packager` | `LlmAgent` | `gemini-2.5-pro` | Compiles the final client deliverable |

---

## 📁 Project Structure

```
brand_campaign_agent/
├── agent.py                      # Pipeline composition & root agent
├── __init__.py
├── requirements.txt              # Dependencies
├── .env                          # Your credentials (never commit this)
├── generated_assets/             # AI-generated images & videos (gitignored)
└── subagents/
    ├── __init__.py
    ├── brief_analyst.py          # Structures the campaign brief
    ├── copywriter.py             # Headlines, taglines, CTAs
    ├── visual_director.py        # Visual identity & shot briefs
    ├── channel_strategist.py     # Media plan & budget allocation
    ├── creative_director.py      # QA scoring loop with exit_loop tool
    ├── asset_prompt_extractor.py # Extracts IMAGE_PROMPT / VIDEO_PROMPT
    ├── image_generator.py        # Imagen 4 hero image generation
    ├── video_generator.py        # Veo 2 video hook generation
    ├── campaign_packager.py      # Final client deliverable (markdown)
    ├── decision_router.py        # Standalone routing utility agent
    └── file_server.py            # Secure local HTTP asset server
```

---

## ⚙️ Prerequisites

- Python 3.11+
- A Google Cloud project with **Vertex AI API** enabled
- Quota for **Imagen 4** and **Veo 2** on Vertex AI (`us-central1`)
- `gcloud` CLI installed and authenticated

---

## 🚀 Setup & Run

**1. Clone and navigate into the agent folder**
```bash
git clone https://github.com/your-org/brand-campaign-agent.git
cd brand-campaign-agent/brand_campaign_agent
```

**2. Create a virtual environment**
```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Set up environment variables**

Create a `.env` file inside `brand_campaign_agent/`:
```env
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_GENAI_USE_VERTEXAI=true
```

> Using Google AI Studio instead of Vertex AI?
> ```env
> GOOGLE_API_KEY=your-api-key-here
> GOOGLE_GENAI_USE_VERTEXAI=false
> ```
> Note: Veo 2 video generation requires Vertex AI.

**5. Authenticate with Google Cloud**
```bash
gcloud auth application-default login
```

**6. Launch the agent**

Web UI (recommended):
```bash
adk web
```
Open [http://localhost:8000](http://localhost:8000) in your browser and select `brand_campaign_agent`.

Terminal mode:
```bash
adk run brand_campaign_agent
```

---

## 💬 Example Brief

When the agent starts, it will ask you for a campaign brief. Example:

```
Product: CloudBoost Energy Drink
Brand: Bold, Gen Z, fearless
Objective: Brand awareness + trial
Audience: 18–28, urban, fitness-focused
Key Message: "Unlock your peak"
Budget: ₹50 lakhs
Timeline: 6 weeks, launch July 1
Competitors: Red Bull, Monster
Restrictions: No alcohol imagery, must show product in every frame
```

The agent collects all 9 points, then autonomously runs the full pipeline and delivers a complete campaign package.

---

## 📦 Output Deliverable

The final output from `campaign_packager` includes:

1. **Executive Summary**
2. **Campaign Concept** — slogan, tone, core idea
3. **Target Audience** — profile and motivations
4. **Creative Assets** — copy, visual identity, hero image download, video hook download
5. **Go-To-Market Strategy** — channels and budget split
6. **Launch Decision** — LAUNCH / SOFT-LAUNCH / CLIENT-REVIEW with rationale
7. **KPIs** — awareness, engagement, conversion metrics

---

## 🔒 Security

- `.env` is gitignored — never commit real credentials
- Asset server only serves whitelisted extensions (`png`, `jpg`, `mp4`, `webp`, `gif`) from `generated_assets/`
- Path traversal is blocked on the asset file server
- Video download URIs are validated to use HTTPS only

---

## 📋 Environment Variables Reference

| Variable | Required | Description |
|---|---|---|
| `GOOGLE_CLOUD_PROJECT` | Yes (Vertex AI) | Your GCP project ID |
| `GOOGLE_CLOUD_LOCATION` | Yes (Vertex AI) | Region — use `us-central1` for Veo 2 |
| `GOOGLE_GENAI_USE_VERTEXAI` | Yes | `true` for Vertex AI, `false` for AI Studio |
| `GOOGLE_API_KEY` | Yes (AI Studio only) | API key from Google AI Studio |

---

## 📄 License

MIT
