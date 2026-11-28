"""
TAANTRIK - Real-time clock helpers.
"""

from datetime import datetime


class Clock:
    """Provides formatted time, date, and day strings."""

    @staticmethod
    def get_time() -> str:
        return datetime.now().strftime("%H:%M:%S")

    @staticmethod
    def get_date() -> str:
        return datetime.now().strftime("%d %B %Y")

    @staticmethod
    def get_day() -> str:
        return datetime.now().strftime("%A")
