# config.py
import os

# Paths
TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\poppler-25.07.0\Library\bin"

# PDF output default folder (optional)
DEFAULT_OUTPUT = os.path.join(os.getcwd(), "output")
