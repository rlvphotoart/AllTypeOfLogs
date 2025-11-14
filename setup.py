from setuptools import setup, find_packages

setup(
    name="logsignal-validator",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        'PyQt6>=6.4.0',
        'pandas>=1.5.0',
        'numpy>=1.23.0',
        'matplotlib>=3.6.0',
        'openpyxl>=3.0.10',
        'reportlab>=3.6.12',
        'python-dateutil>=2.8.2',
        'pyyaml>=6.0',
        'canmatrix>=0.10',
        'tqdm>=4.64.0',
        'pyqtgraph>=0.13.0',
    ],
    python_requires='>=3.8',
    entry_points={
        'console_scripts': [
            'logsignal-validator=main:main',
        ],
    },
)
