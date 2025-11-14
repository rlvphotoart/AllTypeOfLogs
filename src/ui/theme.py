"""Theme utilities for Log Signal Validator."""

def load_stylesheet(theme: str = "dark") -> str:
    """Return the stylesheet for the requested theme."""
    if theme == "dark":
        return """
        QMainWindow, QWidget {
            background-color: #2b2b2b;
            color: #e0e0e0;
        }
        QTabWidget::pane {
            border: 1px solid #3a3a3a;
            background: #2b2b2b;
        }
        QTabBar::tab {
            background: #3a3a3a;
            color: #e0e0e0;
            padding: 8px 16px;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }
        QTabBar::tab:selected {
            background: #4a4a4a;
            border-bottom: 2px solid #1e88e5;
        }
        QPushButton {
            background-color: #1e88e5;
            color: white;
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #2196f3;
        }
        QPushButton:disabled {
            background-color: #666666;
        }
        """
    else:
        return """
        QMainWindow, QWidget {
            background-color: #f5f5f5;
            color: #333333;
        }
        QTabWidget::pane {
            border: 1px solid #cccccc;
            background: #ffffff;
        }
        QTabBar::tab {
            background: #e0e0e0;
            color: #333333;
            padding: 8px 16px;
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }
        QTabBar::tab:selected {
            background: #ffffff;
            border-bottom: 2px solid #1e88e5;
        }
        QPushButton {
            background-color: #1e88e5;
            color: white;
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #2196f3;
        }
        QPushButton:disabled {
            background-color: #cccccc;
        }
        """
