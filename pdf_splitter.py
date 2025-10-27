# pdf_splitter.py
import os
import re
import traceback
from PyPDF2 import PdfReader, PdfWriter
from helpers import safe_filename, has_numeric_suffix, increment_numeric_suffix

def split_pdf_auto_increment(pdf_path, output_dir, start_code, extra_text, start_page, end_page, log_box):
    """
    Splits a PDF one page per file, naming each output as:
        {extra_text}_{code}
    where `code` is incremented using the numeric suffix of start_code.
    Example:
        extra_text = "PNP"
        start_code = "1P52QMI5AS5K10679"
        -> PNP_1P52QMI5AS5K10679.pdf
           PNP_1P52QMI5AS5K10680.pdf
           ...
    """
    try:
        if not os.path.isfile(pdf_path):
            log_box.insert("end", "ERROR: PDF path does not exist.\n")
            return

        os.makedirs(output_dir, exist_ok=True)

        reader = PdfReader(pdf_path)
        total = len(reader.pages)
        log_box.insert("end", f"PDF loaded. {total} pages found.\n")

        # normalize page range
        if start_page < 1:
            start_page = 1
        if end_page > total:
            end_page = total
        if start_page > end_page:
            log_box.insert("end", "Invalid range: start page > end page.\n")
            return

        current_code = (start_code or "").strip()
        if not current_code:
            log_box.insert("end", "ERROR: start_code is empty.\n")
            return

        numeric_mode = has_numeric_suffix(current_code)

        if not numeric_mode:
            # If no numeric suffix, we'll append an incremental counter with padding.
            # Example: EXTRA_CODE -> EXTRA_CODE_0001, EXTRA_CODE_0002, ...
            log_box.insert("end", "No numeric suffix detected — using append-counter mode.\n")
            # create a stable base (do not include extra_text here)
            base_code = current_code
            counter = 1
            pad = 4
            for page_index in range(start_page, end_page + 1):
                code_part = f"{base_code}_{counter:0{pad}d}"
                filename_base = f"{extra_text}_{code_part}" if extra_text else code_part
                out_name = safe_filename(filename_base) + ".pdf"
                out_path = os.path.join(output_dir, out_name)

                writer = PdfWriter()
                writer.add_page(reader.pages[page_index - 1])
                with open(out_path, "wb") as f:
                    writer.write(f)

                log_box.insert("end", f"Saved page {page_index}/{total} → {out_name}\n")
                counter += 1

        else:
            # Numeric-suffix mode: increment the numeric suffix of the provided start_code.
            log_box.insert("end", "Numeric suffix detected — numeric increment mode.\n")
            code = current_code
            for page_index in range(start_page, end_page + 1):
                filename_base = f"{extra_text}_{code}" if extra_text else code
                out_name = safe_filename(filename_base) + ".pdf"
                out_path = os.path.join(output_dir, out_name)

                writer = PdfWriter()
                writer.add_page(reader.pages[page_index - 1])
                with open(out_path, "wb") as f:
                    writer.write(f)

                log_box.insert("end", f"Saved page {page_index}/{total} → {out_name}\n")

                # increment code for next file
                next_code = increment_numeric_suffix(code)
                if next_code is None:
                    log_box.insert("end", f"⚠️ Could not increment code '{code}'. Stopping further increments.\n")
                    break
                code = next_code

        log_box.insert("end", f"\n✅ Done — pages {start_page} to {end_page} saved to {output_dir}\n")

    except Exception:
        log_box.insert("end", "Unexpected error:\n")
        log_box.insert("end", traceback.format_exc() + "\n")
