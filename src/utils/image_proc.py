from PIL import Image, ImageOps
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtCore import Qt

def pil_to_qimage(pil_image):
    """Convert PIL image to QImage."""
    if pil_image.mode == "L":
        pil_image = pil_image.convert("RGBA")
    elif pil_image.mode == "RGB":
        pil_image = pil_image.convert("RGBA")
        
    data = pil_image.tobytes("raw", "RGBA")
    qimage = QImage(data, pil_image.width, pil_image.height, QImage.Format.Format_RGBA8888)
    return qimage

def load_processed_image(path):
    """
    Load image from path, convert to Grayscale (Monochrome),
    and return as QPixmap.
    """
    try:
        img = Image.open(path)
        # Convert to Grayscale
        img = img.convert('L')
        
        # User said "Grayscale to keep detail in the image, but like the backgroud completly white (so inverted completly black)"
        # Standard grayscale is fine. White (255) stays White. Black (0) stays Black.
        # When we invert later (for negative): White -> Black (Ink), Black -> Clear (No Ink).
        # So we want the image on screen to look like the POSITIVE.
        
        # Ensure alpha channel is handled if source had transparency?
        # If source has transparency, simple conversion to 'L' might result in black or white depending on background used during conversion.
        # Better: Convert to RGBA, blend with White background, then to L.
        if img.mode in ('RGBA', 'LA') or (img.mode == 'P' and 'transparency' in img.info):
            background = Image.new("L", img.size, 255)
            # We need to use constituent alpha to composite
            # Reopen as RGBA to be safe
            rgba = Image.open(path).convert("RGBA")
            background.paste(rgba, mask=rgba.split()[3])
            img = background
        else:
            # Just L
            img = img.convert('L')

        # Convert to QPixmap
        qimg = pil_to_qimage(img)
        return QPixmap.fromImage(qimg)
    
    except Exception as e:
        print(f"Error loading image: {e}")
        return None
