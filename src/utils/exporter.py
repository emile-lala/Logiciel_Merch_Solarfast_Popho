from PyQt6.QtWidgets import QGraphicsScene
from PyQt6.QtGui import QImage, QPainter, QPageSize, QPageLayout, QTransform
from PyQt6.QtCore import QRectF, QMarginsF, Qt
from PyQt6.QtPrintSupport import QPrinter

def export_to_pdf(scenes, file_path: str):
    """
    Renders a list of scores (QGraphicsScene) to a multi-page PDF.
    SolarFast negative style (Inverted).
    """
    if not isinstance(scenes, list):
        scenes = [scenes]
        
    printer = QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
    printer.setOutputFileName(file_path)
    
    # Defaults
    printer.setPageSize(QPageSize(QPageSize.PageSizeId.Letter))
    printer.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Unit.Millimeter)
    
    painter = QPainter()
    if not painter.begin(printer):
        print("Failed to open printer")
        return False
        
    first_page = True
    
    for scene in scenes:
        if not first_page:
            printer.newPage()
        else:
            first_page = False
            
        rect = scene.sceneRect()
        width = int(rect.width())
        height = int(rect.height())
        
        if width <= 0 or height <= 0:
            continue
            
        # Determine orientation based on scene aspect
        is_landscape = width > height
        
        # User requested to always rotate horizontal images to vertical for export
        # So we Force Portrait Paper
        printer.setPageOrientation(QPageLayout.Orientation.Portrait)
        
        # Render Scene to Image
        image = QImage(width, height, QImage.Format.Format_ARGB32)
        image.fill(0xffffffff) # Start White
        
        img_painter = QPainter(image)
        img_painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        img_painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        scene.render(img_painter, target=QRectF(0, 0, width, height), source=rect)
        img_painter.end()
        
        # Invert Image (Negative)
        image.invertPixels(QImage.InvertMode.InvertRgb)
        
        # If Landscape, Rotate 90 degrees to fit on Portrait Paper
        if is_landscape:
            transform = QTransform()
            transform.rotate(90)
            image = image.transformed(transform, Qt.TransformationMode.SmoothTransformation)
        
        # Draw Image to Printer
        # We need to ensure we draw to the full page rect
        page_rect = printer.pageRect(QPrinter.Unit.DevicePixel)
        painter.drawImage(page_rect, image)

    painter.end()
    return True
