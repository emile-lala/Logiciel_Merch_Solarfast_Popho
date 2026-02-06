from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFileDialog
from ui.canvas import A4Canvas
from ui.mockup import MockupDialog
from utils.image_proc import load_processed_image
from ui.items import ResizablePixmapItem

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Créateur de Merch SolarFast")
        self.setGeometry(100, 100, 1200, 800)

        self.init_ui()

    def init_ui(self):
        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main Layout (Horizontal: Toolbar/Sidebar + Canvas Area)
        main_layout = QHBoxLayout(central_widget)

        from PyQt6.QtWidgets import QGroupBox, QStyle

        # --- Sidebar ---
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setSpacing(15)

        # Helper to get standard icons
        def get_icon(standard_pixmap):
            return self.style().standardIcon(standard_pixmap)

        # 1. Images Group
        group_images = QGroupBox("Images")
        layout_images = QVBoxLayout()
        
        self.btn_import = QPushButton("Importer")
        self.btn_import.setIcon(get_icon(QStyle.StandardPixmap.SP_DialogOpenButton))
        
        self.btn_rotate_img = QPushButton("Pivoter (90°)")
        self.btn_rotate_img.setIcon(get_icon(QStyle.StandardPixmap.SP_BrowserReload))
        
        self.btn_delete_img = QPushButton("Supprimer")
        self.btn_delete_img.setIcon(get_icon(QStyle.StandardPixmap.SP_TrashIcon))
        
        layout_images.addWidget(self.btn_import)
        layout_images.addWidget(self.btn_rotate_img)
        layout_images.addWidget(self.btn_delete_img)
        group_images.setLayout(layout_images)
        
        # 2. Pages Group
        group_pages = QGroupBox("Pages / Papier")
        layout_pages = QVBoxLayout()
        
        self.btn_add_page = QPushButton("Ajouter Page")
        self.btn_add_page.setIcon(get_icon(QStyle.StandardPixmap.SP_FileIcon))
        
        self.btn_remove_page = QPushButton("Supprimer Page")
        self.btn_remove_page.setIcon(get_icon(QStyle.StandardPixmap.SP_DialogDiscardButton))
        
        self.btn_rotate = QPushButton("Orientation")
        # No perfect icon for "Rotate Paper", maybe SP_BrowserReload or SP_CommandLink
        self.btn_rotate.setIcon(get_icon(QStyle.StandardPixmap.SP_BrowserReload))

        layout_pages.addWidget(self.btn_add_page)
        layout_pages.addWidget(self.btn_remove_page)
        layout_pages.addWidget(self.btn_rotate)
        group_pages.setLayout(layout_pages)
        
        # 3. Export Group
        group_export = QGroupBox("Validation")
        layout_export = QVBoxLayout()
        
        self.btn_mockup = QPushButton("Aperçu T-Shirt")
        self.btn_mockup.setIcon(get_icon(QStyle.StandardPixmap.SP_DesktopIcon))
        
        self.btn_export = QPushButton("Exporter PDF")
        self.btn_export.setIcon(get_icon(QStyle.StandardPixmap.SP_DialogSaveButton))
        
        layout_export.addWidget(self.btn_mockup)
        layout_export.addWidget(self.btn_export)
        group_export.setLayout(layout_export)

        # Add groups to sidebar
        sidebar_layout.addWidget(group_images)
        sidebar_layout.addWidget(group_pages)
        sidebar_layout.addWidget(group_export)
        
        sidebar_layout.addStretch() # Push everything up

        # Canvas Area (Tabs)
        from PyQt6.QtWidgets import QTabWidget
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.remove_page_at)
        
        # Add initial page
        self.add_new_page()
        
        # Add to main layout
        main_layout.addLayout(sidebar_layout, 1) # 1 part
        main_layout.addWidget(self.tabs, 4)    # 4 parts

        self.btn_import.clicked.connect(self.import_image)
        self.btn_mockup.clicked.connect(self.show_mockup)
        self.btn_export.clicked.connect(self.export_pdf)
        self.btn_rotate.clicked.connect(self.rotate_paper)
        self.btn_rotate_img.clicked.connect(self.rotate_image)
        self.btn_delete_img.clicked.connect(self.delete_image)
        self.btn_add_page.clicked.connect(self.add_new_page)
        self.btn_remove_page.clicked.connect(self.remove_current_page)
        
    def add_new_page(self):
        new_canvas = A4Canvas()
        index = self.tabs.addTab(new_canvas, f"Page {self.tabs.count() + 1}")
        self.tabs.setCurrentIndex(index)
        
        # Fit to view after a brief moment to allow layout to settle
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(10, new_canvas.fit_to_view)
        
    def remove_current_page(self):
        self.remove_page_at(self.tabs.currentIndex())
        
    def remove_page_at(self, index):
        if self.tabs.count() > 1:
            self.tabs.removeTab(index)
            # Renumber tabs
            for i in range(self.tabs.count()):
                self.tabs.setTabText(i, f"Page {i + 1}")
        
    @property
    def current_canvas(self):
        return self.tabs.currentWidget()
        
    def showEvent(self, event):
        super().showEvent(event)
        if self.current_canvas:
            self.current_canvas.fit_to_view()
        
    def rotate_paper(self):
        canvas = self.current_canvas
        if canvas:
            new_portrait = not canvas.portrait
            canvas.set_orientation(new_portrait)
            canvas.fit_to_view()
        
    def rotate_image(self):
        canvas = self.current_canvas
        if canvas:
            items = canvas.scene.selectedItems()
            if items:
                for item in items:
                    current_rotation = item.rotation()
                    item.setRotation(current_rotation + 90)

    def delete_image(self):
        canvas = self.current_canvas
        if canvas:
            items = canvas.scene.selectedItems()
            if items:
                for item in items:
                    canvas.scene.removeItem(item)

    def import_image(self):
        canvas = self.current_canvas
        if not canvas: return

        file_path, _ = QFileDialog.getOpenFileName(
            self, "Importer une Image", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        
        if file_path:
            pixmap = load_processed_image(file_path)
            if pixmap:
                # Add to scene
                item = ResizablePixmapItem(pixmap)
                canvas.scene.addItem(item)
                item.setPos(100, 100) # Initial position
    
    def show_mockup(self):
        canvas = self.current_canvas
        if not canvas: return
        dlg = MockupDialog(canvas.scene, self)
        dlg.exec()

    def export_pdf(self):
        from utils.exporter import export_to_pdf
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Exporter en PDF", "solarfast_negatif.pdf", "Fichiers PDF (*.pdf)"
        )
        
        if file_path:
            # Hide handles on all pages? Or just current?
            # Ideally export ALL pages.
            # But the export_to_pdf currently takes a Scene.
            # We need to update export logic for multiple scenes.
            
            # For now, let's collect all scenes
            scenes = []
            for i in range(self.tabs.count()):
                widget = self.tabs.widget(i)
                if hasattr(widget, 'scene'):
                    widget.scene.clearSelection() # Hide handles
                    scenes.append(widget.scene)
            
            if not scenes: return

            # Updated export call
            success = export_to_pdf(scenes, file_path)
            if success:
                print(f"Exporté vers {file_path}")
                # Optional: Show success message box

