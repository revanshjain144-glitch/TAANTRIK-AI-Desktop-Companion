"""
TAANTRIK - Utility helpers
Drawing primitives, math helpers, FPS counter.
"""

import cv2
import numpy as np
import time
from typing import Tuple
from dataclasses import dataclass



def lerp(a: float, b: float, t: float) -> float:
    """Linear interpolation clamped to [0, 1]."""
    return a + (b - a) * max(0.0, min(1.0, t))


def ease_in_out(t: float) -> float:
    """Smooth-step easing."""
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def draw_rounded_rect(
    img: np.ndarray,
    x1: int, y1: int,
    x2: int, y2: int,
    radius: int,
    color: Tuple[int, int, int],
    thickness: int = -1,
) -> None:
    """Draw a rounded rectangle using OpenCV primitives."""
    r = max(0, min(radius, (x2 - x1) // 2, (y2 - y1) // 2))
    # corners
    cv2.ellipse(img, (x1 + r, y1 + r), (r, r), 180, 0, 90, color, thickness)
    cv2.ellipse(img, (x2 - r, y1 + r), (r, r), 270, 0, 90, color, thickness)
    cv2.ellipse(img, (x2 - r, y2 - r), (r, r), 0, 0, 90, color, thickness)
    cv2.ellipse(img, (x1 + r, y2 - r), (r, r), 90, 0, 90, color, thickness)
    # edges
    cv2.rectangle(img, (x1 + r, y1), (x2 - r, y2), color, thickness)
    cv2.rectangle(img, (x1, y1 + r), (x2, y2 - r), color, thickness)


def put_text(
    img: np.ndarray,
    text: str,
    x: int, y: int,
    size: float = 0.6,
    color: Tuple[int, int, int] = (255, 255, 255),
    thickness: int = 1,
    font: int = cv2.FONT_HERSHEY_SIMPLEX,
) -> None:
    """Draw text with a dark outline for readability."""
    cv2.putText(img, text, (x, y), font, size, (0, 0, 0), thickness + 2, cv2.LINE_AA)
    cv2.putText(img, text, (x, y), font, size, color, thickness, cv2.LINE_AA)


def draw_battery_icon(
    img: np.ndarray,
    x: int, y: int,
    percentage: int,
    color: Tuple[int, int, int],
) -> None:
    """Draw a small battery indicator."""
    w, h = 40, 18
    cv2.rectangle(img, (x, y), (x + w, y + h), color, 2)
    cv2.rectangle(img, (x + w, y + 4), (x + w + 4, y + h - 4), color, -1)
    fill_w = int((w - 4) * max(0, min(100, percentage)) / 100)
    bar_color = (0, 200, 0) if percentage > 30 else (0, 0, 255)
    cv2.rectangle(img, (x + 2, y + 2), (x + 2 + fill_w, y + h - 2), bar_color, -1)


class FPSCounter:
    """Rolling-window FPS calculator."""

    def __init__(self, window: float = 0.5):
        self._timestamps: list[float] = []
        self._window = window
        self.fps: float = 0.0

    def update(self) -> float:
        now = time.time()
        self._timestamps.append(now)
        while self._timestamps and now - self._timestamps[0] > self._window:
            self._timestamps.pop(0)
        if len(self._timestamps) > 1:
            self.fps = len(self._timestamps) / (now - self._timestamps[0])
        return round(self.fps, 1)
from dataclasses import dataclass

@dataclass
class Rect:
    x: int
    y: int
    w: int
    h: int

    @property
    def left(self):
        return self.x

    @property
    def top(self):
        return self.y

    @property
    def right(self):
        return self.x + self.w

    @property
    def bottom(self):
        return self.y + self.h
def clamp(value, minimum, maximum):
    return max(minimum, min(value, maximum))
def draw_text(image: np.ndarray, label: str, x: int, y: int,
              size: float = 0.55, color: Tuple[int, int, int] = (255, 255, 255),
              thickness: int = 1) -> None:
    """Wrapper around put_text using clearer argument names."""
    put_text(image, label, x, y, size=size, color=color, thickness=thickness)