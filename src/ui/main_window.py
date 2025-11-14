# src/ui/main_window.py
from PyQt6.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QTabWidget, QTableWidget,
    QTableWidgetItem, QLabel, QFileDialog, QMessageBox, QStatusBar,
    QHeaderView, QTextEdit, QHBoxLayout, QPushButton
)
from PyQt6.QtCore import Qt, QSettings, QSize
from PyQt6.QtGui import QIcon, QAction
import logging
logger = logging.getLogger(__name__)
class MainWindow(QMainWindow):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.setWindowTitle("Log Signal Validator")
        self.setMinimumSize(1024, 768)
        
        # Initialize UI
        self.init_ui()
        
        # Initialize data
        self.entries = []
        self.analysis = {}
        
    def init_ui(self):
        """Initialize the main window UI."""
        # Create central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Create toolbar
        self.create_toolbar()
        
        # Create tabs
        self.tab_widget = QTabWidget()
        layout.addWidget(self.tab_widget)
        
        # Create tabs
        self.summary_tab = QWidget()
        self.signals_tab = QWidget()
        self.anomalies_tab = QWidget()
        self.timing_tab = QWidget()
        self.errors_tab = QWidget()
        
        # Add tabs
        self.tab_widget.addTab(self.summary_tab, "Summary")
        self.tab_widget.addTab(self.signals_tab, "Signal Values")
        self.tab_widget.addTab(self.anomalies_tab, "Anomalies")
        self.tab_widget.addTab(self.timing_tab, "Timing")
        self.tab_widget.addTab(self.errors_tab, "Errors")
        
        # Initialize tab contents
        self.init_summary_tab()
        self.init_signals_tab()
        self.init_anomalies_tab()
        self.init_timing_tab()
        self.init_errors_tab()
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
        # Enable drag and drop
        self.setAcceptDrops(True)
    
    def create_toolbar(self):
        """Create the main toolbar."""
        toolbar = self.addToolBar("Main Toolbar")
        
        # Open file action
        open_action = QAction("Open File", self)
        open_action.triggered.connect(self.open_file)
        toolbar.addAction(open_action)
        
        # Export actions
        export_pdf = QAction("Export PDF", self)
        export_pdf.triggered.connect(self.export_pdf)
        toolbar.addAction(export_pdf)
        
        export_excel = QAction("Export Excel", self)
        export_excel.triggered.connect(self.export_excel)
        toolbar.addAction(export_excel)
    
    def init_summary_tab(self):
        """Initialize the summary tab."""
        layout = QVBoxLayout(self.summary_tab)
        self.summary_text = QTextEdit()
        self.summary_text.setReadOnly(True)
        layout.addWidget(self.summary_text)
    
    def init_signals_tab(self):
        """Initialize the signals tab."""
        layout = QVBoxLayout(self.signals_tab)
        self.signals_table = QTableWidget()
        self.signals_table.setColumnCount(5)
        self.signals_table.setHorizontalHeaderLabels(["Signal", "Count", "First Seen", "Last Seen", "Sample Messages"])
        self.signals_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.signals_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.signals_table)
    
    def init_anomalies_tab(self):
        """Initialize the anomalies tab."""
        layout = QVBoxLayout(self.anomalies_tab)
        self.anomalies_table = QTableWidget()
        self.anomalies_table.setColumnCount(4)
        self.anomalies_table.setHorizontalHeaderLabels(["Timestamp", "Type", "Signal", "Message"])
        self.anomalies_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.anomalies_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.anomalies_table)
    
    def init_timing_tab(self):
        """Initialize the timing tab."""
        layout = QVBoxLayout(self.timing_tab)
        self.timing_text = QTextEdit()
        self.timing_text.setReadOnly(True)
        layout.addWidget(self.timing_text)
    
    def init_errors_tab(self):
        """Initialize the errors tab."""
        layout = QVBoxLayout(self.errors_tab)
        self.errors_table = QTableWidget()
        self.errors_table.setColumnCount(3)
        self.errors_table.setHorizontalHeaderLabels(["Timestamp", "Signal", "Error Message"])
        self.errors_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.errors_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.errors_table)
    
    def open_file(self):
        """Open a log file for analysis."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Log File",
            "",
            "Log Files (*.log *.txt *.blf);;All Files (*)"
        )
        
        if file_path:
            self.process_file(file_path)
    
    def process_file(self, file_path: str):
        """Process the selected log file."""
        try:
            from src.parsers.log_parser import LogParser
            from src.analysis.log_analyzer import LogAnalyzer
            
            self.status_bar.showMessage(f"Processing {file_path}...")
            self.app.processEvents()  # Update UI
            
            # Parse the log file
            parser = LogParser(file_path)
            self.entries = parser.parse()
            
            if not self.entries:
                QMessageBox.warning(self, "Empty Log", "The log file is empty or could not be parsed.")
                self.status_bar.showMessage("No entries found in log file")
                return
            
            # Analyze the log entries
            analyzer = LogAnalyzer(self.entries)
            self.analysis = analyzer.analyze()
            
            # Update the UI with the results
            self.update_ui()
            
            self.status_bar.showMessage(f"Loaded {len(self.entries)} entries from {file_path}")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error processing file: {str(e)}")
            self.status_bar.showMessage(f"Error: {str(e)}")
            logger.exception("Error processing file")
    
    def update_ui(self):
        """Update all UI elements with the current analysis."""
        self.update_summary_tab()
        self.update_signals_tab()
        self.update_anomalies_tab()
        self.update_timing_tab()
        self.update_errors_tab()
    
    def update_summary_tab(self):
        """Update the summary tab with analysis results."""
        if not self.analysis or 'summary' not in self.analysis:
            self.summary_text.setPlainText("No analysis data available")
            return
            
        summary = self.analysis['summary']
        text = [
            "=== Log File Summary ===",
            f"Total entries: {summary.get('total_entries', 0):,}",
            f"Unique signals: {summary.get('unique_signals', 0):,}",
            f"Warnings: {summary.get('warnings', 0):,}",
            f"Errors: {summary.get('errors', 0):,}",
            ""
        ]
        
        if summary.get('has_timestamps'):
            first_ts = summary.get('first_timestamp')
            last_ts = summary.get('last_timestamp')
            if first_ts and last_ts:
                duration = (last_ts - first_ts).total_seconds()
                text.extend([
                    "=== Time Information ===",
                    f"First entry: {first_ts}",
                    f"Last entry: {last_ts}",
                    f"Duration: {duration:.2f} seconds",
                    ""
                ])
        
        self.summary_text.setPlainText("\n".join(text))
    
    def update_signals_tab(self):
        """Update the signals tab with signal statistics."""
        if not self.analysis or 'signals' not in self.analysis:
            return
            
        signals = self.analysis['signals']
        self.signals_table.setRowCount(len(signals))
        
        for i, (signal, stats) in enumerate(signals.items()):
            self.signals_table.setItem(i, 0, QTableWidgetItem(signal))
            self.signals_table.setItem(i, 1, QTableWidgetItem(str(stats['count'])))
            self.signals_table.setItem(i, 2, QTableWidgetItem(
                stats['first_seen'].strftime('%Y-%m-%d %H:%M:%S') if stats['first_seen'] else 'N/A'
            ))
            self.signals_table.setItem(i, 3, QTableWidgetItem(
                stats['last_seen'].strftime('%Y-%m-%d %H:%M:%S') if stats['last_seen'] else 'N/A'
            ))
            self.signals_table.setItem(i, 4, QTableWidgetItem(
                "\n".join(str(m) for m in stats['last_messages'][:3])
            ))
    
    def update_anomalies_tab(self):
        """Update the anomalies tab with detected anomalies."""
        if not self.analysis or 'anomalies' not in self.analysis:
            return
            
        anomalies = self.analysis['anomalies']
        self.anomalies_table.setRowCount(len(anomalies))
        
        for i, anomaly in enumerate(anomalies):
            self.anomalies_table.setItem(i, 0, QTableWidgetItem(
                anomaly['timestamp'].strftime('%Y-%m-%d %H:%M:%S') if anomaly['timestamp'] else 'N/A'
            ))
            self.anomalies_table.setItem(i, 1, QTableWidgetItem(anomaly.get('type', '').upper()))
            self.anomalies_table.setItem(i, 2, QTableWidgetItem(anomaly.get('signal', '')))
            self.anomalies_table.setItem(i, 3, QTableWidgetItem(anomaly.get('message', '')))
    
    def update_timing_tab(self):
        """Update the timing tab with timing information."""
        if not self.analysis or 'timing' not in self.analysis:
            self.timing_text.setPlainText("No timing information available")
            return
            
        timing = self.analysis['timing']
        if timing.get('status') != 'ok':
            self.timing_text.setPlainText("Insufficient timing data")
            return
            
        text = [
            "=== Timing Statistics ===",
            f"Total time: {timing.get('total_time', 0):.2f} seconds",
            f"Number of entries: {timing.get('entry_count', 0):,}",
            f"Average delta: {timing.get('avg_delta', 0):.6f} seconds",
            f"Minimum delta: {timing.get('min_delta', 0):.6f} seconds",
            f"Maximum delta: {timing.get('max_delta', 0):.6f} seconds",
            "",
            "Note: Deltas are calculated between consecutive log entries with valid timestamps."
        ]
        
        self.timing_text.setPlainText("\n".join(text))
    
    def update_errors_tab(self):
        """Update the errors tab with error information."""
        if not self.analysis or 'errors' not in self.analysis:
            return
            
        errors = self.analysis['errors']
        self.errors_table.setRowCount(len(errors))
        
        for i, error in enumerate(errors):
            self.errors_table.setItem(i, 0, QTableWidgetItem(
                error['timestamp'].strftime('%Y-%m-%d %H:%M:%S') if error.get('timestamp') else 'N/A'
            ))
            self.errors_table.setItem(i, 1, QTableWidgetItem(error.get('signal', '')))
            self.errors_table.setItem(i, 2, QTableWidgetItem(error.get('message', '')))
    
    def export_pdf(self):
        """Export the analysis results to PDF."""
        # Placeholder for PDF export functionality
        QMessageBox.information(self, "Export PDF", "PDF export will be implemented here")
    
    def export_excel(self):
        """Export the analysis results to Excel."""
        # Placeholder for Excel export functionality
        QMessageBox.information(self, "Export Excel", "Excel export will be implemented here")
    
    def dragEnterEvent(self, event):
        """Handle drag enter event for file drag and drop."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event):
        """Handle drop event for file drag and drop."""
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            self.process_file(file_path)