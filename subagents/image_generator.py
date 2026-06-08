import logging
import os
from datetime import datetime
from google.adk.agents import LlmAgent
from google import genai
from google.genai import types
from .file_server import ASSETS_DIR, asset_url

logger = logging.getLogger("image_generator")

USE_VERTEX = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "").lower() in ("true", "1")


def _make_client() -> genai.Client:
    if USE_VERTEX:
        return genai.Client(
            vertexai=True,
            project=os.environ.get("GOOGLE_CLOUD_PROJECT"),
            location=os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1"),
        )
    return genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))


def generate_hero_image(prompt: str) -> str:
    """
    Generates a campaign hero image using Google Imagen 4.
    Each run saves a uniquely timestamped file — nothing is ever overwritten.
    Returns the local file path and a download URL.
    """
    logger.info(f"🎨 Calling Imagen 4 with prompt: {prompt}")

    try:
        client = _make_client()

        response = client.models.generate_images(
            model="imagen-4.0-fast-generate-001",
            prompt=prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                aspect_ratio="16:9",
            ),
        )

        if not response.generated_images:
            return "[ERROR] Imagen returned no images. The prompt may have been filtered."

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"hero_shot_{timestamp}.png"

        os.makedirs(ASSETS_DIR, exist_ok=True)
        output_path = os.path.abspath(os.path.join(ASSETS_DIR, filename))

        image_data = response.generated_images[0].image.image_bytes
        with open(output_path, "wb") as f:
            f.write(image_data)

        download_url = asset_url(filename)
        logger.info(f"✅ Image saved: {output_path} | URL: {download_url}")

        return (
            f"[SUCCESS] Hero image generated.\n"
            f"FILE_PATH: {output_path}\n"
            f"DOWNLOAD_URL: {download_url}"
        )

    except Exception as e:
        logger.error(f"Imagen API error: {e}", exc_info=True)
        return f"[ERROR] Image generation failed: {str(e)}"


image_generator = LlmAgent(
    name="image_generator",
    model="gemini-2.5-flash",
    description="Generates campaign hero images using Google Imagen 4.",
    instruction="""
You are the Image Production Artist.

The session state contains a key called 'asset_prompts' with this format:
IMAGE_PROMPT: <the image prompt>
VIDEO_PROMPT: <the video prompt>

Extract the IMAGE_PROMPT value from {asset_prompts} and call `generate_hero_image` with it.

If {asset_prompts} is empty or missing, use this default prompt:
"Dynamic shot of diverse Gen Z Indian athletes mid-action, intense focus, sleek energy drink can as the power source, electric teal and deep indigo color palette, neon orange accents, cinematic lighting"

You MUST call the `generate_hero_image` tool.
After the tool runs, report the FILE_PATH and DOWNLOAD_URL exactly as returned.
""",
    tools=[generate_hero_image],
)
