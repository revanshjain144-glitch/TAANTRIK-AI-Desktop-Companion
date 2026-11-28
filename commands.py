"""
TAANTRIK - Gesture and command definitions.
"""

from enum import Enum


class GestureName(str, Enum):
    NONE = "NONE"

    FORWARD = "FORWARD"
    BACKWARD = "BACKWARD"
    LEFT = "LEFT"
    RIGHT = "RIGHT"
    STOP = "STOP"

    OPEN_PALM = "OPEN_PALM"
    CLOSED_FIST = "CLOSED_FIST"

    THUMBS_UP = "THUMBS_UP"
    VICTORY = "VICTORY"
    ROCK = "ROCK"
    POINTING = "POINTING"

    CONFUSED = "CONFUSED"


GESTURE_TO_COMMAND = {
    GestureName.FORWARD: "FORWARD",
    GestureName.BACKWARD: "BACKWARD",
    GestureName.LEFT: "LEFT",
    GestureName.RIGHT: "RIGHT",
    GestureName.STOP: "STOP",

    GestureName.OPEN_PALM: "STOP",
    GestureName.CLOSED_FIST: "STOP",

    GestureName.THUMBS_UP: "STOP",
    GestureName.VICTORY: "STOP",
    GestureName.ROCK: "STOP",
    GestureName.POINTING: "STOP",
    GestureName.CONFUSED: "STOP",
}


COMMAND_TO_EMOTION = {
    "FORWARD": "excited",
    "BACKWARD": "thinking",
    "LEFT": "listening",
    "RIGHT": "listening",
    "STOP": "idle",
}


def gesture_to_command(gesture):
    return GESTURE_TO_COMMAND.get(gesture, "NONE")


def command_to_emotion(command):
    return COMMAND_TO_EMOTION.get(command, "idle")