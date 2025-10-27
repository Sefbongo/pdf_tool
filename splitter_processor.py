import os, traceback
from PyPDF2 import PdfReader, PdfWriter
from helpers import safe_filename, has_numeric_suffix, increment_numeric_suffix, next_unique_filename

def split_pdf_auto_increment(pdf_path, output_dir, start_code, extra_text, start_page, end_page, log_box):
    try:
        if not os.path.isfile(pdf_path):
            log_box.insert("end", "ERROR: PDF path does not exist.\n")
            return
        os.makedirs(output_dir, exist_ok=True)

        reader = PdfReader(pdf_path)
        total = len(reader.pages)
        log_box.insert("end", f"PDF loaded. {total} pages found.\n")

        if start_page < 1: start_page = 1
        if end_page > total: end_page = total
        if start_page > end_page:
            log_box.insert("end", "Invalid range: start page > end page.\n")
            return

        numeric_mode = has_numeric_suffix(start_code)
        if numeric_mode:
            log_box.insert("end", "Numeric suffix detected — numeric increment mode.\n")
            current = start_code
        else:
            log_box.insert("end", "No numeric suffix — append-counter mode.\n")
            counter = 1
            current = next_unique_filename(output_dir, f"{start_code}_{counter:04d}")

        for i in range(start_page, end_page + 1):
            # Generate filename
            if numeric_mode:
                candidate = next_unique_filename(output_dir, current)
            else:
                candidate = current
            final_name = f"{extra_text}_{candidate}" if extra_text else candidate
            out_name = safe_filename(final_name) + ".pdf"
            out_path = os.path.join(output_dir, out_name)

            # Write page
            writer = PdfWriter()
            writer.add_page(reader.pages[i - 1])
            with open(out_path, "wb") as f:
                writer.write(f)

            log_box.insert("end", f"Saved page {i}/{total} → {out_name}\n")

            # Update code for next iteration
            if numeric_mode:
                next_code = increment_numeric_suffix(current)
                if next_code is None:
                    numeric_mode = False
                    counter = 1
                    current = next_unique_filename(output_dir, f"{start_code}_{counter:04d}")
                else:
                    current = next_code
            else:
                counter += 1
                current = next_unique_filename(output_dir, f"{start_code}_{counter:04d}")

        log_box.insert("end", f"\n✅ Done — pages {start_page} to {end_page} saved to {output_dir}\n")
    except Exception:
        log_box.insert("end", "Unexpected error:\n")
        log_box.insert("end", traceback.format_exc() + "\n")
