# main.py
import sys
import logging
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from src.ui.main_window import MainWindow

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

def main():
    try:
        # Initialize the application
        app = QApplication(sys.argv)
        app.setApplicationName("Log Signal Validator")
        app.setApplicationVersion("1.0.0")
        
        # Set default font
        font = QFont('Arial', 10)
        app.setFont(font)
        
        # Fix font issues on macOS
        if sys.platform == 'darwin':
            font = QFont('Helvetica', 12)
            app.setFont(font)
        
        # Create and show the main window
        main_window = MainWindow(app)
        main_window.show()
        
        # Start the event loop
        sys.exit(app.exec())
        
    except Exception as e:
        logger.exception("Application error")
        sys.exit(1)

if __name__ == "__main__":
    main()