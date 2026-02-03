from urllib.parse import urlparse, parse_qs


class ScanState:
    """In-memory state tracking for scanned QR codes."""

    def __init__(self):
        self.scanned_serials: set[str] = set()
        self.successful_count: int = 0

    def extract_serial(self, url: str) -> str | None:
        """Extract serial number from Zyn URL (handles both formats)."""
        try:
            parsed = urlparse(url)

            # Format 1: Full URL with serialNumber query param
            # https://us.zyn.com/...?serialNumber=xxx
            params = parse_qs(parsed.query)
            serials = params.get("serialNumber", [])
            if serials:
                return serials[0]

            # Format 2: Shortened URL with serial in path
            # https://q.a4.vc/3hRxj3DwVKz
            if "q.a4.vc" in parsed.netloc.lower():
                path = parsed.path.strip("/")
                if path:
                    return path

            return None
        except Exception:
            return None

    def is_zyn_url(self, url: str) -> bool:
        """Check if URL is a valid Zyn rewards URL (including shortener)."""
        try:
            parsed = urlparse(url)
            host = parsed.netloc.lower()
            # Accept both direct zyn.com URLs and the q.a4.vc shortener
            return "zyn.com" in host or "q.a4.vc" in host
        except Exception:
            return False

    def is_new_code(self, serial: str) -> bool:
        """Check if this serial number hasn't been scanned yet."""
        return serial not in self.scanned_serials

    def mark_scanned(self, serial: str) -> None:
        """Mark a serial number as scanned."""
        self.scanned_serials.add(serial)

    def record_success(self) -> None:
        """Increment the successful scan counter."""
        self.successful_count += 1

    def get_successful_count(self) -> int:
        """Get the number of successful scans."""
        return self.successful_count

    def get_total_scanned(self) -> int:
        """Get the total number of unique codes scanned."""
        return len(self.scanned_serials)
