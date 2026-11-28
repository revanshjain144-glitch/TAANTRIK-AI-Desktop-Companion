"""
TAANTRIK - Camera capture in a background thread.
"""

import cv2
import numpy as np
import threading
import time
from config import CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, CAMERA_MIRROR
from utils import FPSCounter


class Camera:
    """Threaded OpenCV camera reader."""

    def __init__(self) -> None:
        self._cap: cv2.VideoCapture | None = None
        self._frame: np.ndarray | None = None
        self._running = False
        self.connected: bool = False
        self._fps_counter = FPSCounter()
        self.fps: float = 0.0
        self._thread = threading.Thread(target=self._loop, daemon=True)

    def start(self) -> None:
        self._running = True
        self._thread.start()

    def get_frame(self) -> np.ndarray | None:
        """Return a copy of the latest frame (or None)."""
        if self._frame is not None:
            return self._frame.copy()
        return None

    def stop(self) -> None:
        self._running = False
        self._thread.join(timeout=3.0)
        if self._cap is not None:
            self._cap.release()

    # ── internals ───────────────────────────

    def _loop(self) -> None:
        self._cap = cv2.VideoCapture(CAMERA_INDEX)
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        self._cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        while self._running:
            ret, frame = self._cap.read()
            if ret:
                self.connected = True
                if CAMERA_MIRROR:
                    frame = cv2.flip(frame, 1)
                self._frame = frame
                self.fps = self._fps_counter.update()
            else:
                self.connected = False
                time.sleep(0.5)
                self._cap.release()
                self._cap = cv2.VideoCapture(CAMERA_INDEX)

            time.sleep(1 / 120)  # light sleep to avoid busy-wait
