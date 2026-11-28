"""
TAANTRIK - Owner message manager.
"""

import time
from config import OWNER_NAME, ROBOT_NAME


class Owner:
    """Manages the scrolling status / greeting message."""

    def __init__(self) -> None:
        self.name: str = OWNER_NAME
        self._message: str = ""
        self._expiry: float = 0.0
        self._queue: list[tuple[str, float]] = []

    def say(self, message: str, duration: float = 4.0) -> None:
        """Queue a message to display for *duration* seconds."""
        self._queue.append((message, duration))
        if not self._message:
            self._advance()

    def get_message(self) -> str:
        if self._message and time.time() > self._expiry:
            self._advance()
        return self._message or "Waiting for your command"

    # ── internals ───────────────────────────

    def _advance(self) -> None:
        if self._queue:
            msg, dur = self._queue.pop(0)
            self._message = msg
            self._expiry = time.time() + dur
        else:
            self._message = ""
