from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGraphicsScene, QGraphicsView, QGraphicsPixmapItem, QGraphicsItem, QColorDialog
from PyQt6.QtGui import QPixmap, QPainter, QColor, QImage, QPen
from PyQt6.QtCore import Qt, QRectF, QPointF

class MockupDialog(QDialog):
    def __init__(self, source_scene: QGraphicsScene, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Aperçu T-Shirt")
        self.resize(1000, 800)
        
        self.source_scene = source_scene
        self.ink_color = QColor(0, 0, 0) # Default Black
        
        # Main Layout
        self.layout = QHBoxLayout(self)
        
        # Left: Controls
        self.controls_layout = QVBoxLayout()
        self.layout.addLayout(self.controls_layout, 1)
        
        self.lbl_info = QLabel("Glissez le design pour le positionner.\nLe fond blanc est transparent.")
        self.controls_layout.addWidget(self.lbl_info)
        
        self.btn_color = QPushButton("Changer la Couleur de l'Encre")
        self.btn_color.clicked.connect(self.choose_color)
        self.controls_layout.addWidget(self.btn_color)
        
        self.controls_layout.addStretch()
        
        self.close_btn = QPushButton("Fermer")
        self.close_btn.clicked.connect(self.close)
        self.controls_layout.addWidget(self.close_btn)
        
        # Right: Mockup View
        self.view = QGraphicsView()
        self.scene = QGraphicsScene()
        self.view.setScene(self.scene)
        self.layout.addWidget(self.view, 4)
        
        self.setup_mockup()
        
    def choose_color(self):
        color = QColorDialog.getColor(self.ink_color, self, "Choisir la Couleur d'Encre SolarFast")
        if color.isValid():
            self.ink_color = color
            self.refresh_design_overlay()

    def setup_mockup(self):
        # 1. Load T-Shirt Background
        import os
        asset_path = os.path.join(os.path.dirname(__file__), "..", "assets", "tshirt_mockup.png")
        if os.path.exists(asset_path):
            tshirt_img = QImage(asset_path)
            # Scale for display
            if tshirt_img.width() > 1000:
                 tshirt_img = tshirt_img.scaled(1000, 1000, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        else:
            tshirt_img = QImage(800, 800, QImage.Format.Format_ARGB32)
            tshirt_img.fill(Qt.GlobalColor.gray)
            
        self.tshirt_pixmap = QPixmap.fromImage(tshirt_img)
        self.tshirt_item = self.scene.addPixmap(self.tshirt_pixmap)
        self.tshirt_item.setZValue(0)
        self.tshirt_item.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, False)
        
        # Fit view
        self.scene.setSceneRect(QRectF(self.tshirt_pixmap.rect()))
        
        # 2. Add Design Item Placeholder
        self.design_item = QGraphicsPixmapItem()
        self.design_item.setZValue(10)
        self.design_item.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.design_item.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.scene.addItem(self.design_item)
        
        self.refresh_design_overlay()
        
    def refresh_design_overlay(self):
        # Render Source Scene
        scene_rect = self.source_scene.sceneRect()
        if scene_rect.isEmpty(): return

        # Render at reasonable resolution
        # We want it to be sharp relative to the T-shirt
        # T-Shirt is approx 800-1000px wide.
        # A4 is 2480px wide.
        # Let's target a design width that maps 1:1 visually or scaled down.
        # Let's render at full res then scale down to ~35% of shirt width for initial size?
        # Or just render at e.g. 800px width to be safe and performant.
        
        scale_factor = 800 / scene_rect.width()
        target_width = 800
        target_height = int(scene_rect.height() * scale_factor)
        
        raw_img = QImage(target_width, target_height, QImage.Format.Format_ARGB32)
        raw_img.fill(Qt.GlobalColor.white) # Start white
        
        painter = QPainter(raw_img)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.source_scene.render(painter, target=QRectF(0, 0, target_width, target_height), source=scene_rect)
        painter.end()
        
        # PROCESS IMAGE: White -> Transparent, Black -> Ink Color
        # We can use createMaskFromColor for transparency
        
        # 1. Create Alpha Mask from Grayscale brightness
        # Actually, standard approach:
        # User design is black on white.
        # We want White to be Transparent.
        # We want Black to be Ink Color.
        
        # Convert to ARGB32
        final_img = raw_img.convertToFormat(QImage.Format.Format_ARGB32)
        
        # Loop pixels or use composition?
        # Composition approach:
        # 1. Create plain color image (Ink Color)
        # 2. Use the inverted grayscale of the design as the Alpha Channel for the color image.
        
        # Invert: Black(0) -> White(255). White(255) -> Black(0).
        # We want user's Black content to be Opaque (High Alpha).
        # We want user's White content to be Transparent (Low Alpha).
        # So Inverting the source image gives us exactly the Alpha Mask we want!
        # (Original Black=0 -> Inverted=255=Opaque)
        # (Original White=255 -> Inverted=0=Transparent)
        
        gray = final_img.convertToFormat(QImage.Format.Format_Grayscale8)
        gray.invertPixels() # Now it's a mask where Ink is White (255) and Bg is Black (0)
        
        # Create solid color image
        ink_layer = QImage(target_width, target_height, QImage.Format.Format_ARGB32)
        ink_layer.fill(self.ink_color)
        
        # Apply mask to alpha channel
        ink_layer.setAlphaChannel(gray)
        
        # Set to item
        self.design_item.setPixmap(QPixmap.fromImage(ink_layer))
        
        # Center initially if first time?
        if self.design_item.pos().isNull():
            shirt_rect = self.tshirt_pixmap.rect()
            # Default scale: Make it fit nicely on chest
            # Say 1/3 of shirt width
            start_scale = (shirt_rect.width() * 0.35) / target_width
            self.design_item.setScale(start_scale)
            
            # Position
            center_x = (shirt_rect.width() - (target_width * start_scale)) / 2
            center_y = shirt_rect.height() * 0.25
            self.design_item.setPos(center_x, center_y)
