import time
import webbrowser
from enum import Enum


class ScanResult(Enum):
    """Result of checking a Zyn reward URL."""
    SUCCESS = "success"
    ALREADY_CLAIMED = "already_claimed"
    ERROR = "error"
    LOGIN_REQUIRED = "login_required"
    OPENED = "opened"  # URL was opened, result unknown


class BrowserController:
    """Simple browser controller - opens URLs in default browser."""

    def __init__(self):
        self.last_open_time = 0
        self.min_interval = 2.0  # Minimum seconds between opening URLs

    def start(self) -> bool:
        """No setup needed for default browser."""
        return True

    def stop(self) -> None:
        """No cleanup needed."""
        pass

    def check_url(self, url: str, timeout: int = 15) -> ScanResult:
        """Open URL in default browser."""
        # Rate limit to avoid opening too many tabs
        now = time.time()
        if now - self.last_open_time < self.min_interval:
            time.sleep(self.min_interval - (now - self.last_open_time))

        try:
            webbrowser.open(url)
            self.last_open_time = time.time()
            return ScanResult.OPENED
        except Exception:
            return ScanResult.ERROR

    def is_running(self) -> bool:
        """Always available."""
        return True
