"""
TAANTRIK - Central robot controller.
Ties together camera, gesture, face, UDP, battery, owner.
"""

import time
from config import OWNER_NAME, ROBOT_NAME, DEFAULT_COMMAND, DEFAULT_EMOTION
from udp import UDPCommunicator
from camera import Camera
from gesture import HandGestureRecognizer
from face import RobotFace
from battery import BatteryMonitor
from owner import Owner
from clock import Clock
from speech import SpeechManager
from commands import gesture_to_command, command_to_emotion


class TaantrikRobot:
    """Main robot brain – call update() every frame."""

    def __init__(self) -> None:
        self.udp = UDPCommunicator()
        self.camera = Camera()
        self.gesture = HandGestureRecognizer()
        self.face = RobotFace()
        self.battery = BatteryMonitor(self.udp)
        self.owner = Owner()
        self.clock = Clock()
        self.speech = SpeechManager()

        self.current_command: str = DEFAULT_COMMAND
        self._prev_gesture: str = "NONE"
        self._prev_connected: bool = False
        self._touch_handled: bool = False

    # ── lifecycle ───────────────────────────

    def start(self) -> None:
        self.camera.start()
        self.owner.say(f"Hello {OWNER_NAME}", 3.0)
        self.owner.say(f"I am {ROBOT_NAME}", 3.0)
        self.owner.say("Ready for your command.", 3.0)

    def stop(self) -> None:
        self.udp.send("STOP")
        self.camera.stop()
        self.udp.stop()

    # ── per-frame ───────────────────────────

    def update(self) -> None:
        frame = self.camera.get_frame()
        self.gesture.process_frame(frame)

        gesture = self.gesture.get_gesture()
        hand_pos = self.gesture.get_hand_position()

        # eye tracking
        if hand_pos:
            self.face.look_at(hand_pos[0] * 2 - 1, hand_pos[1] * 2 - 1)
        else:
            # idle look
            import math
            t = time.time()
            self.face.look_at(math.sin(t * 0.3) * 0.3, math.cos(t * 0.4) * 0.2)

        # gesture → command
        if gesture != "NONE" and gesture != self._prev_gesture:
            cmd = gesture_to_command(gesture)
            if cmd != "NONE":
                self.current_command = cmd
                self.udp.send(cmd)
                self.owner.say(self.speech.gesture_message(gesture))
                self.face.set_emotion(command_to_emotion(cmd))
        self._prev_gesture = gesture

        # connection state
        if self.udp.connected != self._prev_connected:
            self._prev_connected = self.udp.connected
            self.owner.say(self.speech.connection_msg(self.udp.connected))
            if not self.udp.connected:
                self.face.set_emotion("confused")

        # touch sensor
        if self.udp.touch_detected and not self._touch_handled:
            self._touch_handled = True
            self.face.set_emotion("happy")
            self.owner.say(self.speech.touch_msg())
        if not self.udp.touch_detected:
            self._touch_handled = False

        # battery
        if self.battery.is_low():
            self.face.set_emotion("sad")

        # charging
        if self.battery.is_charging():
            self.face.set_emotion("charging")

        self.face.update()
