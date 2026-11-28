"""
TAANTRIK - Speech / message system.
Provides contextual AI messages.
"""

import random


_GREETINGS = [
    "Nice to see you!",
    "Have a great day!",
    "Ready when you are!",
    "Let's go!",
]

_GESTURE_MESSAGES = {
    "FORWARD":   "Moving Forward",
    "BACKWARD":  "Moving Backward",
    "LEFT":      "Turning Left",
    "RIGHT":     "Turning Right",
    "STOP":      "Stopping",
    "THUMBS_UP": "Awesome!",
    "VICTORY":   "Victory!",
    "OPEN_PALM": "Open Palm detected",
}


class SpeechManager:
    """Returns contextual messages for the dashboard."""

    @staticmethod
    def greeting() -> str:
        return random.choice(_GREETINGS)

    @staticmethod
    def gesture_message(gesture: str) -> str:
        return _GESTURE_MESSAGES.get(gesture, f"Gesture: {gesture}")

    @staticmethod
    def connection_msg(connected: bool) -> str:
        return "ESP32 Connected" if connected else "ESP32 Disconnected"

    @staticmethod
    def touch_msg() -> str:
        return "Thank you Revansh"
