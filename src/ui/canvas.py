from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QColor, QPainter, QPen, QBrush

class A4Canvas(QGraphicsView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        # Letter Format (8.5 x 11 inches) @ 300 DPI
        # 8.5 * 300 = 2550
        # 11 * 300 = 3300
        self.page_width_iso = 2550
        self.page_height_iso = 3300
        
        self.portrait = False # Landscape by default as requested
        
        self.update_dimensions()
        
        # Visuals
        self.setBackgroundBrush(QColor(50, 50, 50)) # Dark gray background for the workspace
        
        # Draw the "Paper"
        self.paper_item = self.scene.addRect(0, 0, self.page_width, self.page_height, 
                                             pen=QPen(Qt.PenStyle.NoPen), 
                                             brush=QColor(255, 255, 255))
        self.paper_item.setZValue(-100) # Keep at bottom
        
        # Print Margins (3mm ~ 35px @ 300DPI)
        self.margin_px = 35
        self.margin_items = []
        self.setup_margins()

    def setup_margins(self):
        # Clear existing
        for item in self.margin_items:
            self.scene.removeItem(item)
        self.margin_items.clear()
        
        # Create brush for hatched pattern - darker red, more opaque
        from PyQt6.QtGui import QBrush
        # Color: Red, Alpha 100 (more visible)
        hatch_brush = QBrush(QColor(255, 0, 0, 100), Qt.BrushStyle.DiagCrossPattern)
        
        # Pen for outline - Red, 2px wide to be visible even when zoomed out
        outline_pen = QPen(QColor(255, 0, 0, 150))
        outline_pen.setWidth(5) # 5px width at 300DPI is still thin visually when zoomed out
        outline_pen.setCosmetic(True) # Cosmetic = always 1 pixel wide on screen regardless of zoom? 
        # Actually cosmetic might be too thin. Let's stick to fixed width or cosmetic width 2.
        outline_pen.setWidth(2)
        outline_pen.setCosmetic(True) # Helps visibility at different zoom levels

        # Top
        top = self.scene.addRect(0, 0, self.page_width, self.margin_px, pen=outline_pen, brush=hatch_brush)
        # Bottom
        bottom = self.scene.addRect(0, self.page_height - self.margin_px, self.page_width, self.margin_px, pen=outline_pen, brush=hatch_brush)
        # Left
        left = self.scene.addRect(0, self.margin_px, self.margin_px, self.page_height - 2*self.margin_px, pen=outline_pen, brush=hatch_brush)
        # Right
        right = self.scene.addRect(self.page_width - self.margin_px, self.margin_px, self.margin_px, self.page_height - 2*self.margin_px, pen=outline_pen, brush=hatch_brush)
        
        self.margin_items.extend([top, bottom, left, right])
        
        # Set Z Value high so they are on top of everything
        for item in self.margin_items:
            item.setZValue(9999) # Topmost
            # item.setOpacity(0.5) # Opacity handled in color now

    def update_dimensions(self):
        if self.portrait:
            self.page_width = self.page_width_iso
            self.page_height = self.page_height_iso
        else:
            self.page_width = self.page_height_iso
            self.page_height = self.page_width_iso
        
        self.scene.setSceneRect(0, 0, self.page_width, self.page_height)
        
        # Update Paper and Margins if they exist
        if hasattr(self, 'paper_item'):
            self.paper_item.setRect(0, 0, self.page_width, self.page_height)
            self.setup_margins()
            
    def set_orientation(self, portrait: bool):
        if self.portrait == portrait:
            return
            
        self.portrait = portrait
        self.update_dimensions()
        
        # Update Paper visual
        self.paper_item.setRect(0, 0, self.page_width, self.page_height)


        # Render hints
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # Behavior
        self.setDragMode(QGraphicsView.DragMode.NoDrag) # We want to drag items, not the view (unless space held?)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)

    def fit_to_view(self):
        """Fit the A4 page in the visible view."""
        self.fitInView(self.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)
        # Scale down slightly to have margin
        self.scale(0.95, 0.95)

    def wheelEvent(self, event):
        """Handle zoom with mouse wheel."""
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            # Zoom
            zoom_in_factor = 1.15
            zoom_out_factor = 1 / zoom_in_factor
            
            if event.angleDelta().y() > 0:
                zoom_factor = zoom_in_factor
            else:
                zoom_factor = zoom_out_factor
                
            self.scale(zoom_factor, zoom_factor)
        else:
            # Standard scroll
            super().wheelEvent(event)
            
    # Also support zooming without Ctrl if preferred, or add a toggle?
    # User said "impossible to zoom out", so let's allow Ctrl+Wheel which is standard.
    # But often graphics apps use Wheel for zoom directly if there are scrollbars.
    # Let's stick to Ctrl+Wheel for safety, but maybe add just Wheel if user insists.
    # Actually, for a canvas app, Pan usually is Middle Mouse or Space+Drag.
    # Let's enable DragMode.ScrollHandDrag when Space is pressed? 
    # For now, simplest fix: Ctrl+Wheel to Zoom.

    def resizeEvent(self, event):
        super().resizeEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Delete or event.key() == Qt.Key.Key_Backspace:
            items = self.scene.selectedItems()
            if items:
                for item in items:
                    self.scene.removeItem(item)
        else:
            super().keyPressEvent(event)
