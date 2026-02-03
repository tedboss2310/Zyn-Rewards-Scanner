import cv2
import numpy as np


def list_available_cameras(max_index: int = 3) -> list[int]:
    """Find available camera indices."""
    available = []
    for i in range(max_index):
        try:
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                # Try to read a frame to verify it works
                ret, _ = cap.read()
                if ret:
                    available.append(i)
                cap.release()
        except Exception:
            pass
    return available


class QRScanner:
    """Webcam-based QR code scanner using OpenCV's built-in detector."""

    def __init__(self, camera_index: int = 0):
        self.camera_index = camera_index
        self.cap: cv2.VideoCapture | None = None
        self.detector = cv2.QRCodeDetector()

    def set_camera_index(self, index: int) -> None:
        """Change the camera index."""
        self.camera_index = index

    def start(self) -> bool:
        """Start the webcam capture. Returns True if successful."""
        self.cap = cv2.VideoCapture(self.camera_index)
        if not self.cap.isOpened():
            return False
        # Request higher resolution for better QR detection
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
        return True

    def stop(self) -> None:
        """Stop the webcam capture."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    def get_frame(self) -> np.ndarray | None:
        """Capture a single frame from the webcam."""
        if self.cap is None or not self.cap.isOpened():
            return None
        ret, frame = self.cap.read()
        return frame if ret else None

    def scan_frame(self, frame: np.ndarray) -> list[str]:
        """
        Scan a frame for QR codes and return decoded URLs.

        Args:
            frame: BGR image from OpenCV

        Returns:
            List of decoded QR code data strings
        """
        urls = []
        try:
            data, points, _ = self.detector.detectAndDecode(frame)
            if data:
                urls.append(data)
        except Exception:
            pass
        return urls

    def draw_qr_boxes(self, frame: np.ndarray) -> np.ndarray:
        """
        Draw bounding boxes around detected QR codes.

        Args:
            frame: BGR image from OpenCV

        Returns:
            Frame with QR code boxes drawn
        """
        frame_copy = frame.copy()
        try:
            data, points, _ = self.detector.detectAndDecode(frame)
            if points is not None and len(points) > 0:
                points = points.astype(np.int32)
                cv2.polylines(frame_copy, [points], True, (0, 255, 0), 3)
        except Exception:
            pass
        return frame_copy

    def is_running(self) -> bool:
        """Check if camera is currently capturing."""
        return self.cap is not None and self.cap.isOpened()
