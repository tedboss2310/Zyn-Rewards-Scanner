import threading
import time
import cv2
import numpy as np

from scanner.camera import QRScanner
from scanner.browser import BrowserController, ScanResult
from scanner.state import ScanState


class ZynScannerApp:
    """OpenCV-based GUI for Zyn QR code scanning."""

    # Colors (BGR for OpenCV)
    COLOR_BG = (50, 50, 40)
    COLOR_ACCENT = (170, 212, 0)  # Teal/cyan in BGR
    COLOR_SUCCESS = (100, 255, 100)
    COLOR_ERROR = (100, 100, 255)
    COLOR_WHITE = (255, 255, 255)
    COLOR_GRAY = (150, 150, 150)
    COLOR_DARK = (30, 30, 30)

    WINDOW_NAME = "Zyn QR Scanner"

    def __init__(self, camera_index: int = 0):
        self.camera_index = camera_index
        self.scanner = QRScanner(camera_index)
        self.browser = BrowserController()
        self.state = ScanState()

        self.running = False
        self.scanning = False
        self.last_scanned_serial: str | None = None
        self.last_scan_time: float = 0
        self.debounce_seconds = 5

        self.status_message = "Press SPACE to start scanning"
        self.status_color = self.COLOR_WHITE

        # Button regions (x, y, w, h)
        self.btn_start = (20, 520, 200, 50)
        self.btn_quit = (560, 520, 100, 50)
        self.btn_cam_up = (300, 520, 40, 50)
        self.btn_cam_down = (350, 520, 40, 50)

        # Mouse state
        self.mouse_x = 0
        self.mouse_y = 0
        self.mouse_clicked = False

    def _draw_button(self, frame, rect, text, color, hover=False):
        """Draw a button on the frame."""
        x, y, w, h = rect
        # Button background
        bg_color = tuple(min(c + 30, 255) for c in color) if hover else color
        cv2.rectangle(frame, (x, y), (x + w, y + h), bg_color, -1)
        cv2.rectangle(frame, (x, y), (x + w, y + h), self.COLOR_WHITE, 1)

        # Button text
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
        text_x = x + (w - text_size[0]) // 2
        text_y = y + (h + text_size[1]) // 2
        cv2.putText(frame, text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.COLOR_WHITE, 2)

    def _point_in_rect(self, x, y, rect):
        """Check if point is inside rectangle."""
        rx, ry, rw, rh = rect
        return rx <= x <= rx + rw and ry <= y <= ry + rh

    def _on_mouse(self, event, x, y, flags, param):
        """Handle mouse events."""
        self.mouse_x = x
        self.mouse_y = y

        if event == cv2.EVENT_LBUTTONDOWN:
            self.mouse_clicked = True

    def _handle_clicks(self):
        """Process any pending mouse clicks."""
        if not self.mouse_clicked:
            return
        self.mouse_clicked = False

        x, y = self.mouse_x, self.mouse_y

        # Start/Stop button
        if self._point_in_rect(x, y, self.btn_start):
            if self.scanning:
                self._stop_scanning()
            else:
                self._start_scanning()

        # Quit button
        elif self._point_in_rect(x, y, self.btn_quit):
            self.running = False

        # Camera up
        elif self._point_in_rect(x, y, self.btn_cam_up) and not self.scanning:
            self.camera_index = min(self.camera_index + 1, 5)
            self.status_message = f"Camera index: {self.camera_index}"

        # Camera down
        elif self._point_in_rect(x, y, self.btn_cam_down) and not self.scanning:
            self.camera_index = max(self.camera_index - 1, 0)
            self.status_message = f"Camera index: {self.camera_index}"

    def _start_scanning(self):
        """Start the scanning process."""
        self.status_message = "Opening camera..."
        self.status_color = self.COLOR_WHITE

        self.scanner.set_camera_index(self.camera_index)
        if not self.scanner.start():
            self.status_message = f"ERROR: Cannot open camera {self.camera_index}"
            self.status_color = self.COLOR_ERROR
            return

        self.status_message = "Starting browser..."

        def start_browser():
            if not self.browser.start():
                self.status_message = "Browser warning - log in manually if needed"
            else:
                self.status_message = "Scanning... Hold QR code to camera"
            self.status_color = self.COLOR_SUCCESS

        thread = threading.Thread(target=start_browser, daemon=True)
        thread.start()

        self.scanning = True

    def _stop_scanning(self):
        """Stop the scanning process."""
        self.scanning = False
        self.scanner.stop()
        self.browser.stop()
        self.status_message = "Scanning stopped"
        self.status_color = self.COLOR_WHITE

    def _process_url(self, url: str) -> None:
        """Process a scanned QR code URL."""
        if not self.state.is_zyn_url(url):
            return

        serial = self.state.extract_serial(url)
        if not serial:
            return

        current_time = time.time()
        if (
            serial == self.last_scanned_serial
            and current_time - self.last_scan_time < self.debounce_seconds
        ):
            return

        self.last_scanned_serial = serial
        self.last_scan_time = current_time

        if not self.state.is_new_code(serial):
            self.status_message = f"Already scanned: {serial[:8]}..."
            self.status_color = self.COLOR_GRAY
            return

        self.state.mark_scanned(serial)
        self.status_message = f"NEW #{self.state.get_total_scanned()}: Opening..."
        self.status_color = self.COLOR_ACCENT

        def open_url():
            result = self.browser.check_url(url)
            if result == ScanResult.OPENED or result == ScanResult.SUCCESS:
                self.state.record_success()
                count = self.state.get_successful_count()
                self.status_message = f"#{count} OPENED - Scan next!"
                self.status_color = self.COLOR_SUCCESS
            elif result == ScanResult.ALREADY_CLAIMED:
                self.status_message = f"Already claimed: {serial[:10]}..."
                self.status_color = self.COLOR_ERROR
            else:
                self.status_message = f"Error opening URL"
                self.status_color = self.COLOR_ERROR

        thread = threading.Thread(target=open_url, daemon=True)
        thread.start()

    def _draw_ui(self, camera_frame=None):
        """Draw the complete UI."""
        # Create base frame
        frame = np.zeros((580, 680, 3), dtype=np.uint8)
        frame[:] = self.COLOR_BG

        # Title
        cv2.putText(frame, "ZYN QR SCANNER", (200, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, self.COLOR_ACCENT, 2)

        # Camera preview area
        preview_x, preview_y = 20, 60
        preview_w, preview_h = 640, 400

        if camera_frame is not None:
            # Resize and place camera frame
            resized = cv2.resize(camera_frame, (preview_w, preview_h))
            frame[preview_y:preview_y + preview_h, preview_x:preview_x + preview_w] = resized
        else:
            # Placeholder
            cv2.rectangle(frame, (preview_x, preview_y),
                          (preview_x + preview_w, preview_y + preview_h),
                          self.COLOR_DARK, -1)
            cv2.putText(frame, "Camera Preview", (260, 270),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, self.COLOR_GRAY, 2)

        # Border around preview
        cv2.rectangle(frame, (preview_x, preview_y),
                      (preview_x + preview_w, preview_y + preview_h),
                      self.COLOR_ACCENT, 2)

        # Status message
        cv2.putText(frame, self.status_message, (20, 485),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.status_color, 1)

        # Counter
        count_text = f"Opened: {self.state.get_successful_count()}"
        cv2.putText(frame, count_text, (510, 485),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, self.COLOR_SUCCESS, 2)

        total_text = f"({self.state.get_total_scanned()} unique codes)"
        cv2.putText(frame, total_text, (480, 510),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, self.COLOR_GRAY, 1)

        # Buttons
        start_color = self.COLOR_ERROR if self.scanning else (0, 150, 0)
        start_text = "STOP" if self.scanning else "START"
        start_hover = self._point_in_rect(self.mouse_x, self.mouse_y, self.btn_start)
        self._draw_button(frame, self.btn_start, start_text, start_color, start_hover)

        quit_hover = self._point_in_rect(self.mouse_x, self.mouse_y, self.btn_quit)
        self._draw_button(frame, self.btn_quit, "QUIT", (80, 80, 80), quit_hover)

        # Camera selector
        cv2.putText(frame, f"Cam: {self.camera_index}", (240, 550),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.COLOR_WHITE, 1)

        if not self.scanning:
            up_hover = self._point_in_rect(self.mouse_x, self.mouse_y, self.btn_cam_up)
            down_hover = self._point_in_rect(self.mouse_x, self.mouse_y, self.btn_cam_down)
            self._draw_button(frame, self.btn_cam_up, "+", (80, 80, 80), up_hover)
            self._draw_button(frame, self.btn_cam_down, "-", (80, 80, 80), down_hover)

        # Instructions
        cv2.putText(frame, "SPACE=Start/Stop  Q=Quit  +/-=Camera", (180, 570),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, self.COLOR_GRAY, 1)

        return frame

    def run(self):
        """Run the application."""
        cv2.namedWindow(self.WINDOW_NAME)
        cv2.setMouseCallback(self.WINDOW_NAME, self._on_mouse)

        self.running = True

        while self.running:
            camera_frame = None

            if self.scanning:
                frame = self.scanner.get_frame()
                if frame is not None:
                    camera_frame = self.scanner.draw_qr_boxes(frame)

                    # Check for QR codes
                    urls = self.scanner.scan_frame(frame)
                    for url in urls:
                        self._process_url(url)

            # Draw UI
            display = self._draw_ui(camera_frame)
            cv2.imshow(self.WINDOW_NAME, display)

            # Handle clicks
            self._handle_clicks()

            # Handle keyboard
            key = cv2.waitKey(30) & 0xFF
            if key == ord('q'):
                self.running = False
            elif key == ord(' '):
                if self.scanning:
                    self._stop_scanning()
                else:
                    self._start_scanning()
            elif key == ord('+') or key == ord('='):
                if not self.scanning:
                    self.camera_index = min(self.camera_index + 1, 5)
                    self.status_message = f"Camera index: {self.camera_index}"
            elif key == ord('-'):
                if not self.scanning:
                    self.camera_index = max(self.camera_index - 1, 0)
                    self.status_message = f"Camera index: {self.camera_index}"

        # Cleanup
        self._stop_scanning()
        cv2.destroyAllWindows()
