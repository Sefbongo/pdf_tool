# merger_processor.py
from PyPDF2 import PdfReader, PdfWriter
import os
import traceback

def merge_pdfs(file_paths, output_path, log_box=None):
    try:
        if not file_paths:
            if log_box: log_box.insert("end", "[ERROR] No files to merge.\n")
            return False

        writer = PdfWriter()
        for idx, fp in enumerate(file_paths, start=1):
            if not os.path.exists(fp):
                if log_box: log_box.insert("end", f"[WARN] File not found, skipping: {fp}\n")
                continue
            try:
                reader = PdfReader(fp)
                for page in reader.pages:
                    writer.add_page(page)
                if log_box: log_box.insert("end", f"[INFO] Added ({idx}/{len(file_paths)}): {os.path.basename(fp)}\n")
            except Exception as e:
                if log_box: log_box.insert("end", f"[ERROR] Failed reading {fp}: {e}\n")
        
        if not writer.pages:
            if log_box: log_box.insert("end", "[ERROR] No pages to write. Merge aborted.\n")
            return False

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "wb") as f:
            writer.write(f)
        if log_box: log_box.insert("end", f"[SUCCESS] Merge complete: {output_path}\n")
        return True

    except Exception:
        if log_box:
            log_box.insert("end", "[ERROR] Unexpected error during merge:\n")
            log_box.insert("end", traceback.format_exc() + "\n")
        return False
