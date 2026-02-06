from PyQt6.QtWidgets import QGraphicsPixmapItem, QGraphicsRectItem, QGraphicsItem, QGraphicsSceneMouseEvent
from PyQt6.QtCore import Qt, QRectF, QPointF, QEvent
from PyQt6.QtGui import QBrush, QColor, QPen, QCursor
import math

class HandleItem(QGraphicsRectItem):
    def __init__(self, parent, role):
        # Adjusted coordinates to be centered on the point
        super().__init__(-10, -10, 20, 20, parent) 
        self.role = role
        self.setBrush(QBrush(QColor("blue")))
        self.setPen(QPen(QColor("white")))
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False) # Handles themselves shouldn't move independently
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
    
    def mousePressEvent(self, event):
        self.parentItem().start_resize(self, event)
        event.accept()
        
    def mouseMoveEvent(self, event):
        self.parentItem().continue_resize(self, event)
        event.accept()

    def mouseReleaseEvent(self, event):
        self.parentItem().end_resize(self, event)
        event.accept()

class ResizablePixmapItem(QGraphicsPixmapItem):
    def __init__(self, pixmap):
        super().__init__(pixmap)
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable
        )
        self.setAcceptHoverEvents(True)
        self.setShapeMode(QGraphicsPixmapItem.ShapeMode.BoundingRectShape)
        
        # Center the origin for easier scaling from center
        # Note: If we change transformOrigin, we must adjust pos to keep it in place visually.
        # But for a new item, it's fine.
        rect = self.boundingRect()
        self.setTransformOriginPoint(rect.width() / 2, rect.height() / 2)
        
        self.handles = {}
        for role in ['top-left', 'top-right', 'bottom-left', 'bottom-right']:
            h = HandleItem(self, role)
            h.setVisible(False)
            self.handles[role] = h
            
        self.update_handles()
        self.initial_scale = 1.0
        self.start_dist = 0.0

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            for h in self.handles.values():
                h.setVisible(value)
        return super().itemChange(change, value)

    def update_handles(self):
        b = self.boundingRect() # Local coords
        self.handles['top-left'].setPos(b.topLeft())
        self.handles['top-right'].setPos(b.topRight())
        self.handles['bottom-left'].setPos(b.bottomLeft())
        self.handles['bottom-right'].setPos(b.bottomRight())
        
        # Keep handles constant size visually
        s = self.scale()
        if s > 0.001:
            inv = 1.0 / s
            for h in self.handles.values():
                h.setTransformOriginPoint(0, 0)
                h.setScale(inv)

    def start_resize(self, handle, event):
        self.initial_scale = self.scale()
        # Calculate distance from scene center of item to mouse scene pos
        # We use event.scenePos() provided by the handle event
        scene_pos = event.scenePos()
        center = self.mapToScene(self.transformOriginPoint()) # Correct visual center in scene
        
        p = scene_pos - center
        self.start_dist = math.hypot(p.x(), p.y())
        if self.start_dist < 1: self.start_dist = 1.0

    def continue_resize(self, handle, event):
        scene_pos = event.scenePos()
        center = self.mapToScene(self.transformOriginPoint())
        
        p = scene_pos - center
        new_dist = math.hypot(p.x(), p.y())
        
        # Avoid division by zero
        if self.start_dist == 0: return

        ratio = new_dist / self.start_dist
        new_scale = self.initial_scale * ratio
        
        if new_scale < 0.05: new_scale = 0.05
        
        self.setScale(new_scale)
        self.update_handles() 

    def end_resize(self, handle, event):
        pass
