# Zyn QR Scanner

A macOS desktop app that scans QR codes on Zyn cans using your webcam (or iPhone via Continuity Camera) and automatically opens the reward URLs in your browser.

## Demo

https://github.com/user-attachments/assets/99885838-06f1-4720-9b70-a5e0d1dcecbb

## Features

- **Live QR Scanning** - Real-time QR code detection with visual feedback (green box)
- **Continuity Camera Support** - Use your iPhone as a high-resolution webcam
- **Session Memory** - Tracks scanned codes to avoid duplicates
- **Auto Browser Open** - Opens reward URLs in your default browser
- **Simple UI** - Clean OpenCV-based interface with keyboard and mouse controls

## Requirements

- macOS (tested on macOS Ventura+)
- Python 3.10+
- Webcam or iPhone with Continuity Camera

## Installation

1. Clone the repository:
```bash
git clone https://github.com/tedboss2310/Zyn-Rewards-Scanner.git
cd Zyn-Rewards-Scanner
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the app:
```bash
python main.py
```

2. Select your camera using the **+/-** buttons (0 = built-in, 1+ = iPhone/external)

3. Press **SPACE** or click **START** to begin scanning

4. Hold a Zyn can QR code in front of the camera

5. The app will:
   - Detect the QR code (green box appears)
   - Open the URL in your default browser
   - Track the code so it won't open again this session

6. Press **Q** or click **QUIT** to exit

## Controls

| Key/Button | Action |
|------------|--------|
| SPACE | Start/Stop scanning |
| Q | Quit |
| +/- | Change camera index |
| Mouse | Click buttons |

## Using iPhone as Webcam (Continuity Camera)

1. Ensure your iPhone and Mac are signed into the same Apple ID
2. Enable Continuity Camera: iPhone Settings → General → AirPlay & Handoff → Continuity Camera
3. Position your iPhone near your Mac
4. In the app, use **+** to switch to camera index 1 or 2
5. Your iPhone should connect automatically when you start scanning

## Project Structure

```
zyn_scanner/
├── main.py              # Entry point
├── requirements.txt     # Dependencies
├── scanner/
│   ├── __init__.py
│   ├── browser.py       # Opens URLs in default browser
│   ├── camera.py        # Webcam capture & QR detection
│   └── state.py         # Session state tracking
└── gui/
    ├── __init__.py
    └── app.py           # OpenCV-based UI
```

## License

MIT
