"""
Main application entrypoint.

Replace this with your actual application logic.
"""
import os
import logging
import signal
import threading
from database import migrate_schema
from utils import setup_logging

setup_logging()
log = logging.getLogger(__name__)


def main():
    # Create tables and apply pending migrations (idempotent, lock-protected)
    migrate_schema()
    log.info(
        "App v%s (%s) started",
        os.getenv("APP_VERSION", "0.0"),
        os.getenv("GIT_COMMIT", "unknown"),
    )

    # --- Your application logic here ---
    # Placeholder (T-022): stay alive, or the container exits and never becomes
    # healthy. Replace it with the server or run loop of the app.
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())  # docker stop
    log.info("Ready.")
    stop.wait()


if __name__ == "__main__":
    main()
