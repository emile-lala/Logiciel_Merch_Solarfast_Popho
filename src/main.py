import sys
import os
from PyQt6.QtWidgets import QApplication
from ui.mainwindow import MainWindow

def main():
    app = QApplication(sys.argv)
    
    # Ensure High DPI support (Crisp on Mac retina)
    # Note: In Qt6 high DPI is often enabled by default, but we'll check scaling if needed later.

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
