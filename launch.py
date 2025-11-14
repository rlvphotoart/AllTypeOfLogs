#!/usr/bin/env python3
"""
Log Signal Validator - Main Application Launcher

This script initializes and starts the Log Signal Validator application.
"""
import sys
import os
from PyQt6.QtWidgets import QApplication
from src.main import LogSignalValidatorApp

def _ensure_qt_platform():
    """Configure Qt to run headless when no display server is present."""
    if os.environ.get("QT_QPA_PLATFORM"):
        return
    
    force_headless = os.environ.get("LOGSIGNAL_HEADLESS", "").lower() in {"1", "true", "yes"}
    has_display = bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
    running_in_sandbox = bool(
        os.environ.get("CODEX_SANDBOX") or
        os.environ.get("__CFBundleIdentifier") == "com.exafunction.windsurf"
    )
    running_in_ci = bool(
        os.environ.get("CI") or
        os.environ.get("GITHUB_ACTIONS")
    )
    
    should_force_offscreen = force_headless or (
        not has_display and (
            sys.platform.startswith("linux") or
            running_in_sandbox or
            running_in_ci
        )
    )
    
    if should_force_offscreen:
        os.environ["QT_QPA_PLATFORM"] = "offscreen"

def main():
    """Entry point for the application."""
    _ensure_qt_platform()

    # Set up the application
    app = LogSignalValidatorApp(sys.argv)
    
    # Run the application
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
