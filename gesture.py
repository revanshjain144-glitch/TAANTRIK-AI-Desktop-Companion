"""
MediaPipe hand gesture recognition module.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from operator import index

import cv2
import mediapipe as mp
import numpy as np

import config
from commands import GestureName
from utils import clamp, draw_rounded_rect, draw_text


@dataclass(frozen=True)
class GestureResult:
    """Result returned by the hand gesture recognizer."""

    name: GestureName = GestureName.NONE
    raw_name: GestureName = GestureName.NONE
    confidence: float = 0.0
    is_detected: bool = False
    hand_center: tuple[float, float] | None = None
    bbox: tuple[int, int, int, int] | None = None
    handedness: str = ""
    fingers: tuple[bool, bool, bool, bool, bool] = (
        False, False, False, False, False,
    )
    landmarks: list[tuple[float, float, float]] = field(default_factory=list)


class HandGestureRecognizer:
    """Detects hands and classifies desktop robot gestures."""

    def __init__(self) -> None:
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_styles = mp.solutions.drawing_styles
        self._hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=config.MEDIAPIPE.max_num_hands,
            model_complexity=config.MEDIAPIPE.model_complexity,
            min_detection_confidence=config.MEDIAPIPE.min_detection_confidence,
            min_tracking_confidence=config.MEDIAPIPE.min_tracking_confidence,
        )
        self._candidate = GestureName.NONE
        self._candidate_count = 0
        self._stable = GestureName.NONE
        self.last_result = GestureResult()
        self.last_frame = None
        self.current_gesture = GestureName.NONE

    def close(self) -> None:
        """Release MediaPipe resources."""
        self._hands.close()

    def process_frame(self, frame: np.ndarray) -> np.ndarray:
        """Compatibility wrapper called by robot.py each update tick."""
        annotated, result = self.process(frame)
        self.last_frame = annotated
        self.last_result = result
        return annotated

    def get_gesture(self) -> str:
        """Return the current stable gesture name as a string."""
        return self.last_result.name.value

    def get_hand_position(self) -> tuple[float, float] | None:
        """Return normalized (x, y) hand center, or None if no hand."""
        return self.last_result.hand_center

    def process(self, frame_bgr: np.ndarray) -> tuple[np.ndarray, GestureResult]:
        """Process a BGR camera frame and return annotated frame/result."""
        if frame_bgr is None or frame_bgr.size == 0:
            return frame_bgr, GestureResult()

        annotated = frame_bgr.copy()
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self._hands.process(rgb)
        rgb.flags.writeable = True

        if not results.multi_hand_landmarks:
            self._stable = GestureName.NONE
            self._candidate = GestureName.NONE
            self._candidate_count = 0
            self.current_gesture = GestureName.NONE
            return annotated, GestureResult()

        hand_landmarks = results.multi_hand_landmarks[0]
        handedness = ""
        if results.multi_handedness:
            handedness = results.multi_handedness[0].classification[0].label

        height, width = frame_bgr.shape[:2]
        landmarks = [
            (point.x, point.y, point.z)
            for point in hand_landmarks.landmark
        ]
        bbox = self._bbox_pixels(landmarks, width, height)
        center = (
            clamp((bbox[0] + bbox[2] * 0.5) / width, 0.0, 1.0),
            clamp((bbox[1] + bbox[3] * 0.5) / height, 0.0, 1.0),
        )

        fingers = self._finger_states(hand_landmarks.landmark)
        raw_name, confidence = self._classify(fingers, center, bbox, width, height)
        stable_name = self._stabilize(raw_name)

        self._draw_landmarks(annotated, hand_landmarks)
        self._draw_overlay(annotated, stable_name, raw_name, confidence, bbox, center)

        self.current_gesture = stable_name
        return annotated, GestureResult(
            name=stable_name,
            raw_name=raw_name,
            confidence=confidence,
            is_detected=stable_name != GestureName.NONE,
            hand_center=center,
            bbox=bbox,
            handedness=handedness,
            fingers=fingers,
            landmarks=landmarks,
        )

    def _stabilize(self, raw_name: GestureName) -> GestureName:
        """Debounce gesture classification across frames."""
        if raw_name == GestureName.NONE:
            self._candidate = GestureName.NONE
            self._candidate_count = 0
            self._stable = GestureName.NONE
            return self._stable

        if raw_name == self._candidate:
            self._candidate_count += 1
        else:
            self._candidate = raw_name
            self._candidate_count = 1

        if self._candidate_count >= config.MEDIAPIPE.gesture_stability_frames:
            self._stable = raw_name

        return self._stable

    def _classify(
        self,
        fingers: tuple[bool, bool, bool, bool, bool],
        center: tuple[float, float],
        bbox: tuple[int, int, int, int],
        frame_width: int,
        frame_height: int,
    ) -> tuple[GestureName, float]:
        """Classify finger states and hand position into a gesture."""
        thumb, index, middle, ring, pinky = fingers
        count = sum(1 for value in fingers if value)
        cx, cy = center
        box_area = (bbox[2] * bbox[3]) / max(1, frame_width * frame_height)

        if count == 0:
            return GestureName.CLOSED_FIST, 0.92

        if all(fingers):
            if box_area > 0.13:
                return GestureName.STOP, 0.90
            return GestureName.FORWARD, 0.88

        if thumb and not any((index, middle, ring, pinky)):
            return GestureName.THUMBS_UP, 0.88

        if index and middle and not thumb and not ring and not pinky:
            return GestureName.VICTORY, 0.89

        if index and pinky and not middle and not ring:
            return GestureName.ROCK, 0.87

        # FIX: Everything below is now properly indented!
        if index and not any((middle, ring, pinky)):
            if cy < 0.32:
                return GestureName.FORWARD, 0.85
            if cy > 0.68:
                return GestureName.BACKWARD, 0.85
            if cx < 0.30:
                return GestureName.LEFT, 0.85
            if cx > 0.70:
                return GestureName.RIGHT, 0.85
            # Default to POINTING if the index finger is up but not near the edges
            return GestureName.POINTING, 0.80

        # FIX: Added a default fallback for unrecognized hand shapes
        return GestureName.NONE, 0.0

    def _finger_states(self, lm: list) -> tuple[bool, bool, bool, bool, bool]:
        """Return thumb/index/middle/ring/pinky extension states."""
        hand = self.mp_hands.HandLandmark

        wrist     = lm[hand.WRIST]
        thumb_tip = lm[hand.THUMB_TIP]
        thumb_ip  = lm[hand.THUMB_IP]
        thumb_mcp = lm[hand.THUMB_MCP]

        thumb_horizontal = abs(thumb_tip.x - thumb_mcp.x) > 0.075
        thumb_lifted = thumb_tip.y < min(thumb_ip.y, thumb_mcp.y) - 0.025
        thumb_far = self._distance(wrist, thumb_tip) > self._distance(wrist, thumb_mcp) * 1.18
        thumb = (thumb_horizontal or thumb_lifted) and thumb_far

        index  = lm[hand.INDEX_FINGER_TIP].y  < lm[hand.INDEX_FINGER_PIP].y  - 0.018
        middle = lm[hand.MIDDLE_FINGER_TIP].y < lm[hand.MIDDLE_FINGER_PIP].y - 0.018
        ring   = lm[hand.RING_FINGER_TIP].y   < lm[hand.RING_FINGER_PIP].y   - 0.018
        pinky  = lm[hand.PINKY_TIP].y         < lm[hand.PINKY_PIP].y         - 0.018

        return thumb, index, middle, ring, pinky

    @staticmethod
    def _distance(point_a, point_b) -> float:
        """Euclidean distance between two normalized landmarks."""
        dx = point_a.x - point_b.x
        dy = point_a.y - point_b.y
        dz = point_a.z - point_b.z
        return float(np.sqrt(dx * dx + dy * dy + dz * dz))

    @staticmethod
    def _bbox_pixels(
        landmarks: list[tuple[float, float, float]],
        width: int,
        height: int,
    ) -> tuple[int, int, int, int]:
        """Compute landmark bounding box in pixels."""
        xs = [point[0] for point in landmarks]
        ys = [point[1] for point in landmarks]
        x1 = int(clamp(min(xs), 0.0, 1.0) * width)
        y1 = int(clamp(min(ys), 0.0, 1.0) * height)
        x2 = int(clamp(max(xs), 0.0, 1.0) * width)
        y2 = int(clamp(max(ys), 0.0, 1.0) * height)
        return x1, y1, max(1, x2 - x1), max(1, y2 - y1)

    def _draw_landmarks(self, image: np.ndarray, hand_landmarks) -> None:
        """Draw MediaPipe hand landmarks."""
        self.mp_drawing.draw_landmarks(
            image,
            hand_landmarks,
            self.mp_hands.HAND_CONNECTIONS,
            self.mp_styles.get_default_hand_landmarks_style(),
            self.mp_styles.get_default_hand_connections_style(),
        )

    @staticmethod
    def _draw_overlay(
        image: np.ndarray,
        stable_name: GestureName,
        raw_name: GestureName,
        confidence: float,
        bbox: tuple[int, int, int, int],
        center: tuple[float, float],
    ) -> None:
        """Draw gesture HUD overlay on camera feed."""
        x, y, w, h = bbox
        color = (255, 242, 72)
        cv2.rectangle(image, (x, y), (x + w, y + h), color, 2, cv2.LINE_AA)

        lbl = f"{stable_name.value}  {confidence * 100:.0f}%"
        if stable_name != raw_name:
            lbl = f"{raw_name.value} -> {stable_name.value}"

        lx = max(0, x)
        ly = max(0, y - 38)
        draw_rounded_rect(image, lx, ly, lx + 270, ly + 32, 10, (8, 12, 20))
        draw_text(image, lbl, lx + 12, ly + 22, 0.55, color, 1)

        img_h, img_w = image.shape[:2]
        cx = int(center[0] * img_w)
        cy = int(center[1] * img_h)
        cv2.drawMarker(
            image,
            (cx, cy),
            (95, 245, 95),
            markerType=cv2.MARKER_CROSS,
            markerSize=18,
            thickness=2,
            line_type=cv2.LINE_AA,
        )