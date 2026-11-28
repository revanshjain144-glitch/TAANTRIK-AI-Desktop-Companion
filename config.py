"""
TAANTRIK - Global Configuration
All tunable constants live here.
"""

# ── Identity ──
OWNER_NAME: str = "Revansh"
ROBOT_NAME: str = "TAANTRIK"

# ── Network ──
ESP32_IP: str = "192.168.137.244"
ESP32_PORT: int = 1234
LOCAL_PORT: int = 1235
UDP_TIMEOUT: float = 1.0
PING_INTERVAL: float = 2.0

# ── Dashboard ──
DASHBOARD_WIDTH: int = 1400
DASHBOARD_HEIGHT: int = 800
TARGET_FPS: int = 30
THEME_COLOR: tuple = (0, 255, 200)
BACKGROUND_COLOR: tuple = (10, 10, 15)
PANEL_COLOR: tuple = (20, 20, 30)
BORDER_COLOR: tuple = (0, 180, 140)
ACCENT_COLOR: tuple = (255, 100, 50)
TEXT_DIM: tuple = (100, 100, 120)

# ── Camera ──
CAMERA_INDEX: int = 0
CAMERA_WIDTH: int = 640
CAMERA_HEIGHT: int = 480
CAMERA_MIRROR: bool = True

# ── Gesture ──
MIN_DETECTION_CONFIDENCE: float = 0.7
MIN_TRACKING_CONFIDENCE: float = 0.6
GESTURE_COOLDOWN: float = 0.5

# ── Face / Animation ──
BLINK_FREQ_MIN: float = 2.0
BLINK_FREQ_MAX: float = 6.0
BLINK_DURATION: float = 0.15
EYE_INTERPOLATION_SPEED: float = 8.0
PUPIL_OFFSET: float = 0.35

# ── Emotions ──
EMOTIONS: list = [
    "idle", "happy", "thinking", "angry", "excited",
    "sad", "confused", "sleep", "listening", "speaking", "charging"
]

# ── Commands ──
COMMANDS: list = [
    "STOP", "FORWARD", "BACKWARD", "LEFT", "RIGHT",
    "ROTATE_LEFT", "ROTATE_RIGHT", "NONE"
]

DEFAULT_EMOTION: str = "idle"
DEFAULT_COMMAND: str = "STOP"

# ==========================================
# MediaPipe Configuration
# ==========================================

from dataclasses import dataclass

@dataclass
class MediaPipeConfig:
    max_num_hands: int = 1
    model_complexity: int = 1
    min_detection_confidence: float = MIN_DETECTION_CONFIDENCE
    min_tracking_confidence: float = MIN_TRACKING_CONFIDENCE
    gesture_stability_frames: int = 5

MEDIAPIPE = MediaPipeConfig()
