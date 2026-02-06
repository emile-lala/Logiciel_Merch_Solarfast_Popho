from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene
from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QColor, QPainter, QPen

class A4Canvas(QGraphicsView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        # A4 @ 300 DPI: 2480 x 3508 pixels
        self.page_width_iso = 2480
        self.page_height_iso = 3508
        
        self.portrait = False # Landscape by default as requested
        
        self.update_dimensions()
        
        # Visuals
        self.setBackgroundBrush(QColor(50, 50, 50)) # Dark gray background for the workspace
        
        # Draw the "Paper"
        self.paper_item = self.scene.addRect(0, 0, self.page_width, self.page_height, 
                                             pen=QPen(Qt.PenStyle.NoPen), 
                                             brush=QColor(255, 255, 255))
        self.paper_item.setZValue(-100) # Keep at bottom

    def update_dimensions(self):
        if self.portrait:
            self.page_width = self.page_width_iso
            self.page_height = self.page_height_iso
        else:
            self.page_width = self.page_height_iso
            self.page_height = self.page_width_iso
        
        self.scene.setSceneRect(0, 0, self.page_width, self.page_height)
        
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
