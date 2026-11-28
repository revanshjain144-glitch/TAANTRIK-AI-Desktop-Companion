"""
TAANTRIK - Battery monitoring (reads from UDP link).
"""

from udp import UDPCommunicator


class BatteryMonitor:
    """Wraps the UDP battery value with convenience helpers."""

    def __init__(self, udp: UDPCommunicator) -> None:
        self._udp = udp

    def get_percentage(self) -> int:
        return self._udp.battery

    def is_low(self) -> bool:
        return self.get_percentage() < 20

    def is_charging(self) -> bool:
        # Future: detect via ESP32 charging pin
        return False
