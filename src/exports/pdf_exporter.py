from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.enums import TA_CENTER
import os
import tempfile
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple

class PDFExporter:
    """
    Handles exporting analysis results to PDF format using reportlab.
    """
    
    def __init__(self, output_path: str, config: Optional[Dict] = None):
        """
        Initialize the PDF exporter.
        
        Args:
            output_path: Path where the PDF will be saved.
            config: Configuration dictionary for the PDF export.
        """
        self.output_path = output_path
        self.config = config or {}
        self.temp_dir = tempfile.mkdtemp()
        
        # Set up document with landscape orientation by default
        page_size = landscape(letter) if self.config.get('landscape', True) else letter
        self.doc = SimpleDocTemplate(
            output_path,
            pagesize=page_size,
            title="Log Signal Analysis Report",
            author="Log Signal Validator",
            leftMargin=36,
            rightMargin=36,
            topMargin=36,
            bottomMargin=36
        )
        
        # Define styles
        self.styles = getSampleStyleSheet()
        self.styles.add(ParagraphStyle(
            name='Title',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=12,
            alignment=TA_CENTER
        ))
        self.styles.add(ParagraphStyle(
            name='Section',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=6,
            spaceBefore=12
        ))
        self.styles.add(ParagraphStyle(
            name='Subsection',
            parent=self.styles['Heading3'],
            fontSize=12,
            spaceAfter=6,
            spaceBefore=12
        ))
    
    def generate_report(self, analysis_results: Dict) -> str:
        """
        Generate a PDF report from the analysis results.
        
        Args:
            analysis_results: Dictionary containing analysis results from LogAnalyzer.
            
        Returns:
            Path to the generated PDF file.
        """
        elements = []
        
        # Add title
        elements.append(Paragraph("Log Signal Analysis Report", self.styles['Title']))
        elements.append(Spacer(1, 12))
        
        # Add metadata
        elements.append(Paragraph("Analysis Summary", self.styles['Section']))
        metadata = self._format_metadata(analysis_results.get('metadata', {}))
        elements.extend(metadata)
        
        # Add signal summary
        if 'signals' in analysis_results and analysis_results['signals']:
            elements.append(Paragraph("Signal Summary", self.styles['Section']))
            signal_table = self._create_signal_summary_table(analysis_results['signals'])
            elements.append(signal_table)
            elements.append(Spacer(1, 12))
        
        # Add timing analysis
        if 'timing' in analysis_results and analysis_results['timing']:
            elements.append(Paragraph("Timing Analysis", self.styles['Section']))
            timing_table = self._create_timing_table(analysis_results['timing'])
            elements.append(timing_table)
            elements.append(Spacer(1, 12))
            
            # Add timing plot if there's enough data
            if 'message_timestamps' in analysis_results.get('raw_data', {}):
                timing_plot = self._create_timing_plot(
                    analysis_results['raw_data']['message_timestamps'],
                    "Message Timing Distribution"
                )
                if timing_plot:
                    elements.append(timing_plot)
                    elements.append(Spacer(1, 12))
        
        # Add anomalies
        if 'anomalies' in analysis_results and analysis_results['anomalies']:
            elements.append(Paragraph("Detected Anomalies", self.styles['Section']))
            anomaly_table = self._create_anomaly_table(analysis_results['anomalies'])
            elements.append(anomaly_table)
            elements.append(Spacer(1, 12))
            
            # Add anomaly distribution chart
            anomaly_chart = self._create_anomaly_distribution_chart(analysis_results['anomalies'])
            if anomaly_chart:
                elements.append(anomaly_chart)
                elements.append(Spacer(1, 12))
        
        # Add detailed signal analysis if available
        if 'signals' in analysis_results and analysis_results['signals']:
            elements.append(Paragraph("Detailed Signal Analysis", self.styles['Section']))
            for signal_name, signal_data in analysis_results['signals'].items():
                elements.append(Paragraph(f"Signal: {signal_name}", self.styles['Subsection']))
                
                # Add signal statistics
                if 'statistics' in signal_data:
                    stat_table = self._create_signal_stats_table(signal_data['statistics'])
                    elements.append(stat_table)
                    elements.append(Spacer(1, 6))
                
                # Add signal plot if data is available
                if 'values' in signal_data and len(signal_data['values']) > 1:
                    signal_plot = self._create_signal_plot(
                        signal_name,
                        signal_data['timestamps'],
                        signal_data['values'],
                        signal_data.get('anomalies', [])
                    )
                    if signal_plot:
                        elements.append(signal_plot)
                        elements.append(Spacer(1, 12))
        
        # Add footer with page numbers
        def add_page_number(canvas, doc):
            page_num = canvas.getPageNumber()
            text = f"Page {page_num}"
            canvas.saveState()
            canvas.setFont('Helvetica', 9)
            canvas.drawRightString(doc.width + doc.leftMargin, 0.4 * inch, text)
            canvas.drawRightString(
                doc.width + doc.leftMargin, 
                doc.height + doc.topMargin - 0.2 * inch,
                f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            )
            canvas.restoreState()
        
        # Build the PDF
        self.doc.build(elements, onFirstPage=add_page_number, onLaterPages=add_page_number)
        
        return self.output_path
    
    def _format_metadata(self, metadata: Dict) -> List[Any]:
        """Format metadata for display in the report."""
        elements = []
        
        # Create a table with metadata
        meta_data = [
            ["File Path:", metadata.get('file_path', 'N/A')],
            ["File Type:", metadata.get('file_type', 'Unknown')],
            ["Start Time:", self._format_timestamp(metadata.get('start_time'))],
            ["End Time:", self._format_timestamp(metadata.get('end_time'))],
            ["Duration:", self._format_duration(metadata.get('duration'))],
            ["Signal Count:", str(metadata.get('signal_count', 0))],
            ["Message Count:", str(metadata.get('message_count', 0))],
            ["Anomalies Detected:", str(metadata.get('anomaly_count', 0))]
        ]
        
        table = Table(meta_data, colWidths=[100, 400])
        table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (0, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey)
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 12))
        
        return elements
    
    def _create_signal_summary_table(self, signals: Dict) -> Table:
        """Create a table summarizing the signals."""
        headers = ["Signal", "Count", "Min", "Max", "Mean", "Std Dev", "Anomalies"]
        data = [headers]
        
        for signal_name, signal_data in signals.items():
            stats = signal_data.get('statistics', {})
            anomalies = signal_data.get('anomalies', [])
            
            data.append([
                signal_name,
                str(stats.get('count', 0)),
                f"{stats.get('min', 'N/A'):.4f}" if 'min' in stats else 'N/A',
                f"{stats.get('max', 'N/A'):.4f}" if 'max' in stats else 'N/A',
                f"{stats.get('mean', 'N/A'):.4f}" if 'mean' in stats else 'N/A',
                f"{stats.get('std', 'N/A'):.4f}" if 'std' in stats else 'N/A',
                str(len(anomalies))
            ])
        
        table = Table(data, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4F81BD')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white])
        ]))
        
        # Adjust column widths
        col_widths = [150, 50, 70, 70, 70, 70, 70]
        table._argW = col_widths
        
        return table
    
    def _create_timing_table(self, timing_data: Dict) -> Table:
        """Create a table with timing analysis results."""
        data = [
            ["Metric", "Value"],
            ["Message Count", f"{timing_data.get('message_count', 0):,}"],
            ["Duration", self._format_duration(timing_data.get('duration_seconds'))],
            ["Average Interval", f"{timing_data.get('avg_interval', 0) * 1000:.2f} ms"],
            ["Minimum Interval", f"{timing_data.get('min_interval', 0) * 1000:.2f} ms"],
            ["Maximum Interval", f"{timing_data.get('max_interval', 0) * 1000:.2f} ms"],
            ["Standard Deviation", f"{timing_data.get('std_interval', 0) * 1000:.2f} ms"],
            ["Missing Timestamps", timing_data.get('missing_timestamps', 0)],
            ["Duplicate Timestamps", timing_data.get('duplicate_timestamps', 0)]
        ]
        
        table = Table(data, colWidths=[150, 100])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4F81BD')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
            ('ROWBACKGROUNDS', (1, 1), (-1, -1), [colors.whitesmoke, colors.white])
        ]))
        
        return table
    
    def _create_anomaly_table(self, anomalies: List[Dict]) -> Table:
        """Create a table of detected anomalies."""
        if not anomalies:
            return Paragraph("No anomalies detected.", self.styles['Normal'])
        
        headers = ["Time", "Type", "Severity", "Message", "Details"]
        data = [headers]
        
        for anomaly in anomalies[:100]:  # Limit to first 100 anomalies
            data.append([
                self._format_timestamp(anomaly.get('timestamp')),
                anomaly.get('type', 'N/A'),
                anomaly.get('severity', 'info').capitalize(),
                anomaly.get('message', ''),
                str(anomaly.get('details', ''))[:100] + ('...' if len(str(anomaly.get('details', ''))) > 100 else '')
            ])
        
        table = Table(data, repeatRows=1)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#C0504D')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]))
        
        # Adjust column widths
        col_widths = [80, 60, 50, 180, 150]
        table._argW = col_widths
        
        return table
    
    def _create_signal_stats_table(self, stats: Dict) -> Table:
        """Create a table with signal statistics."""
        data = [
            ["Count", f"{stats.get('count', 0):,}"],
            ["Min", f"{stats.get('min', 'N/A'):.4f}" if 'min' in stats else 'N/A'],
            ["Max", f"{stats.get('max', 'N/A'):.4f}" if 'max' in stats else 'N/A'],
            ["Mean", f"{stats.get('mean', 'N/A'):.4f}" if 'mean' in stats else 'N/A'],
            ["Median", f"{stats.get('median', 'N/A'):.4f}" if 'median' in stats else 'N/A'],
            ["Std Dev", f"{stats.get('std', 'N/A'):.4f}" if 'std' in stats else 'N/A'],
            ["Variance", f"{stats.get('variance', 'N/A'):.4f}" if 'variance' in stats else 'N/A'],
            ["Skewness", f"{stats.get('skew', 'N/A'):.4f}" if 'skew' in stats else 'N/A'],
            ["Kurtosis", f"{stats.get('kurtosis', 'N/A'):.4f}" if 'kurtosis' in stats else 'N/A']
        ]
        
        table = Table(data, colWidths=[100, 100])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9BBB59')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white])
        ]))
        
        return table
    
    def _create_timing_plot(self, timestamps: List[float], title: str = "Message Timing") -> Optional[Image]:
        """Create a plot of message timing."""
        if not timestamps or len(timestamps) < 2:
            return None
            
        try:
            # Calculate time differences between consecutive messages
            diffs = [timestamps[i] - timestamps[i-1] for i in range(1, len(timestamps))]
            
            # Create the plot
            plt.figure(figsize=(8, 4))
            plt.plot(range(len(diffs)), [d * 1000 for d in diffs], 'b-', linewidth=0.5)
            plt.title(title)
            plt.xlabel('Message Index')
            plt.ylabel('Time Since Previous (ms)')
            plt.grid(True, linestyle='--', alpha=0.7)
            
            # Save to a temporary file
            plot_path = os.path.join(self.temp_dir, "timing_plot.png")
            plt.tight_layout()
            plt.savefig(plot_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            # Return as reportlab Image
            return Image(plot_path, width=6*inch, height=3*inch)
            
        except Exception as e:
            print(f"Error creating timing plot: {str(e)}")
            return None
    
    def _create_signal_plot(self, signal_name: str, timestamps: List[float], 
                          values: List[float], anomalies: List[Dict] = None) -> Optional[Image]:
        """Create a plot of signal values over time."""
        if not timestamps or not values or len(timestamps) != len(values):
            return None
            
        try:
            plt.figure(figsize=(8, 4))
            
            # Plot the signal
            plt.plot(timestamps, values, 'b-', linewidth=0.8, label='Signal')
            
            # Highlight anomalies if any
            if anomalies:
                anomaly_times = []
                anomaly_values = []
                for anomaly in anomalies:
                    if 'index' in anomaly and anomaly['index'] < len(timestamps):
                        idx = anomaly['index']
                        anomaly_times.append(timestamps[idx])
                        anomaly_values.append(values[idx])
                
                if anomaly_times:
                    plt.scatter(anomaly_times, anomaly_values, color='red', s=30, 
                              zorder=5, label='Anomalies')
            
            plt.title(f"Signal: {signal_name}")
            plt.xlabel('Time (s)')
            plt.ylabel('Value')
            plt.grid(True, linestyle='--', alpha=0.7)
            plt.legend()
            
            # Save to a temporary file
            safe_name = "".join(c if c.isalnum() else "_" for c in signal_name)
            plot_path = os.path.join(self.temp_dir, f"signal_{safe_name}.png")
            plt.tight_layout()
            plt.savefig(plot_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            # Return as reportlab Image
            return Image(plot_path, width=6*inch, height=3*inch)
            
        except Exception as e:
            print(f"Error creating signal plot for {signal_name}: {str(e)}")
            return None
    
    def _create_anomaly_distribution_chart(self, anomalies: List[Dict]) -> Optional[Image]:
        """Create a pie chart showing the distribution of anomaly types."""
        if not anomalies:
            return None
            
        try:
            # Count anomalies by type and severity
            type_counts = {}
            severity_counts = {}
            
            for anomaly in anomalies:
                # Count by type
                anomaly_type = anomaly.get('type', 'unknown')
                type_counts[anomaly_type] = type_counts.get(anomaly_type, 0) + 1
                
                # Count by severity
                severity = anomaly.get('severity', 'info')
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
            
            # Create a figure with two subplots
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
            
            # Plot anomaly types
            if type_counts:
                labels = list(type_counts.keys())
                sizes = list(type_counts.values())
                ax1.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, 
                       colors=plt.cm.Pastel1.colors)
                ax1.set_title('By Anomaly Type')
            
            # Plot severity levels
            if severity_counts:
                labels = [s.capitalize() for s in severity_counts.keys()]
                sizes = list(severity_counts.values())
                ax2.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90,
                       colors=plt.cm.Pastel2.colors)
                ax2.set_title('By Severity Level')
            
            plt.suptitle('Anomaly Distribution', fontsize=12)
            plt.tight_layout()
            
            # Save to a temporary file
            plot_path = os.path.join(self.temp_dir, "anomaly_distribution.png")
            plt.savefig(plot_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            # Return as reportlab Image
            return Image(plot_path, width=6*inch, height=3*inch)
            
        except Exception as e:
            print(f"Error creating anomaly distribution chart: {str(e)}")
            return None
    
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
