import os
import pandas as pd
from typing import Dict, List, Any, Optional, Union
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import LineChart, Reference, BarChart, PieChart
from openpyxl.chart.label import DataLabelList
from datetime import datetime
import tempfile

class ExcelExporter:
    """
    Handles exporting analysis results to Excel format using openpyxl.
    """
    
    def __init__(self, output_path: str, config: Optional[Dict] = None):
        """
        Initialize the Excel exporter.
        
        Args:
            output_path: Path where the Excel file will be saved.
            config: Configuration dictionary for the Excel export.
        """
        self.output_path = output_path
        self.config = config or {}
        self.workbook = Workbook()
        self.styles = self._setup_styles()
        
        # Remove the default sheet created by openpyxl
        if 'Sheet' in self.workbook.sheetnames:
            self.workbook.remove(self.workbook['Sheet'])
    
    def _setup_styles(self) -> Dict[str, Dict]:
        """Set up cell styles for the Excel workbook."""
        return {
            'header': {
                'font': Font(bold=True, color='FFFFFF'),
                'fill': PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid'),
                'alignment': Alignment(horizontal='center', vertical='center', wrap_text=True),
                'border': Border(
                    left=Side(style='thin'),
                    right=Side(style='thin'),
                    top=Side(style='thin'),
                    bottom=Side(style='thin')
                )
            },
            'subheader': {
                'font': Font(bold=True, color='000000'),
                'fill': PatternFill(start_color='D9E1F2', end_color='D9E1F2', fill_type='solid'),
                'alignment': Alignment(horizontal='left', vertical='center')
            },
            'data': {
                'font': Font(size=10),
                'alignment': Alignment(vertical='center')
            },
            'warning': {
                'fill': PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')
            },
            'error': {
                'fill': PatternFill(start_color='F8CBAD', end_color='F8CBAD', fill_type='solid')
            },
            'critical': {
                'fill': PatternFill(start_color='FF0000', end_color='FF0000', fill_type='solid'),
                'font': Font(color='FFFFFF')
            },
            'success': {
                'fill': PatternFill(start_color='C6E0B4', end_color='C6E0B4', fill_type='solid')
            },
            'hyperlink': {
                'font': Font(color='0000FF', underline='single')
            },
            'number': {
                'number_format': '0.00'
            },
            'timestamp': {
                'number_format': 'YYYY-MM-DD HH:MM:SS.000'
            },
            'duration': {
                'number_format': 'HH:MM:SS.000'
            }
        }
    
    def generate_report(self, analysis_results: Dict) -> str:
        """
        Generate an Excel report from the analysis results.
        
        Args:
            analysis_results: Dictionary containing analysis results from LogAnalyzer.
            
        Returns:
            Path to the generated Excel file.
        """
        try:
            # Create worksheets
            self._create_summary_sheet(analysis_results)
            
            if 'signals' in analysis_results and analysis_results['signals']:
                self._create_signal_sheets(analysis_results)
            
            if 'timing' in analysis_results and analysis_results['timing']:
                self._create_timing_sheet(analysis_results)
            
            if 'anomalies' in analysis_results and analysis_results['anomalies']:
                self._create_anomalies_sheet(analysis_results)
            
            # Save the workbook
            self.workbook.save(self.output_path)
            return self.output_path
            
        except Exception as e:
            raise Exception(f"Error generating Excel report: {str(e)}")
    
    def _create_summary_sheet(self, analysis_results: Dict) -> None:
        """Create the summary worksheet."""
        ws = self.workbook.create_sheet("Summary")
        ws.sheet_view.showGridLines = False
        
        # Add title
        title = "Log Signal Analysis Report"
        ws.merge_cells('A1:D1')
        ws['A1'] = title
        ws['A1'].font = Font(size=16, bold=True)
        ws.row_dimensions[1].height = 30
        
        # Add timestamp
        ws['A2'] = f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ws['A2'].font = Font(italic=True)
        
        # Add metadata
        ws.merge_cells('A4:B4')
        ws['A4'] = "File Information"
        self._apply_style(ws['A4'], 'subheader')
        
        metadata = analysis_results.get('metadata', {})
        ws['A5'] = "File Path:"
        ws['B5'] = metadata.get('file_path', 'N/A')
        ws['A6'] = "File Type:"
        ws['B6'] = metadata.get('file_type', 'N/A')
        ws['A7'] = "Start Time:"
        ws['B7'] = self._format_timestamp(metadata.get('start_time'))
        ws['A8'] = "End Time:"
        ws['B8'] = self._format_timestamp(metadata.get('end_time'))
        ws['A9'] = "Duration:"
        ws['B9'] = self._format_duration(metadata.get('duration'))
        
        # Add statistics
        ws.merge_cells('D4:F4')
        ws['D4'] = "Statistics"
        self._apply_style(ws['D4'], 'subheader')
        
        ws['D5'] = "Message Count:"
        ws['E5'] = metadata.get('message_count', 0)
        ws['D6'] = "Signal Count:"
        ws['E6'] = metadata.get('signal_count', 0)
        ws['D7'] = "Anomalies Detected:"
        ws['E7'] = metadata.get('anomaly_count', 0)
        
        # Add timing information if available
        if 'timing' in analysis_results and analysis_results['timing']:
            timing = analysis_results['timing']
            ws['D8'] = "Average Interval:"
            ws['E8'] = timing.get('avg_interval', 0)
            ws['E8'].number_format = '0.000" s"'
            ws['D9'] = "Max Interval:"
            ws['E9'] = timing.get('max_interval', 0)
            ws['E9'].number_format = '0.000" s"'
        
        # Add anomaly summary if available
        if 'anomalies' in analysis_results and analysis_results['anomalies']:
            ws.merge_cells('A11:B11')
            ws['A11'] = "Anomaly Summary"
            self._apply_style(ws['A11'], 'subheader')
            
            # Group anomalies by type and severity
            anomalies = analysis_results['anomalies']
            anomaly_types = {}
            severity_counts = {}
            
            for anomaly in anomalies:
                # Count by type
                anomaly_type = anomaly.get('type', 'unknown')
                anomaly_types[anomaly_type] = anomaly_types.get(anomaly_type, 0) + 1
                
                # Count by severity
                severity = anomaly.get('severity', 'info')
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            # Add anomaly type distribution
            ws['A12'] = "Anomaly Type"
            ws['B12'] = "Count"
            self._apply_style(ws['A12'], 'header')
            self._apply_style(ws['B12'], 'header')
            
            row = 13
            for anomaly_type, count in sorted(anomaly_types.items()):
                ws[f'A{row}'] = anomaly_type
                ws[f'B{row}'] = count
                row += 1
            
            # Add severity distribution
            ws['D12'] = "Severity Level"
            ws['E12'] = "Count"
            self._apply_style(ws['D12'], 'header')
            self._apply_style(ws['E12'], 'header')
            
            row = 13
            for severity, count in sorted(severity_counts.items()):
                ws[f'D{row}'] = severity.capitalize()
                ws[f'E{row}'] = count
                
                # Apply severity-based styling
                cell = ws[f'D{row}']
                if severity == 'error':
                    self._apply_style(cell, 'error')
                elif severity == 'warning':
                    self._apply_style(cell, 'warning')
                elif severity == 'critical':
                    self._apply_style(cell, 'critical')
                
                row += 1
            
            # Add pie charts for visualization
            self._add_pie_chart(
                ws, 
                'Anomaly Types', 
                f'A{row+2}', 
                list(anomaly_types.keys()),
                list(anomaly_types.values())
            )
            
            self._add_pie_chart(
                ws,
                'Severity Levels',
                f'D{row+2}',
                [s.capitalize() for s in severity_counts.keys()],
                list(severity_counts.values())
            )
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 40
        ws.column_dimensions['D'].width = 20
        ws.column_dimensions['E'].width = 15
    
    def _create_signal_sheets(self, analysis_results: Dict) -> None:
        """Create worksheets for each signal."""
        signals = analysis_results.get('signals', {})
        
        # Create a summary sheet for all signals
        ws_summary = self.workbook.create_sheet("Signals Summary")
        
        # Add headers
        headers = [
            "Signal Name", "Count", "Min", "Max", "Mean", "Median", 
            "Std Dev", "Variance", "Anomalies"
        ]
        
        for col, header in enumerate(headers, 1):
            cell = ws_summary.cell(row=1, column=col, value=header)
            self._apply_style(cell, 'header')
        
        # Add signal data
        row = 2
        for signal_name, signal_data in signals.items():
            stats = signal_data.get('statistics', {})
            anomalies = signal_data.get('anomalies', [])
            
            ws_summary.cell(row=row, column=1, value=signal_name)
            ws_summary.cell(row=row, column=2, value=stats.get('count', 0))
            ws_summary.cell(row=row, column=3, value=stats.get('min', 0))
            ws_summary.cell(row=row, column=4, value=stats.get('max', 0))
            ws_summary.cell(row=row, column=5, value=stats.get('mean', 0))
            ws_summary.cell(row=row, column=6, value=stats.get('median', 0))
            ws_summary.cell(row=row, column=7, value=stats.get('std', 0))
            ws_summary.cell(row=row, column=8, value=stats.get('variance', 0))
            ws_summary.cell(row=row, column=9, value=len(anomalies))
            
            # Apply number formatting
            for col in range(3, 9):
                cell = ws_summary.cell(row=row, column=col)
                cell.number_format = '0.00'
            
            row += 1
        
        # Adjust column widths
        for col in range(1, 10):
            ws_summary.column_dimensions[get_column_letter(col)].width = 12
        ws_summary.column_dimensions['A'].width = 30  # Signal name column
        
        # Create individual sheets for each signal with detailed data and charts
        for signal_name, signal_data in signals.items():
            # Skip if no data points
            if 'values' not in signal_data or not signal_data['values']:
                continue
                
            # Create a sheet for this signal (with a safe name)
            safe_name = self._get_safe_sheet_name(signal_name)
            ws = self.workbook.create_sheet(safe_name[:31])  # Excel sheet name limit
            
            # Add signal name as title
            ws.merge_cells('A1:D1')
            ws['A1'] = f"Signal: {signal_name}"
            ws['A1'].font = Font(size=14, bold=True)
            ws.row_dimensions[1].height = 25
            
            # Add statistics
            stats = signal_data.get('statistics', {})
            ws['A3'] = "Statistics"
            self._apply_style(ws['A3'], 'subheader')
            
            ws['A4'] = "Count:"
            ws['B4'] = stats.get('count', 0)
            ws['A5'] = "Min:"
            ws['B5'] = stats.get('min', 0)
            ws['A6'] = "Max:"
            ws['B6'] = stats.get('max', 0)
            ws['A7'] = "Mean:"
            ws['B7'] = stats.get('mean', 0)
            ws['A8'] = "Median:"
            ws['B8'] = stats.get('median', 0)
            ws['A9'] = "Std Dev:"
            ws['B9'] = stats.get('std', 0)
            ws['A10'] = "Variance:"
            ws['B10'] = stats.get('variance', 0)
            
            # Apply number formatting
            for row in range(4, 11):
                cell = ws[f'B{row}']
                cell.number_format = '0.00'
            
            # Add data table
            ws['A12'] = "Timestamp"
            ws['B12'] = "Value"
            ws['C12'] = "Anomaly"
            
            self._apply_style(ws['A12'], 'header')
            self._apply_style(ws['B12'], 'header')
            self._apply_style(ws['C12'], 'header')
            
            timestamps = signal_data.get('timestamps', [])
            values = signal_data.get('values', [])
            anomalies = signal_data.get('anomalies', [])
            anomaly_indices = {a.get('index') for a in anomalies if 'index' in a}
            
            for i, (ts, val) in enumerate(zip(timestamps, values)):
                row_num = i + 13  # Start from row 13
                ws[f'A{row_num}'] = ts
                ws[f'B{row_num}'] = val
                
                if i in anomaly_indices:
                    ws[f'C{row_num}'] = "Yes"
                    self._apply_style(ws[f'C{row_num}'], 'error')
                else:
                    ws[f'C{row_num}'] = "No"
            
            # Add a line chart for the signal
            if len(values) > 1:
                chart = LineChart()
                chart.title = f"Signal: {signal_name}"
                chart.x_axis.title = "Time"
                chart.y_axis.title = "Value"
                
                # Use a sample of points for better performance with large datasets
                max_points = 1000
                step = max(1, len(values) // max_points)
                data_len = len(values[::step])
                
                # Add data to the chart
                data = Reference(ws, min_col=2, min_row=12, max_row=12+data_len-1)
                cats = Reference(ws, min_col=1, min_row=13, max_row=13+data_len-1)
                
                chart.add_data(data, titles_from_data=True)
                chart.set_categories(cats)
                
                # Style the chart
                chart.style = 2
                chart.height = 12
                chart.width = 20
                
                # Add the chart to the worksheet
                ws.add_chart(chart, "E3")
            
            # Add anomaly details if any
            if anomalies:
                ws['E12'] = "Anomaly Type"
                ws['F12'] = "Severity"
                ws['G12'] = "Message"
                
                self._apply_style(ws['E12'], 'header')
                self._apply_style(ws['F12'], 'header')
                self._apply_style(ws['G12'], 'header')
                
                for i, anomaly in enumerate(anomalies[:50]):  # Limit to first 50 anomalies
                    row_num = i + 13
                    ws[f'E{row_num}'] = anomaly.get('type', 'N/A')
                    ws[f'F{row_num}'] = anomaly.get('severity', 'info').capitalize()
                    ws[f'G{row_num}'] = str(anomaly.get('message', ''))
                    
                    # Apply severity-based styling
                    severity = anomaly.get('severity', 'info')
                    if severity == 'error':
                        self._apply_style(ws[f'F{row_num}'], 'error')
                    elif severity == 'warning':
                        self._apply_style(ws[f'F{row_num}'], 'warning')
                    elif severity == 'critical':
                        self._apply_style(ws[f'F{row_num}'], 'critical')
                
                # Add a note if there are more anomalies
                if len(anomalies) > 50:
                    ws[f'E{len(anomalies) + 14}'] = f"... and {len(anomalies) - 50} more anomalies not shown"
            
            # Adjust column widths
            ws.column_dimensions['A'].width = 20  # Timestamp
            ws.column_dimensions['B'].width = 15  # Value
            ws.column_dimensions['C'].width = 12  # Anomaly
            ws.column_dimensions['E'].width = 20  # Anomaly Type
            ws.column_dimensions['F'].width = 12  # Severity
            ws.column_dimensions['G'].width = 40  # Message
    
    def _create_timing_sheet(self, analysis_results: Dict) -> None:
        """Create a worksheet with timing analysis."""
        timing_data = analysis_results.get('timing', {})
        if not timing_data:
            return
        
        ws = self.workbook.create_sheet("Timing Analysis")
        
        # Add title
        ws.merge_cells('A1:C1')
        ws['A1'] = "Timing Analysis"
        ws['A1'].font = Font(size=14, bold=True)
        ws.row_dimensions[1].height = 25
        
        # Add timing statistics
        ws['A3'] = "Metric"
        ws['B3'] = "Value"
        
        self._apply_style(ws['A3'], 'header')
        self._apply_style(ws['B3'], 'header')
        
        metrics = [
            ("Message Count", timing_data.get('message_count', 0), '0'),
            ("Duration", timing_data.get('duration_seconds', 0), '0.000" s"'),
            ("Average Interval", timing_data.get('avg_interval', 0), '0.000" s"'),
            ("Minimum Interval", timing_data.get('min_interval', 0), '0.000" s"'),
            ("Maximum Interval", timing_data.get('max_interval', 0), '0.000" s"'),
            ("Standard Deviation", timing_data.get('std_interval', 0), '0.000" s"'),
            ("Missing Timestamps", timing_data.get('missing_timestamps', 0), '0'),
            ("Duplicate Timestamps", timing_data.get('duplicate_timestamps', 0), '0')
        ]
        
        for i, (label, value, fmt) in enumerate(metrics, 4):
            ws[f'A{i}'] = label
            cell = ws[f'B{i}']
            cell.value = value
            if fmt:
                cell.number_format = fmt
        
        # Add interval histogram if we have timing data
        if 'intervals' in timing_data and timing_data['intervals']:
            intervals = timing_data['intervals']
            
            # Add histogram data
            ws['D3'] = "Interval (ms)"
            ws['E3'] = "Frequency"
            
            self._apply_style(ws['D3'], 'header')
            self._apply_style(ws['E3'], 'header')
            
            # Create bins for the histogram
            max_val = max(intervals) * 1000  # Convert to ms
            bin_size = max(1, int(max_val / 20))  # Aim for ~20 bins
            bins = range(0, int(max_val) + bin_size, bin_size)
            
            # Count frequencies
            hist, _ = np.histogram([x * 1000 for x in intervals], bins=bins)
            
            for i, (bin_start, count) in enumerate(zip(bins, hist), 4):
                if i >= 4 + len(hist):
                    break
                    
                ws[f'D{i}'] = f"{bin_start}-{bin_start + bin_size}"
                ws[f'E{i}'] = count
            
            # Create a bar chart for the histogram
            chart = BarChart()
            chart.type = 'col'
            chart.style = 10
            chart.title = 'Message Interval Distribution'
            chart.x_axis.title = 'Interval (ms)'
            chart.y_axis.title = 'Frequency'
            
            data = Reference(ws, min_col=5, min_row=3, max_row=3+len(hist))
            cats = Reference(ws, min_col=4, min_row=4, max_row=4+len(hist)-1)
            
            chart.add_data(data, titles_from_data=False)
            chart.set_categories(cats)
            
            chart.height = 10
            chart.width = 15
            
            ws.add_chart(chart, "G3")
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['D'].width = 20
        ws.column_dimensions['E'].width = 15
    
    def _create_anomalies_sheet(self, analysis_results: Dict) -> None:
        """Create a worksheet with all detected anomalies."""
        anomalies = analysis_results.get('anomalies', [])
        if not anomalies:
            return
        
        ws = self.workbook.create_sheet("Anomalies")
        
        # Add title
        ws.merge_cells('A1:E1')
        ws['A1'] = f"Detected Anomalies ({len(anomalies)} total)"
        ws['A1'].font = Font(size=14, bold=True)
        ws.row_dimensions[1].height = 25
        
        # Add headers
        headers = ["Timestamp", "Type", "Severity", "Signal", "Message", "Details"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=header)
            self._apply_style(cell, 'header')
        
        # Add anomaly data
        for i, anomaly in enumerate(anomalies[:1000]):  # Limit to first 1000 anomalies
            row = i + 4
            
            ws.cell(row=row, column=1, value=self._format_timestamp(anomaly.get('timestamp')))
            ws.cell(row=row, column=2, value=anomaly.get('type', 'N/A'))
            
            severity_cell = ws.cell(row=row, column=3, value=anomaly.get('severity', 'info').capitalize())
            ws.cell(row=row, column=4, value=anomaly.get('signal', 'N/A'))
            ws.cell(row=row, column=5, value=str(anomaly.get('message', '')))
            ws.cell(row=row, column=6, value=str(anomaly.get('details', '')))
            
            # Apply severity-based styling
            severity = anomaly.get('severity', 'info')
            if severity == 'error':
                self._apply_style(severity_cell, 'error')
            elif severity == 'warning':
                self._apply_style(severity_cell, 'warning')
            elif severity == 'critical':
                self._apply_style(severity_cell, 'critical')
        
        # Add a note if there are more anomalies
        if len(anomalies) > 1000:
            ws[f'A{len(anomalies) + 5}'] = f"... and {len(anomalies) - 1000} more anomalies not shown"
        
        # Adjust column widths
        ws.column_dimensions['A'].width = 20  # Timestamp
        ws.column_dimensions['B'].width = 20  # Type
        ws.column_dimensions['C'].width = 12  # Severity
        ws.column_dimensions['D'].width = 20  # Signal
        ws.column_dimensions['E'].width = 40  # Message
        ws.column_dimensions['F'].width = 60  # Details
    
    def _add_pie_chart(self, ws, title: str, anchor: str, labels: List[str], values: List[float]) -> None:
        """Add a pie chart to the worksheet."""
        if not labels or not values:
            return
        
        # Create a pie chart
        pie = PieChart()
        
        # Add data to the chart
        pie_data = Reference(ws, min_col=2, min_row=13, max_row=13+len(labels)-1)
        pie_cats = Reference(ws, min_col=1, min_row=14, max_row=14+len(labels)-1)
        
        pie.add_data(pie_data, titles_from_data=False)
        pie.set_categories(pie_cats)
        pie.title = title
        
        # Style the chart
        pie.height = 10
        pie.width = 12
        
        # Add data labels
        pie.dataLabels = DataLabelList()
        pie.dataLabels.showPercent = True
        pie.dataLabels.showVal = True
        pie.dataLabels.showCatName = True
        
        # Add the chart to the worksheet
        ws.add_chart(pie, anchor)
    
    def _apply_style(self, cell, style_name: str) -> None:
        """Apply a predefined style to a cell."""
        if style_name not in self.styles:
            return
            
        style = self.styles[style_name]
        
        if 'font' in style:
            for key, value in style['font'].__dict__.items():
                if not key.startswith('_'):
                    setattr(cell.font, key, value)
        
        if 'fill' in style:
            for key, value in style['fill'].__dict__.items():
                if not key.startswith('_'):
                    setattr(cell.fill, key, value)
        
        if 'alignment' in style:
            for key, value in style['alignment'].__dict__.items():
                if not key.startswith('_'):
                    setattr(cell.alignment, key, value)
        
        if 'border' in style:
            for key, value in style['border'].__dict__.items():
                if not key.startswith('_'):
                    setattr(cell.border, key, value)
        
        if 'number_format' in style:
            cell.number_format = style['number_format']
    
    def _format_timestamp(self, timestamp: Optional[float]) -> str:
        """Format a timestamp for display."""
        if timestamp is None:
            return 'N/A'
        
        try:
            # If it's a Unix timestamp (seconds since epoch)
            if timestamp > 1e9:  # Roughly before year 2000
                return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
            else:
                # Assume it's a relative time in seconds
                return f"{float(timestamp):.6f} s"
        except (ValueError, TypeError, OSError):
            return str(timestamp)
    
    def _format_duration(self, seconds: Optional[float]) -> str:
        """Format a duration in seconds to a human-readable string."""
        if seconds is None:
            return 'N/A'
            
        try:
            seconds = float(seconds)
            if seconds < 1e-6:  # Less than 1 microsecond
                return f"{seconds * 1e9:.2f} ns"
            elif seconds < 1e-3:  # Less than 1 millisecond
                return f"{seconds * 1e6:.2f} µs"
            elif seconds < 1:  # Less than 1 second
                return f"{seconds * 1000:.2f} ms"
            elif seconds < 60:  # Less than 1 minute
                return f"{seconds:.3f} s"
            else:  # Minutes and seconds
                minutes = int(seconds // 60)
                secs = seconds % 60
                return f"{minutes}m {secs:.1f}s"
        except (ValueError, TypeError):
            return str(seconds)
    
    @staticmethod
    def _get_safe_sheet_name(name: str, max_length: int = 31) -> str:
        """
        Convert a string to a valid Excel sheet name.
        
        Args:
            name: The original sheet name.
            max_length: Maximum allowed length for the sheet name (Excel limit is 31).
            
        Returns:
            A valid Excel sheet name.
        """
        # Replace invalid characters with underscore
        invalid_chars = ['*', ':', '/', '\\', '?', '[', ']']
        for char in invalid_chars:
            name = name.replace(char, '_')
        
        # Trim to max length if needed
        if len(name) > max_length:
            name = name[:max_length-3] + '...'
        
        # Ensure the name doesn't start or end with an apostrophe
        name = name.strip("'")
        
        # Ensure the name is not empty
        if not name:
            name = f"Sheet_{int(datetime.now().timestamp())}"
        
        return name
