"""
TAANTRIK - Full OpenCV futuristic dashboard renderer.
"""

import numpy as np
import cv2
from utils import draw_rounded_rect, put_text, draw_battery_icon, FPSCounter
from robot import TaantrikRobot
from config import (
    DASHBOARD_WIDTH, DASHBOARD_HEIGHT,
    THEME_COLOR, BACKGROUND_COLOR, PANEL_COLOR, BORDER_COLOR,
    ACCENT_COLOR, TEXT_DIM, OWNER_NAME, ROBOT_NAME,
)


class Dashboard:
    """Renders the complete 1400×800 UI each frame."""

    def __init__(self) -> None:
        self._fps = FPSCounter()

    def draw(self, robot: TaantrikRobot) -> np.ndarray:
        fps = self._fps.update()
        W, H = DASHBOARD_WIDTH, DASHBOARD_HEIGHT

        # background
        frame = np.full((H, W, 3), BACKGROUND_COLOR, dtype=np.uint8)

        # ── scanline effect ──
        for row in range(0, H, 4):
            frame[row, :] = np.clip(frame[row, :].astype(np.int16) - 3, 0, 255).astype(np.uint8)

        # ── TOP BAR ──
        draw_rounded_rect(frame, 15, 10, W - 15, 65, 14, PANEL_COLOR)
        cv2.line(frame, (15, 65), (W - 15, 65), BORDER_COLOR, 1)
        put_text(frame, f"{ROBOT_NAME}  AI", 35, 48, 1.3, THEME_COLOR, 2)

        # clock top-right
        put_text(frame, robot.clock.get_time(), W - 180, 35, 0.8, THEME_COLOR, 1)
        put_text(frame, robot.clock.get_date(), W - 180, 55, 0.5, TEXT_DIM, 1)

        # decorative dots
        for i in range(3):
            cv2.circle(frame, (W - 210 + i * 18, 45), 5,
                       (0, 255, 0) if i == 0 else ACCENT_COLOR if i == 1 else THEME_COLOR, -1)

                # ── LEFT PANEL – Camera ──
        lx1, ly1, lx2, ly2 = 15, 80, 660, 560
        draw_rounded_rect(frame, lx1, ly1, lx2, ly2, 14, PANEL_COLOR)
        cv2.rectangle(frame, (lx1 + 8, ly1 + 30), (lx2 - 8, ly2 - 8), BORDER_COLOR, 1)
        put_text(frame, "LIVE CAMERA", lx1 + 15, ly1 + 22, 0.5, TEXT_DIM, 1)

        cam = robot.camera.get_frame()

        roi = frame[ly1 + 34:ly2 - 4, lx1 + 10:lx2 - 10]
        if robot.camera.connected and cam is not None:
            cam_resized = cv2.resize(cam, (roi.shape[1], roi.shape[0]))
            frame[ly1 + 34:ly2 - 4, lx1 + 10:lx2 - 10] = cam_resized
        else:
            put_text(frame, "NO CAMERA FEED", 240, 320, 1.0, TEXT_DIM, 1)

         # camera status bar
        cam_status = "ONLINE" if robot.camera.connected else "OFFLINE"
        cam_col = (0, 255, 0) if robot.camera.connected else (0, 0, 255)
        put_text(frame, f"FPS: {robot.camera.fps}", lx1 + 15, ly2 - 12, 0.45, THEME_COLOR, 1)
        cv2.circle(frame, (lx2 - 80, ly2 - 16), 4, cam_col, -1)
        put_text(frame, cam_status, lx2 - 70, ly2 - 12, 0.45, cam_col, 1)

        # ── RIGHT PANEL – Robot Face ──
        rx1, ry1, rx2, ry2 = 675, 80, W - 15, 560
        draw_rounded_rect(frame, rx1, ry1, rx2, ry2, 14, PANEL_COLOR)
        put_text(frame, f"{ROBOT_NAME} FACE", rx1 + 15, ry1 + 22, 0.5, TEXT_DIM, 1)

        face_w = rx2 - rx1 - 40
        face_h = ry2 - ry1 - 50
        robot.face.draw(frame, rx1 + 20, ry1 + 35, face_w, face_h)

        # emotion label
        put_text(frame, f"MOOD: {robot.face.emotion.upper()}", rx1 + 15, ry2 - 12, 0.5, THEME_COLOR, 1)

        # ── BOTTOM PANEL – Status ──
        bx1, by1, bx2, by2 = 15, 575, W - 15, H - 10
        draw_rounded_rect(frame, bx1, by1, bx2, by2, 14, PANEL_COLOR)
        cv2.line(frame, (bx1 + 10, by1 + 35), (bx2 - 10, by1 + 35), BORDER_COLOR, 1)
        put_text(frame, "SYSTEM STATUS", bx1 + 15, by1 + 25, 0.55, TEXT_DIM, 1)

        row1_y = by1 + 60
        row2_y = by1 + 95
        row3_y = by1 + 130

        # Row 1
        put_text(frame, f"OWNER:   {OWNER_NAME}", bx1 + 20, row1_y, 0.6, THEME_COLOR, 1)
        put_text(frame, f"ROBOT:   {ROBOT_NAME}", bx1 + 350, row1_y, 0.6, THEME_COLOR, 1)
        esp_col = (0, 255, 0) if robot.udp.connected else (0, 0, 255)
        esp_txt = "CONNECTED" if robot.udp.connected else "DISCONNECTED"
        cv2.circle(frame, (bx1 + 680, row1_y - 5), 5, esp_col, -1)
        put_text(frame, f"ESP32: {esp_txt}", bx1 + 695, row1_y, 0.6, esp_col, 1)
        put_text(frame, f"RTT: {robot.udp.rtt}ms", bx1 + 1000, row1_y, 0.6, THEME_COLOR, 1)

        # Row 2
        put_text(frame, f"GESTURE:  {robot.gesture.current_gesture.value}", bx1 + 20, row2_y, 0.6, THEME_COLOR, 1)
        put_text(frame, f"COMMAND:  {robot.current_command}", bx1 + 350, row2_y, 0.6, THEME_COLOR, 1)
        put_text(frame, f"EMOTION:  {robot.face.emotion.upper()}", bx1 + 680, row2_y, 0.6, THEME_COLOR, 1)
        draw_battery_icon(frame, bx1 + 1000, row2_y - 14, robot.battery.get_percentage(), THEME_COLOR)
        put_text(frame, f"{robot.battery.get_percentage()}%", bx1 + 1050, row2_y, 0.6, THEME_COLOR, 1)

        # Row 3 – AI message
        msg = robot.owner.get_message()
        put_text(frame, f">> {msg}", bx1 + 20, row3_y, 0.7, ACCENT_COLOR, 1)

        # FPS bottom-right
        put_text(frame, f"{fps} FPS", bx2 - 90, by2 - 12, 0.45, TEXT_DIM, 1)

        # day & date bottom
        put_text(frame, f"{robot.clock.get_day()}", bx2 - 250, by2 - 12, 0.45, TEXT_DIM, 1)

        return frame