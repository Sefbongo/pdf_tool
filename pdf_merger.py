# pdf_merger.py
import os, traceback
from PyPDF2 import PdfReader, PdfWriter

def merge_pdfs(file_paths, output_path, log_box):
    try:
        if not file_paths:
            log_box.insert("end", "No files selected to merge.\n")
            return False
        writer = PdfWriter()
        total_files = len(file_paths)
        log_box.insert("end", f"Starting merge of {total_files} file(s)...\n")
        for idx, fp in enumerate(file_paths, start=1):
            if not os.path.isfile(fp):
                log_box.insert("end", f"  ⚠️ Skipping missing file: {fp}\n")
                continue
            try:
                reader = PdfReader(fp)
                num_pages = len(reader.pages)
                log_box.insert("end", f"  Adding ({idx}/{total_files}): {os.path.basename(fp)} - {num_pages} page(s)\n")
                for p in reader.pages:
                    writer.add_page(p)
            except Exception as e:
                log_box.insert("end", f"    ❌ Failed reading {fp}: {e}\n")
                log_box.see("end")
        if not writer.pages:
            log_box.insert("end", "No pages to write. Merge aborted.\n")
            return False
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "wb") as out_f:
            writer.write(out_f)
        log_box.insert("end", f"\n✅ Merge complete. Saved to: {output_path}\n")
        log_box.see("end")
        return True
    except Exception:
        log_box.insert("end", "Unexpected error during merge:\n")
        log_box.insert("end", traceback.format_exc() + "\n")
        log_box.see("end")
        return False
