# Crop Drop

**Crop Drop** is a lightweight, intuitive, and high-performance screen capture utility built for developers and creators who need to capture, annotate, and share ideas instantly. 

Designed with a focus on speed and simplicity, Crop Drop stays out of your way until you need it, living quietly in your system tray and responding instantly to your command.

---

## Key Features

- **Global Hotkey Activation**: Trigger a capture instantly with `Print Screen` (customizable) from anywhere in your OS.
- **Precise Annotations**: Use professional-grade drawing tools to highlight what matters.
    - **Pen & Marker**: Freehand drawing and highlighting with smooth anti-aliasing.
    - **Smart Shapes**: Draw perfect rectangles to frame your content.
    - **Text tool**: Add clear labels with adjustable font sizes.
- **Intelligent "Move" Tool**: A unique box-selection movement logic. Capture a text label with a selection box and click exactly where you want it to jump.
- **Auto-Save & Copy**: Instantly copy your creation to the clipboard or save it to your local gallery with one click.
- **Modern Tech Stack**: Built with Python 3.12+, PyQt6 for a fluid UI, and Pydantic for robust configuration management.

---

## Installation

### Prerequisites
- Python 3.12 or higher
- Windows (Optimized for Win32)

### Setup
1. **Clone the repository**:

2. **Create a virtual environment**:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Use

1. **Start the App**: Run `python crop_drop.py`. You'll see the camera icon appear in your system tray.
2. **Capture**: Press `Print Screen` or click the tray icon.
3. **Select**: Click and drag to select the area you want to capture.
4. **Annotate**: 
   - Use **Pen** or **Rect** for drawing.
   - Use **Text** to add notes (change size via the dropdown next to the tool).
   - Use **Move** to reposition text: drag a box around the text, then click where you want it to go.
5. **Finalize**: Click **Copy** to put it on your clipboard or **Save** to keep it in your `Pictures/CropDrop` folder.

---

## Configuration

Crop Drop automatically creates a configuration file at `~/.cropdrop_config.json`. You can customize:
- `screenshot_shortcut`: Change the global hotkey.
- `default_save_dir`: Set your preferred gallery location.

---

## Testing

The project maintains a suite of unit tests to ensure reliability.
```bash
python -m pytest
```

---

## License

This project is licensed under the MIT License - see the LICENSE file for details.

---

