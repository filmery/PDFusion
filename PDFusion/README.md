# PDFusion — Free Local PDF Merger

A small, free PDF combiner with a modern browser interface. It runs on your own Windows computer.

## Start (Windows)
1. Install Python 3.10+ from https://www.python.org/downloads/ if it is not installed.
   During setup, enable **Add Python to PATH**.
2. Double-click **Run PDFusion.bat**.
3. On the first run, it creates a private `.venv` folder and installs Flask + pypdf. Internet is needed for this one-time setup.
4. Your browser opens at http://127.0.0.1:5000.
5. Add at least two PDFs, reorder them, and click **Merge PDFs**.

## Features
- Free; no account and no watermark
- Runs locally; files are not sent to a third-party service
- Drag-and-drop PDF selection
- Reorder, move up/down, and remove files
- Download the result as `merged.pdf`
- 500 MB combined upload limit

## Stop the app
Close the black terminal window running PDFusion.

## Notes
- The first launch needs internet to install dependencies. After installation, merging works offline.
- Password-protected PDFs must be unlocked before merging.
- The app listens only on `127.0.0.1` (your own computer), not your local network.
