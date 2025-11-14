# src/parsers/log_parser.py
import re
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class LogParser:
    """Universal log parser supporting multiple log formats."""
    
    # Timestamp patterns (most specific to least specific)
    TIMESTAMP_PATTERNS = [
        # ISO with microseconds: 2024-11-14 12:34:56.789
        (r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d+)', '%Y-%m-%d %H:%M:%S.%f'),
        # ISO without microseconds: 2024-11-14 12:34:56
        (r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', '%Y-%m-%d %H:%M:%S'),
        # Time with microseconds: 12:34:56.789
        (r'(\d{2}:\d{2}:\d{2}\.\d+)', '%H:%M:%S.%f'),
        # Time without microseconds: 12:34:56
        (r'(\d{2}:\d{2}:\d{2})', '%H:%M:%S'),
        # Bracketed time: [12:34:56.789]
        (r'\[(\d{2}:\d{2}:\d{2}(?:\.\d+)?)\]', '%H:%M:%S.%f'),
        # Month day time: Nov 14 12:34:56
        (r'([A-Za-z]{3} \d{1,2} \d{2}:\d{2}:\d{2})', '%b %d %H:%M:%S')
    ]
    
    # CAN message pattern
    CAN_PATTERN = re.compile(r'^\s*(\d+\.\d+)\s+([0-9A-Fa-f]+)\s+[xX]?([0-9A-Fa-f]+)(?:\s+([0-9A-Fa-f]{2}(?:\s+[0-9A-Fa-f]{2})*))?')
    
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.entries: List[Dict[str, Any]] = []
        self.line_count: int = 0
        self.error_count: int = 0

    def detect_format(self) -> str:
        """Detect the log format based on file extension and content."""
        if self.filepath.lower().endswith('.blf'):
            return 'blf'
            
        try:
            with open(self.filepath, 'r', encoding='utf-8', errors='replace') as f:
                first_chunk = f.read(4096)
                
            if 'NdsTD:' in first_chunk:
                return 'ivi'
            if ';' in first_chunk:
                return 'ttfis'
            if self.CAN_PATTERN.search(first_chunk):
                return 'can'
                
        except Exception as e:
            logger.error(f"Error detecting log format: {e}")
            
        return 'generic'

    def parse(self) -> List[Dict[str, Any]]:
        """Parse the log file and return entries."""
        format_type = self.detect_format()
        logger.info(f"Detected log format: {format_type}")
        
        try:
            if format_type == 'can':
                return self.parse_can()
            elif format_type == 'ivi':
                return self.parse_ivi()
            elif format_type == 'ttfis':
                return self.parse_ttfis()
            elif format_type == 'blf':
                return self.parse_blf()
            else:
                return self.parse_generic()
        except Exception as e:
            logger.error(f"Error parsing log file: {e}")
            # Fall back to generic parser if other parsers fail
            return self.parse_generic()

    def parse_generic(self) -> List[Dict[str, Any]]:
        """Parse a generic text log file."""
        base_time = datetime.now()
        last_timestamp = None
        line_delta = timedelta(seconds=1)
        
        with open(self.filepath, 'r', encoding='utf-8', errors='replace') as f:
            for line in f:
                self.line_count += 1
                try:
                    line = line.strip()
                    if not line:
                        continue
                    
                    # Try to extract timestamp
                    timestamp, remaining = self._extract_timestamp(line)
                    
                    # If no timestamp found, generate one
                    if timestamp is None:
                        if last_timestamp:
                            timestamp = last_timestamp + line_delta
                        else:
                            timestamp = base_time
                            base_time += line_delta
                    
                    last_timestamp = timestamp
                    
                    # Extract signal (first word) and value (rest of line)
                    parts = remaining.split(maxsplit=1)
                    signal = parts[0] if parts else 'unknown'
                    value = parts[1] if len(parts) > 1 else ''
                    
                    self.entries.append({
                        'timestamp': timestamp.isoformat(),
                        'signal': signal,
                        'value': value,
                        'raw': line
                    })
                    
                except Exception as e:
                    self.error_count += 1
                    logger.debug(f"Error parsing line {self.line_count}: {e}")
        
        logger.info(f"Parsed {self.line_count} lines with {self.error_count} errors")
        return self.entries

    def _extract_timestamp(self, line: str) -> Tuple[Optional[datetime], str]:
        """Extract timestamp from a log line if present."""
        for pattern, fmt in self.TIMESTAMP_PATTERNS:
            match = re.search(pattern, line)
            if match:
                ts_str = match.group(1)
                try:
                    # Handle different timestamp formats
                    if fmt == '%b %d %H:%M:%S':
                        # Add current year for month-based formats
                        ts_str = f"{ts_str} {datetime.now().year}"
                        dt = datetime.strptime(ts_str, f'{fmt} %Y')
                    else:
                        dt = datetime.strptime(ts_str, fmt)
                        if fmt in ('%H:%M:%S.%f', '%H:%M:%S'):
                            # For time-only formats, use today's date
                            today = datetime.now()
                            dt = dt.replace(year=today.year, month=today.month, day=today.day)
                    return dt, line[match.end():].strip()
                except ValueError:
                    continue
        return None, line

    def parse_can(self) -> List[Dict[str, Any]]:
        """Parse CAN bus log format."""
        with open(self.filepath, 'r', encoding='utf-8', errors='replace') as f:
            for line in f:
                self.line_count += 1
                try:
                    line = line.strip()
                    if not line:
                        continue
                    
                    match = self.CAN_PATTERN.match(line)
                    if not match:
                        continue
                        
                    timestamp, can_id, dlc, data = match.groups()
                    data = data or ''
                    
                    self.entries.append({
                        'timestamp': float(timestamp),
                        'signal': f"CAN_{can_id}",
                        'value': data.strip(),
                        'raw': line
                    })
                    
                except Exception as e:
                    self.error_count += 1
                    logger.debug(f"Error parsing CAN line {self.line_count}: {e}")
        
        return self.entries

    def parse_ivi(self) -> List[Dict[str, Any]]:
        """Parse IVI log format (NdsTD)."""
        with open(self.filepath, 'r', encoding='utf-8', errors='replace') as f:
            for line in f:
                self.line_count += 1
                try:
                    line = line.strip()
                    if 'NdsTD:' not in line:
                        continue
                        
                    # Extract timestamp if present
                    timestamp, remaining = self._extract_timestamp(line)
                    if timestamp is None:
                        timestamp = datetime.now()
                    
                    # Extract log level
                    level = 'INFO'
                    if 'ERROR' in line:
                        level = 'ERROR'
                    elif 'WARN' in line:
                        level = 'WARN'
                    elif 'DEBUG' in line:
                        level = 'DEBUG'
                    
                    self.entries.append({
                        'timestamp': timestamp.isoformat(),
                        'signal': f"IVI_{level}",
                        'value': line.split('NdsTD:', 1)[1].strip(),
                        'raw': line
                    })
                    
                except Exception as e:
                    self.error_count += 1
                    logger.debug(f"Error parsing IVI line {self.line_count}: {e}")
        
        return self.entries

    def parse_ttfis(self) -> List[Dict[str, Any]]:
        """Parse TTFIS log format (semicolon-separated)."""
        with open(self.filepath, 'r', encoding='utf-8', errors='replace') as f:
            for line in f:
                self.line_count += 1
                try:
                    line = line.strip()
                    if ';' not in line:
                        continue
                        
                    parts = [p.strip() for p in line.split(';', 3)]
                    if len(parts) < 2:
                        continue
                        
                    # First part is usually timestamp
                    timestamp, remaining = self._extract_timestamp(parts[0])
                    if timestamp is None:
                        timestamp = datetime.now()
                    
                    signal = parts[1] if len(parts) > 1 else 'UNKNOWN'
                    value = parts[2] if len(parts) > 2 else ''
                    
                    self.entries.append({
                        'timestamp': timestamp.isoformat(),
                        'signal': f"TTFIS_{signal}",
                        'value': value,
                        'raw': line
                    })
                    
                except Exception as e:
                    self.error_count += 1
                    logger.debug(f"Error parsing TTFIS line {self.line_count}: {e}")
        
        return self.entries

    def parse_blf(self) -> List[Dict[str, Any]]:
        """Parse BLF (Binary Logging Format) files."""
        try:
            from can import BLFReader
            from can.message import Message
            
            with BLFReader(self.filepath) as log:
                for msg in log:
                    try:
                        if not hasattr(msg, 'timestamp') or not hasattr(msg, 'arbitration_id'):
                            continue
                            
                        self.entries.append({
                            'timestamp': msg.timestamp,
                            'signal': f"BLF_{msg.arbitration_id:08X}",
                            'value': f"Data: {getattr(msg, 'data', b'').hex(' ')}",
                            'raw': str(msg)
                        })
                        self.line_count += 1
                    except Exception as e:
                        self.error_count += 1
                        logger.debug(f"Error parsing BLF message: {e}")
            
            logger.info(f"Parsed {self.line_count} BLF messages with {self.error_count} errors")
            return self.entries
            
        except ImportError as e:
            logger.warning(f"python-can package not found. BLF file support disabled. Error: {e}")
            logger.info("Falling back to generic parser...")
            return self.parse_generic()  # Fall back to generic parser
        except Exception as e:
            logger.error(f"Error reading BLF file: {e}")
            logger.info("Falling back to generic parser...")
            return self.parse_generic()  # Fall back to generic parser