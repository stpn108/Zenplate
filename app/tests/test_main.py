"""The placeholder entry point keeps its container alive (T-022)."""
import os
import signal
import threading
import time

import main


def test_main_runs_until_docker_stops_it(monkeypatch):
    """Bug: main() returned at once, so a fresh project never became healthy."""
    monkeypatch.setattr(main, "migrate_schema", lambda: None)
    handler = signal.getsignal(signal.SIGTERM)
    docker_stop = threading.Timer(0.5, os.kill, (os.getpid(), signal.SIGTERM))
    start = time.monotonic()
    docker_stop.start()
    try:
        main.main()
    finally:
        docker_stop.cancel()
        signal.signal(signal.SIGTERM, handler)
    assert time.monotonic() - start >= 0.5
