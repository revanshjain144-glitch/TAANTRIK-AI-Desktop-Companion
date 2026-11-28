"""
TAANTRIK - UDP Communication with ESP32
Handles send / receive in a background thread.
"""

import socket
import threading
import time
import logging
from config import ESP32_IP, ESP32_PORT, LOCAL_PORT, PING_INTERVAL

logger = logging.getLogger("TAANTRIK.UDP")


class UDPCommunicator:
    """Bidirectional UDP link to the ESP32 robot."""

    def __init__(self) -> None:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sock.settimeout(0.1)
        try:
            self._sock.bind(("", LOCAL_PORT))
        except OSError:
            logger.warning("Port %d already in use – binding to random port", LOCAL_PORT)
            self._sock.bind(("", 0))

        self.connected: bool = False
        self.last_ping: float = 0.0
        self.last_pong: float = 0.0
        self.rtt: int = 0
        self.battery: int = 100
        self.touch_detected: bool = False

        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    # ── public API ──────────────────────────

    def send(self, command: str) -> None:
        """Send a text command to the ESP32."""
        try:
            self._sock.sendto(command.encode("utf-8"), (ESP32_IP, ESP32_PORT))
        except OSError:
            pass

    def stop(self) -> None:
        """Shut down the background thread and close the socket."""
        self._running = False
        self._thread.join(timeout=2.0)
        self._sock.close()

    # ── internals ───────────────────────────

    def _loop(self) -> None:
        while self._running:
            now = time.time()

            # periodic ping
            if now - self.last_ping > PING_INTERVAL:
                self.send("PING")
                self.last_ping = now

            # timeout detection
            if now - self.last_pong > 5.0:
                self.connected = False

            # receive
            try:
                data, _addr = self._sock.recvfrom(256)
                self._handle(data.decode("utf-8").strip(), now)
            except socket.timeout:
                pass
            except OSError:
                pass

            time.sleep(0.005)

    def _handle(self, msg: str, now: float) -> None:
        if msg == "PONG":
            self.last_pong = now
            self.rtt = int((now - self.last_ping) * 1000)
            self.connected = True
        elif msg.startswith("BATTERY:"):
            try:
                self.battery = int(msg.split(":")[1])
            except (IndexError, ValueError):
                pass
        elif msg == "TOUCH":
            self.touch_detected = True
        elif msg == "TOUCH_RELEASE":
            self.touch_detected = False
