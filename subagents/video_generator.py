import logging
import os
import time
from datetime import datetime
from urllib.parse import urlparse
from google.adk.agents import LlmAgent
from google import genai
from google.genai import types
from .file_server import ASSETS_DIR, asset_url

logger = logging.getLogger("video_generator")

USE_VERTEX = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "").lower() in ("true", "1")


def _make_client() -> genai.Client:
    if USE_VERTEX:
        return genai.Client(
            vertexai=True,
            project=os.environ.get("GOOGLE_CLOUD_PROJECT"),
            location=os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1"),
        )
    return genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))


def _download_video(uri: str, output_path: str) -> None:
    """Downloads video from a validated HTTPS URI using requests."""
    parsed = urlparse(uri)
    if parsed.scheme != "https":
        raise ValueError(f"Rejected non-HTTPS URI scheme: {parsed.scheme!r}")

    import requests  # imported here to keep top-level deps minimal
    response = requests.get(uri, timeout=120, stream=True)
    response.raise_for_status()
    with open(output_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)


def _poll_operation(client, operation, max_wait: int = 360, interval: int = 15):
    elapsed = 0
    while not operation.done:
        if elapsed >= max_wait:
            raise TimeoutError("Video generation timed out after 6 minutes.")
        time.sleep(interval)
        elapsed += interval
        operation = client.operations.get(operation)
        logger.info(f"Still generating... ({elapsed}s elapsed)")
    return operation


def generate_video_hook(prompt: str) -> str:
    """
    Generates a campaign video hook using Google Veo.
    Saves the file locally and serves it via the localhost file server.
    """
    logger.info("Calling Veo with prompt (length=%d)", len(prompt))

    try:
        client = _make_client()
        model = "veo-2.0-generate-001"
        logger.info("Using model: %s | Vertex AI: %s", model, USE_VERTEX)

        operation = client.models.generate_videos(
            model=model,
            prompt=prompt,
            config=types.GenerateVideosConfig(
                aspect_ratio="16:9",
                number_of_videos=1,
            ),
        )

        logger.info("Veo job started. Polling for completion...")
        operation = _poll_operation(client, operation)

        if hasattr(operation, "error") and operation.error:
            return f"[ERROR] Veo generation failed: {operation.error}"

        generated_videos = operation.result.generated_videos
        if not generated_videos:
            return "[ERROR] Veo returned no videos."

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"video_hook_{timestamp}.mp4"
        os.makedirs(ASSETS_DIR, exist_ok=True)
        output_path = os.path.abspath(os.path.join(ASSETS_DIR, filename))

        video = generated_videos[0].video

        if video.video_bytes:
            with open(output_path, "wb") as f:
                f.write(video.video_bytes)
            logger.info("Saved from video_bytes")

        elif video.uri:
            logger.info("Downloading from URI (scheme will be validated)")
            _download_video(video.uri, output_path)
            logger.info("Saved from URI download")

        else:
            return "[ERROR] Veo returned a video with no bytes and no URI."

        download_url = asset_url(filename)
        logger.info("Video saved locally: %s", filename)

        return (
            f"[SUCCESS] Video hook generated.\n"
            f"FILE_PATH: {output_path}\n"
            f"DOWNLOAD_URL: {download_url}"
        )

    except TimeoutError as e:
        return f"[ERROR] {e}"
    except Exception as e:
        logger.error("Veo API error: %s", e, exc_info=True)
        return f"[ERROR] Video generation failed: {type(e).__name__}"


video_generator = LlmAgent(
    name="video_generator",
    model="gemini-2.5-flash",
    description="Generates the campaign video hook using Google Veo, saved locally.",
    instruction="""
You are the Video Motion Designer.

The session state contains a key called 'asset_prompts' with this format:
IMAGE_PROMPT: <the image prompt>
VIDEO_PROMPT: <the video prompt>

Extract the VIDEO_PROMPT value from {asset_prompts} and call `generate_video_hook` with it.

If {asset_prompts} is empty or missing, use this default prompt:
"3-second rapid-fire montage of high-energy athletes in action, culminating in a powerful grip on a product with electrical surge graphics overlay, cinematic, vibrant"

You MUST call the `generate_video_hook` tool. Note: video generation takes 2-4 minutes.
After the tool runs, report the FILE_PATH and DOWNLOAD_URL exactly as returned.
""",
    tools=[generate_video_hook],
)
