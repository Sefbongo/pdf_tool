# ocr_processor.py
import os, re
from PyPDF2 import PdfReader, PdfWriter
from pdf2image import convert_from_path
import pytesseract

from config import TESSERACT_CMD, POPPLER_PATH
from helpers import safe_filename

pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

def process_pdf(pdf_path, keyword, extra_text, output_dir, log_box):
    os.makedirs(output_dir, exist_ok=True)
    found = False
    try:
        with open(pdf_path, "rb") as file:
            reader = PdfReader(file)
            for page_num, page in enumerate(reader.pages, start=1):
                log_box.insert("end", f"\n🔍 Processing page {page_num}...\n")
                log_box.see("end")
                text = page.extract_text()
                if not text or text.strip() == "":
                    log_box.insert("end", "   No text found, running OCR...\n")
                    log_box.see("end")
                    try:
                        images = convert_from_path(
                            pdf_path, first_page=page_num, last_page=page_num, poppler_path=POPPLER_PATH
                        )
                        text = pytesseract.image_to_string(images[0])
                    except Exception as e:
                        log_box.insert("end", f"   ⚠️ OCR failed: {e}\n")
                        log_box.see("end")
                        continue
                pattern = re.compile(rf"{re.escape(keyword)}\s*([A-Za-z0-9\-]+)", re.IGNORECASE)
                matches = pattern.findall(text)
                if matches:
                    for value in matches:
                        log_box.insert("end", f"   ✅ Found: {keyword} → {value}\n")
                        log_box.see("end")
                        writer = PdfWriter()
                        writer.add_page(page)
                        combined_name = f"{extra_text}_{value}" if extra_text else value
                        output_path = os.path.join(output_dir, f"{safe_filename(combined_name)}.pdf")
                        with open(output_path, "wb") as out_file:
                            writer.write(out_file)
                        log_box.insert("end", f"   📄 Saved as {combined_name}.pdf\n")
                        log_box.see("end")
                    found = True
        if not found:
            log_box.insert("end", f"\n❌ '{keyword}' not found in the document.\n")
        else:
            log_box.insert("end", "\n✅ Done!\n")
    except Exception as e:
        log_box.insert("end", f"Failed to process PDF: {e}\n")
