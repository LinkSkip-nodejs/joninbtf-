Hello Big — minimal configurable app

Overview
- Lightweight Python app that displays a large, configurable message in a window.
- Folder: `c:\Users\harri\Downloads\my program`
- Edit `config.json` to change the message, font, colors, and window size.

Prerequisites
- Windows with Python 3.8+ installed and on PATH.
- (Optional) `pyinstaller` to build an executable.

Quick start (run without building)
1. Open PowerShell in the project folder:

```powershell
cd "c:\Users\harri\Downloads\my program"
python main.py
```

2. Press `Esc` to close the window.

Web version
- The project includes an HTML "web" version: `utterly_pointless.html`.
- From the app click **Open Web Version** to open it in your default browser.
- The HTML intentionally contains disruptive behavior (random alerts, hidden cursor).
- If you distribute the exe, consider copying `utterly_pointless.html` into the same
	folder as the exe in `dist` so it can be opened/edited without rebuilding.

Build an exe (one-file)
1. Install PyInstaller if you don't have it:

```powershell
pip install --upgrade pyinstaller
```

2. Run the included PowerShell helper script (recommended):

```powershell
cd "c:\Users\harri\Downloads\my program"
.\build-exe.ps1
```

This will run PyInstaller and produce `dist\HelloBig.exe`.

Manual PyInstaller command (equivalent)

```powershell
pyinstaller --onefile --noconsole --name "HelloBig" --add-data "config.json;." main.py
```

Notes
- The `--add-data "config.json;."` ensures the `config.json` file is bundled alongside the exe, so the app can read settings when packaged.
- After building, you can edit `config.json` next to the exe in the `dist` folder to change the message.

Config options (in `config.json`)
- `message`: string shown in the window
- `font_family`: font family name (e.g., "Segoe UI" or "Arial")
- `font_size`: starting font size (integer)
- `bg_color`: background color (HEX)
- `fg_color`: text color (HEX)
- `width`, `height`: initial window size in pixels

Want me to build the exe here? If you want, I can run the build script locally (needs Python & PyInstaller installed), or I can walk you through any errors that appear when you run the script.
