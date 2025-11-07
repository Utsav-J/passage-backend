"""Run the FastAPI app with an ngrok tunnel.

Usage:
    uv run python scripts/run_with_ngrok.py

Environment variables:
    PORT                - Local port to expose (default: 8000)
    HOST                - Host interface for uvicorn (default: 0.0.0.0)
    UVICORN_RELOAD      - Set to "1"/"true" to enable auto-reload (default: false)
    NGROK_AUTHTOKEN     - (Recommended) ngrok auth token for higher limits
    NGROK_REGION        - Optional ngrok region (e.g., "us", "eu")
"""

from __future__ import annotations

import os
import signal
import sys
from contextlib import suppress

from pyngrok import conf, ngrok
import uvicorn


def configure_ngrok() -> None:
    """Apply ngrok configuration from environment variables."""

    authtoken = os.getenv("NGROK_AUTHTOKEN")
    region = os.getenv("NGROK_REGION")

    if authtoken:
        ngrok.set_auth_token(authtoken)

    if region:
        default_conf = conf.get_default()
        default_conf.region = region


def should_reload() -> bool:
    """Return True if the uvicorn reload flag should be enabled."""

    value = os.getenv("UVICORN_RELOAD", "false").lower()
    return value in {"1", "true", "yes"}


def run() -> None:
    port = int(os.getenv("PORT", "8080"))
    host = os.getenv("HOST", "0.0.0.0")

    configure_ngrok()

    print("Starting ngrok tunnel...")
    tunnel = ngrok.connect(port, "http")
    public_url = tunnel.public_url
    print("\n==============================")
    print("Ngrok tunnel established:")
    print(f"  -> {public_url}")
    print("==============================\n")

    # Gracefully close the tunnel when the process receives SIGINT/SIGTERM
    def _close_tunnel(*_: object) -> None:
        with suppress(Exception):
            ngrok.disconnect(public_url)
        with suppress(Exception):
            ngrok.kill()
        sys.exit(0)

    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, _close_tunnel)

    try:
        uvicorn.run(
            "main:app",
            host=host,
            port=port,
            reload=should_reload(),
            log_level="info",
        )
    finally:
        _close_tunnel()


if __name__ == "__main__":
    run()


