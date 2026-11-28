"""
TAANTRIK - Vector-drawn animated robot face (pure OpenCV).
"""

import numpy as np
import cv2
from animation import AnimatedValue, AnimationSystem
from utils import draw_rounded_rect
from config import (
    THEME_COLOR, BACKGROUND_COLOR, EYE_INTERPOLATION_SPEED,
    PUPIL_OFFSET, DEFAULT_EMOTION,
)


# Emotion presets: squint (>0 closes eye), smile (>0 curves mouth up)
_EMOTION_MAP: dict[str, dict[str, float]] = {
    "idle":      {"squint": 0.00, "smile": 0.1},
    "happy":     {"squint": 0.15, "smile": 1.0},
    "excited":   {"squint": -0.1, "smile": 1.2},
    "thinking":  {"squint": 0.30, "smile": 0.2},
    "angry":     {"squint": 0.25, "smile": -0.5},
    "sad":       {"squint": 0.10, "smile": -0.3},
    "confused":  {"squint": 0.15, "smile": 0.0},
    "sleep":     {"squint": 0.85, "smile": 0.1},
    "listening": {"squint": 0.05, "smile": 0.2},
    "speaking":  {"squint": 0.00, "smile": 0.5},
    "charging":  {"squint": 0.50, "smile": 0.3},
}


class RobotFace:
    """Draws and animates the robot face on any OpenCV image."""

    def __init__(self) -> None:
        self.anim = AnimationSystem()
        self.look_x = AnimatedValue(0.0, EYE_INTERPOLATION_SPEED)
        self.look_y = AnimatedValue(0.0, EYE_INTERPOLATION_SPEED)

        self.emotion: str = DEFAULT_EMOTION
        self._target_emotion: str = DEFAULT_EMOTION
        self._transition: float = 1.0

        # speaking animation state
        self._speak_phase: float = 0.0

    # ── public API ──────────────────────────

    def set_emotion(self, emotion: str) -> None:
        if emotion != self._target_emotion:
            self._target_emotion = emotion
            self._transition = 0.0

    def look_at(self, x: float, y: float) -> None:
        self.look_x.set(np.clip(x, -1.0, 1.0))
        self.look_y.set(np.clip(y, -1.0, 1.0))

    def update(self) -> None:
        self.anim.update()
        self.look_x.update()
        self.look_y.update()

        if self._transition < 1.0:
            self._transition = min(1.0, self._transition + 0.05)
            if self._transition >= 1.0:
                self.emotion = self._target_emotion

        # speaking mouth oscillation
        self._speak_phase += 0.15

    def draw(self, img: np.ndarray, x: int, y: int, width: int, height: int) -> None:
        """Render the face into *img* inside the given bounding box."""
        cx = x + width // 2
        cy = y + height // 2

        eye_offset = width // 5
        eye_size = min(width, height) // 8

        lx = float(self.look_x) * eye_size * PUPIL_OFFSET
        ly = float(self.look_y) * eye_size * PUPIL_OFFSET

        blink = self.anim.blink_state
        shape = _EMOTION_MAP.get(self.emotion, _EMOTION_MAP["idle"])
        squint = shape["squint"] + blink
        smile = shape["smile"]

        # ── eyes ──
        self._draw_eye(img, cx - eye_offset, cy - 10, eye_size, lx, ly, squint)
        self._draw_eye(img, cx + eye_offset, cy - 10, eye_size, lx, ly, squint)

        # ── angry brows ──
        if self.emotion == "angry":
            brow_y = cy - 10 - eye_size - 8
            cv2.line(img, (cx - eye_offset - eye_size, brow_y + 8),
                     (cx - eye_offset + eye_size, brow_y), THEME_COLOR, 3, cv2.LINE_AA)
            cv2.line(img, (cx + eye_offset - eye_size, brow_y),
                     (cx + eye_offset + eye_size, brow_y + 8), THEME_COLOR, 3, cv2.LINE_AA)

        # ── mouth ──
        mouth_y = cy + eye_size + 20
        if self.emotion == "speaking":
            mouth_open = abs(np.sin(self._speak_phase)) * 8
            cv2.ellipse(img, (cx, mouth_y), (int(eye_offset * 0.6), int(mouth_open + 2)),
                        0, 0, 360, THEME_COLOR, 2, cv2.LINE_AA)
        elif smile > 0:
            mw = int(eye_offset * 0.8)
            mh = int(12 * smile)
            cv2.ellipse(img, (cx, mouth_y), (mw, mh), 0, 0, 180, THEME_COLOR, 3, cv2.LINE_AA)
        elif smile < 0:
            mw = int(eye_offset * 0.6)
            mh = int(8 * abs(smile))
            cv2.ellipse(img, (cx, mouth_y + mh), (mw, mh), 0, 180, 360, THEME_COLOR, 3, cv2.LINE_AA)

        # ── sleep Zzz ──
        if self.emotion == "sleep":
            t = self.anim.global_time
            for i in range(3):
                phase = (t * 0.8 + i * 0.7) % 2.0
                zx = cx + eye_offset + 20 + int(phase * 20)
                zy = cy - 30 - int(phase * 30)
                sz = 0.4 + phase * 0.3
                alpha = max(0, 1.0 - phase / 2.0)
                col = tuple(int(c * alpha) for c in THEME_COLOR)
                cv2.putText(img, "z", (zx, zy), cv2.FONT_HERSHEY_SIMPLEX,
                            sz, col, 1, cv2.LINE_AA)

    # ── internals ───────────────────────────

    @staticmethod
    def _draw_eye(
        img: np.ndarray,
        cx: int, cy: int,
        size: int,
        lx: float, ly: float,
        squint: float,
    ) -> None:
        h = max(2, int(size * (1.0 - squint)))
        # outer eye
        draw_rounded_rect(img, cx - size, cy - h, cx + size, cy + h, size // 2, THEME_COLOR)
        # pupil
        pupil_r = max(2, int(size * 0.35))
        px = int(cx + lx)
        py = int(cy + ly)
        # clamp pupil inside eye
        px = max(cx - size + pupil_r, min(cx + size - pupil_r, px))
        py = max(cy - h + pupil_r, min(cy + h - pupil_r, py))
        cv2.circle(img, (px, py), pupil_r, BACKGROUND_COLOR, -1, cv2.LINE_AA)
        # highlight
        cv2.circle(img, (px - pupil_r // 3, py - pupil_r // 3),
                   max(1, pupil_r // 3), (255, 255, 255), -1, cv2.LINE_AA)
