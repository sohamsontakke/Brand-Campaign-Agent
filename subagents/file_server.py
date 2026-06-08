"""
Lightweight file server that serves the generated_assets directory
over HTTP so ADK web UI can provide real download links.

The server starts once (on first call) and keeps running in a background thread.
All generated assets are accessible at http://localhost:8765/<filename>
"""

import logging
import os
import re
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

logger = logging.getLogger("file_server")

ASSETS_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "generated_assets")
)
FILE_SERVER_PORT = 8765
FILE_SERVER_HOST = "localhost"

_SAFE_FILENAME = re.compile(r"^[a-zA-Z0-9_\-]+\.(png|mp4|jpg|jpeg|gif|webp)$")


class _SafeStaticHandler(BaseHTTPRequestHandler):
    """Serves only whitelisted filenames from ASSETS_DIR. No directory listing."""

    def do_GET(self):
        filename = os.path.basename(self.path.lstrip("/"))

        if not _SAFE_FILENAME.match(filename):
            self.send_error(400, "Invalid filename")
            return

        filepath = os.path.join(ASSETS_DIR, filename)
        # Prevent path traversal
        if not os.path.abspath(filepath).startswith(ASSETS_DIR + os.sep):
            self.send_error(403, "Forbidden")
            return

        if not os.path.isfile(filepath):
            self.send_error(404, "Not found")
            return

        ext = filename.rsplit(".", 1)[-1].lower()
        content_types = {
            "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
            "gif": "image/gif", "webp": "image/webp", "mp4": "video/mp4",
        }
        content_type = content_types.get(ext, "application/octet-stream")

        with open(filepath, "rb") as f:
            data = f.read()

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Content-Disposition", f"attachment; filename=\"{filename}\"")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):  # noqa: A002
        pass  # suppress per-request console noise


class _FileServer:
    """Encapsulates server state to avoid mutable globals."""

    def __init__(self):
        self._started = False
        self._lock = threading.Lock()

    def ensure_running(self) -> str:
        with self._lock:
            if not self._started:
                os.makedirs(ASSETS_DIR, exist_ok=True)
                try:
                    server = HTTPServer((FILE_SERVER_HOST, FILE_SERVER_PORT), _SafeStaticHandler)
                    thread = threading.Thread(target=server.serve_forever, daemon=True)
                    thread.start()
                    self._started = True
                    logger.info(
                        f"📡 Asset file server started at "
                        f"http://{FILE_SERVER_HOST}:{FILE_SERVER_PORT}"
                    )
                except OSError:
                    self._started = True
                    logger.info("📡 Asset file server already running.")
        return f"http://{FILE_SERVER_HOST}:{FILE_SERVER_PORT}"


_server = _FileServer()


def ensure_server_running() -> str:
    return _server.ensure_running()


def asset_url(filename: str) -> str:
    """Return the full download URL for a file in the assets directory."""
    base = ensure_server_running()
    return f"{base}/{filename}"
