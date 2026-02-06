# SolarFast Merch App Walkthrough

## Overview
This application allows you to create SolarFast negative designs on an A4 layout. It features image import (auto-grayscale), resizing/positioning, t-shirt mockup preview, and PDF export with color inversion.

## Prerequisites
- Python 3.9+ installed.
- Dependencies installed (`pip install -r requirements.txt`).

## How to Run
1. Open Terminal.
2. Navigate to the project folder:
   ```bash
   cd /Users/emilelalande/Documents/Perso/POPHO/Logiciel_Merch_Solarfast
   ```
3. Run the application:
   ```bash
   python3 src/main.py
   # OR if using the virtual environment created
   ./venv/bin/python src/main.py
   ```

## Features Guide

### 1. Import Image
- Click **"Import Image"** in the sidebar.
- Select a PNG or JPG file.
- The image will be added to the A4 Canvas as **Grayscale**.

### 2. Arrange and Resize
- **Click** an image to select it.
- **Drag** to move it around.
- **Resize**: Click and drag the **blue handles** at the corners.
- **Zoom**: Hold **Ctrl (or Cmd)** and scroll specifically to zoom in/out of the canvas.
- **Rotate Image**: Select an image and click **"Pivoter l'Image (90°)"** in the sidebar.
- **Delete Image**: Select an image and click **"Supprimer l'Image"** or press **Delete / Backspace** on your keyboard.

### 3. Rotate Paper
- Click **"Pivoter le Papier"** to toggle between Landscape (Horizontal) and Portrait (Vertical) modes.
- Default is Landscape.

### 4. Mockup View
- Click **"Aperçu T-Shirt"**.
- A window will pop up showing a T-Shirt graphic.
- Your current design layout will be overlaid on the chest area of the T-Shirt to give you a size reference.

### 4. Export PDF
- Click **"Exporter en PDF"**.
- Choose a save location.
- **Result**: A high-resolution **Letter (8.5 x 11 inches)** PDF.
- **Important**: The colors are **INVERTED** (Negative) automatically.
    - Dark areas in your design -> Become Clear/White on film (letting light through).
    - Light areas -> Become Black on film (blocking light).
    - This is perfect for SolarFast sun printing.

## Troubleshooting
- **Scaling handles**: If handles look too big or small, you can adjust them. Currently, they are a fixed size relative to the image scale.
- **Export empty**: Ensure your images are within the Letter bounds (the white paper area).
