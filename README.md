# Log Signal Validator

A cross-platform desktop application for analyzing automotive logs (CAN, TTFis, IVI, IVC, SGW, and generic TXT logs) to detect various signal anomalies.

## Features

- Supports multiple log formats (CAN, TTFis, IVI, IVC, SGW, TXT)
- Detects missing signals, wrong values, out-of-range values, timing gaps, and more
- Modern UI with dark/light mode
- Export results to PDF and Excel
- Configurable validation rules
- Offline operation - no internet connection required

## Installation

1. Clone the repository
2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```
python src/main.py
```

## Project Structure

- `/src` - Source code
  - `/ui` - User interface components
  - `/parsers` - Log file parsers
  - `/analysis` - Signal analysis logic
  - `/exports` - Export functionality (PDF, Excel)
  - `/resources` - Icons, styles, and other resources
- `config.json` - Application configuration
- `main.py` - Application entry point

## Building the Application

To create standalone executables for Windows and macOS:

```
pip install pyinstaller
pyinstaller --onefile --windowed src/main.py --name LogSignalValidator
```

## License

MIT
