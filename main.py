#!/usr/bin/env python3
"""
Zyn QR Scanner - Scan Zyn can QR codes and track reward points.
"""

from gui.app import ZynScannerApp


def main():
    app = ZynScannerApp()
    app.run()


if __name__ == "__main__":
    main()
