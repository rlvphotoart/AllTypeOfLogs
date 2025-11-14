# src/analysis/log_analyzer.py
from typing import List, Dict, Any, Optional
from datetime import datetime
import re
import logging

logger = logging.getLogger(__name__)

class LogAnalyzer:
    """Analyzes log entries and generates statistics and insights."""
    
    ERROR_KEYWORDS = ['error', 'exception', 'fail', 'timeout', 'critical', 'fatal']
    WARNING_KEYWORDS = ['warn', 'warning', 'caution', 'notice']
    
    def __init__(self, entries: List[Dict[str, Any]]):
        self.entries = entries
        self.analysis = {
            'summary': {},
            'signals': {},
            'anomalies': [],
            'timing': {},
            'errors': []
        }
    
    def analyze(self) -> Dict[str, Any]:
        """Analyze the log entries and return results."""
        if not self.entries:
            return self.analysis
            
        try:
            self._analyze_summary()
            self._analyze_signals()
            self._analyze_anomalies()
            self._analyze_timing()
            self._analyze_errors()
        except Exception as e:
            logger.error(f"Error during analysis: {e}")
            raise
            
        return self.analysis
    
    def _analyze_summary(self) -> None:
        """Generate summary statistics."""
        total_entries = len(self.entries)
        unique_signals = len(set(e.get('signal', '') for e in self.entries))
        has_timestamps = any('timestamp' in e for e in self.entries)
        
        # Count warnings and errors
        warnings = 0
        errors = 0
        for entry in self.entries:
            text = f"{entry.get('signal', '')} {entry.get('value', '')}".lower()
            if any(kw in text for kw in self.ERROR_KEYWORDS):
                errors += 1
            elif any(kw in text for kw in self.WARNING_KEYWORDS):
                warnings += 1
                
        self.analysis['summary'] = {
            'total_entries': total_entries,
            'unique_signals': unique_signals,
            'has_timestamps': has_timestamps,
            'warnings': warnings,
            'errors': errors,
            'first_timestamp': self._get_timestamp(self.entries[0]),
            'last_timestamp': self._get_timestamp(self.entries[-1]) if has_timestamps else None
        }
    
    def _analyze_signals(self) -> None:
        """Analyze signal statistics."""
        signal_stats = {}
        
        for entry in self.entries:
            signal = entry.get('signal', 'unknown')
            if signal not in signal_stats:
                signal_stats[signal] = {
                    'count': 0,
                    'last_messages': [],
                    'first_seen': self._get_timestamp(entry),
                    'last_seen': self._get_timestamp(entry)
                }
            
            stats = signal_stats[signal]
            stats['count'] += 1
            
            # Keep last 5 unique messages
            msg = entry.get('value', '')
            if msg and msg not in stats['last_messages']:
                if len(stats['last_messages']) >= 5:
                    stats['last_messages'].pop(0)
                stats['last_messages'].append(msg)
            
            # Update last seen timestamp
            ts = self._get_timestamp(entry)
            if ts:
                if not stats['first_seen'] or ts < stats['first_seen']:
                    stats['first_seen'] = ts
                if not stats['last_seen'] or ts > stats['last_seen']:
                    stats['last_seen'] = ts
        
        self.analysis['signals'] = signal_stats
    
    def _analyze_anomalies(self) -> None:
        """Detect anomalies in log entries."""
        anomalies = []
        
        for entry in self.entries:
            text = f"{entry.get('signal', '')} {entry.get('value', '')}".lower()
            if any(kw in text for kw in self.ERROR_KEYWORDS + self.WARNING_KEYWORDS):
                anomalies.append({
                    'timestamp': self._get_timestamp(entry),
                    'signal': entry.get('signal', ''),
                    'message': entry.get('value', ''),
                    'raw': entry.get('raw', ''),
                    'type': 'error' if any(kw in text for kw in self.ERROR_KEYWORDS) else 'warning'
                })
        
        self.analysis['anomalies'] = anomalies
    
    def _analyze_timing(self) -> None:
        """Analyze timing information between log entries."""
        if not self.analysis['summary']['has_timestamps']:
            self.analysis['timing'] = {'status': 'no_timestamps'}
            return
            
        deltas = []
        prev_ts = None
        
        for entry in self.entries:
            ts = self._get_timestamp(entry)
            if not ts:
                continue
                
            if prev_ts is not None:
                delta = (ts - prev_ts).total_seconds()
                if delta > 0:  # Only positive deltas
                    deltas.append(delta)
            
            prev_ts = ts
        
        if not deltas:
            self.analysis['timing'] = {'status': 'insufficient_data'}
            return
            
        avg_delta = sum(deltas) / len(deltas)
        min_delta = min(deltas)
        max_delta = max(deltas)
        total_time = sum(deltas)
        
        self.analysis['timing'] = {
            'status': 'ok',
            'avg_delta': avg_delta,
            'min_delta': min_delta,
            'max_delta': max_delta,
            'total_time': total_time,
            'entry_count': len(deltas)
        }
    
    def _analyze_errors(self) -> None:
        """Extract and categorize error messages."""
        errors = []
        
        for entry in self.entries:
            text = f"{entry.get('signal', '')} {entry.get('value', '')}".lower()
            if any(kw in text for kw in self.ERROR_KEYWORDS):
                errors.append({
                    'timestamp': self._get_timestamp(entry),
                    'signal': entry.get('signal', ''),
                    'message': entry.get('value', ''),
                    'raw': entry.get('raw', '')
                })
        
        self.analysis['errors'] = errors
    
    @staticmethod
    def _get_timestamp(entry: Dict[str, Any]) -> Optional[datetime]:
        """Extract timestamp from log entry."""
        ts = entry.get('timestamp')
        if not ts:
            return None
            
        if isinstance(ts, (int, float)):
            # Convert Unix timestamp to datetime
            return datetime.fromtimestamp(ts)
        elif isinstance(ts, str):
            try:
                # Try parsing ISO format
                if 'T' in ts:
                    return datetime.fromisoformat(ts.replace('Z', '+00:00'))
                # Try parsing other common formats
                for fmt in ('%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%d %H:%M:%S', '%H:%M:%S.%f', '%H:%M:%S'):
                    try:
                        return datetime.strptime(ts, fmt)
                    except ValueError:
                        continue
            except Exception:
                pass
                
        return None