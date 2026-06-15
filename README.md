# 📸 Crop Drop: Capture, Create, and Communicate

**Crop Drop** is a lightweight, high-performance screen capture utility designed for people who value speed, precision, and clarity. Whether you're a developer documenting a bug, a designer sharing feedback, or a student capturing notes, Crop Drop provides the tools you need to turn a simple screenshot into a clear message.

Living quietly in your system tray, Crop Drop stays out of your way until the moment you need it.

---

## ✨ What Makes Crop Drop Special?

### 🚀 Seamless Workflow
- **Global Hotkey**: Hit `Print Screen` (or your custom shortcut) to freeze the moment instantly.
- **Background Presence**: A low-footprint tray icon keeps the app ready without cluttering your taskbar.
- **Auto-Startup**: One click in the settings ensures Crop Drop is ready the moment you log into Windows.

### 🎨 Intuitive Annotation Suite
Communication is better with visuals. Our toolbar is packed with tools designed for clarity:
- **🖊️ Pen & 🖍️ Marker**: Freehand drawing and semi-transparent highlighting.
- **📏 Lines & ↗️ Arrows**: Point exactly to what matters with sharp, professional straight lines and arrows.
- **⬜ Smart Rectangles**: Frame your content perfectly.
- **🔤 Dynamic Text**: Add labels with adjustable sizes and vibrant colors.
- **✥ Precision Move**: Our unique "Box & Jump" logic lets you select text elements and instantly move them to a new position.

### 💾 Effortless Sharing
- **Clipboard First**: Copy your annotated capture with a single click (or `Ctrl+C`) and paste it directly into Slack, Discord, or your email.
- **Gallery Save**: Automatically organize your captures in a dedicated `Pictures/CropDrop` folder.

---

## 🛠️ Getting Started

### Prerequisites
- **Python 3.12+**
- **Windows** (Optimized for the Windows experience)

### Quick Setup
1. **Clone & Enter**:
2. **Prepare Environment**:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install Core**:
   ```bash
   pip install -r requirements.txt
   ```

---

## 📖 Using Crop Drop

1. **Launch**: Run `python crop_drop.py`. Look for the 📸 icon in your tray.
2. **Capture**: Press `Print Screen` or click the tray icon.
3. **Annotate**: 
   - Select your tool from the floating toolbar.
   - Use the **Color Picker** to make your notes stand out.
   - Change text sizes on the fly for better hierarchy.
4. **Finalize**: 
   - **📋 Copy**: Perfect for instant sharing.
   - **💾 Save**: Keeps a permanent record in your gallery.
   - **🚪 Exit**: Close the overlay without saving.

---

## ⚙️ Customize Your Experience

Crop Drop respects your preferences. Access the tray menu to:
- **Change Shortcut**: Bind your capture to any key combination.
- **Custom Gallery**: Redirect saves to your preferred project folder.
- **🚀 Startup Toggle**: Enable or disable "Start with Windows" directly from the menu.

Your settings are safely stored in `~/.cropdrop_config.json`.

---

## 🧪 Built for Reliability

We believe in code that works. Crop Drop includes a comprehensive test suite to ensure every tool and setting performs as expected.

```bash
python -m pytest
```

---

## 🤝 Contributing

We love seeing how the community uses and improves Crop Drop! Feel free to open issues for bug reports or submit pull requests for new features.

---

## 📄 License

This project is licensed under the MIT License - seeing the [LICENSE](LICENSE) file for details.

---


