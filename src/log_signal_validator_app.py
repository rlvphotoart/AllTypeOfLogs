"""Main application class for Log Signal Validator."""
class LogSignalValidatorApp:
    """Main application class that coordinates between UI and business logic."""
    def __init__(self):
        self.parser = None
        self.analyzer = None
        self.current_file = None
        
    def load_file(self, file_path):
        """Load and process a log file."""
        try:
            from src.parsers.log_parser import LogParser
            from src.analysis.analyzer import LogAnalyzer
            
            self.parser = LogParser()
            self.analyzer = LogAnalyzer()
            self.current_file = file_path
            
            # Parse and analyze the file
            log_data = self.parser.parse_file(file_path)
            analysis_results = self.analyzer.analyze(log_data)
            
            return True, analysis_results
            
        except Exception as e:
            return False, str(e)
