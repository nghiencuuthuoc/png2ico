# PNG → ICO Converter (Tkinter + PharmApp 2026 Light Theme)

A cross-platform **Tkinter/ttk GUI** to convert **PNG → Windows ICO** (multi-size icons in one `.ico`), with **preview**, **single/batch mode**, **conversion history**, and **PharmApp 2026 Light** styling.

> Icons included:
> - App window icon: `nct_logo.png`
> - Windows EXE icon: `nct_logo.ico`

---

## Features

- ✅ Convert **PNG → ICO** with **multiple sizes** in one file (e.g. `16,24,32,48,64,128,256`)
- ✅ Keep **alpha transparency (RGBA)**
- ✅ Optional **Pad to square** (recommended) to avoid distortion
- ✅ **Solid background** mode (for icons that must not be transparent)
- ✅ **Preview** panel
- ✅ **Batch folder** conversion (convert all `.png` in a folder)
- ✅ **History** tab (Treeview) with:
  - conversion timestamp
  - mode (single/batch)
  - input/output path
  - OK/FAIL result
  - alternating row stripes
- ✅ **PharmApp 2026 Light theme**
  - Primary / Secondary / Donate buttons (hover/pressed/disabled)
  - Styled Notebook tabs
  - Styled Treeview header + selection colors
- ✅ Footer donate block (links + donate buttons)

---

## Screenshots (optional)

Add your screenshots here:

- `docs/screenshot_converter.png`
- `docs/screenshot_history.png`

Example snippet:

```md
![Converter](docs/screenshot_converter.png)
![History](docs/screenshot_history.png)
```

---

## Requirements

- Python **3.10+** recommended
- Dependencies:
  - `pillow` (PIL) — image processing + ICO saving

Optional (for building EXE/App):
- `pyinstaller`

---

## Installation

### 1) Clone

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

### 2) Create venv (recommended)

**Windows (PowerShell):**
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3) Install deps

```bash
pip install -r requirements.txt
```

If you don't have `requirements.txt`, install directly:

```bash
pip install pillow
```

---

## Run the app

```bash
python png2ico_gui.py
```

---

## How it works (conversion logic)

1. Load PNG → convert to **RGBA**
2. (Optional) **Pad** image to a square canvas + margin
3. Save `.ico` with multiple sizes via Pillow

Windows will select the best size automatically depending on UI scale.

---

## Project structure

```
.
├── png2ico_gui.py
├── nct_logo.png
├── nct_logo.ico
├── README.md
└── (generated)
    └── png2ico_state.json
```

- `png2ico_state.json` stores last UI state + history.

> Note: when running from source, the state file is created next to the script.  
> For **PyInstaller onefile**, see the note in **Troubleshooting** below.

---

## Build: Windows EXE (onefile)

One-line command (PowerShell / CMD):

```powershell
py -m PyInstaller --noconfirm --onefile --windowed --name PNG2ICO --icon ".\nct_logo.ico" --add-data ".\nct_logo.png;." --add-data ".\nct_logo.ico;." .\png2ico_gui.py
```

Output:
- `dist/PNG2ICO.exe`

---

## Build: macOS app (onefile)

On macOS/Linux, `--add-data` uses **`:`** (not `;`):

```bash
python3 -m PyInstaller --noconfirm --onefile --windowed --name PNG2ICO --icon "./nct_logo.ico" --add-data "./nct_logo.png:." --add-data "./nct_logo.ico:." ./png2ico_gui.py
```

Output:
- `dist/PNG2ICO` (binary)

---

## Cross-platform path notes

This app includes `resource_path()` to load bundled icons both:
- when running from source
- when running under PyInstaller (`sys._MEIPASS`)

---

## Troubleshooting

### 1) “Pillow (PIL) is not available”
Install:

```bash
pip install pillow
```

### 2) State file location in PyInstaller **onefile**
PyInstaller **onefile** unpacks to a temporary folder at runtime.  
If your app writes state “next to `__file__`”, it may end up in that temp folder.

**Recommended approach (if you want state next to the EXE):**  
Update your state directory logic to use the executable location when frozen:

```python
import sys, os

def script_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)  # folder of the .exe/.app
    return os.path.dirname(os.path.abspath(__file__))
```

Then your `png2ico_state.json` will stay beside the built EXE.

### 3) Icon not showing on macOS
macOS can ignore some ttk styling and window icons depending on Python build.  
Try:
- switching ttk theme to `clam` (already auto-enabled in the app on macOS)
- ensure `nct_logo.png` is bundled via `--add-data`

---

## License

Choose one:
- MIT (recommended for open-source utilities)
- Or your own license terms

---

## Credits

- Tkinter / ttk
- Pillow (PIL) for ICO generation
- PharmApp 2026 Light styling specification
