import os
import re
import traceback
import pytesseract
from PyPDF2 import PdfReader, PdfWriter
from pdf2image import convert_from_path
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

# --- CONFIGURE PATHS ---
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\poppler-25.07.0\Library\bin"

# ---------------- HELPERS ----------------
def safe_filename(value: str) -> str:
    return re.sub(r'[<>:"/\\|?*]', '_', value).strip("._ ")

def has_numeric_suffix(s: str) -> bool:
    return bool(re.search(r'(\d+)(?!.*\d)', s))

def increment_numeric_suffix(s: str):
    m = re.search(r'(\d+)(?!.*\d)', s)
    if not m:
        return None
    start, end = m.span(1)
    num_str = m.group(1)
    new_num = str(int(num_str) + 1).zfill(len(num_str))
    return s[:start] + new_num + s[end:]

def next_unique_filename(output_dir, base_name):
    candidate = base_name
    full = os.path.join(output_dir, safe_filename(candidate) + ".pdf")
    if not os.path.exists(full):
        return candidate
    if has_numeric_suffix(candidate):
        attempts = 0
        while attempts < 100000:
            candidate = increment_numeric_suffix(candidate)
            if candidate is None:
                break
            full = os.path.join(output_dir, safe_filename(candidate) + ".pdf")
            if not os.path.exists(full):
                return candidate
            attempts += 1
    base = safe_filename(base_name)
    counter = 1
    while True:
        candidate = f"{base}_{counter:04d}"
        full = os.path.join(output_dir, candidate + ".pdf")
        if not os.path.exists(full):
            return candidate
        counter += 1

def browse_pdf(entry):
    file_path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
    if file_path:
        entry.delete(0, tk.END)
        entry.insert(0, file_path)

def browse_out(entry):
    folder = filedialog.askdirectory()
    if folder:
        entry.delete(0, tk.END)
        entry.insert(0, folder)

def clear_log(log_box):
    log_box.delete(1.0, tk.END)

# ---------------- OCR TAB ----------------
def process_pdf(pdf_path, keyword, extra_text, output_dir, log_box):
    os.makedirs(output_dir, exist_ok=True)
    found = False
    try:
        with open(pdf_path, "rb") as file:
            reader = PdfReader(file)
            for page_num, page in enumerate(reader.pages, start=1):
                log_box.insert(tk.END, f"\n🔍 Processing page {page_num}...\n")
                log_box.see(tk.END)
                text = page.extract_text()
                if not text or text.strip() == "":
                    log_box.insert(tk.END, "   No text found, running OCR...\n")
                    log_box.see(tk.END)
                    try:
                        images = convert_from_path(
                            pdf_path, first_page=page_num, last_page=page_num, poppler_path=POPPLER_PATH
                        )
                        text = pytesseract.image_to_string(images[0])
                    except Exception as e:
                        log_box.insert(tk.END, f"   ⚠️ OCR failed: {e}\n")
                        log_box.see(tk.END)
                        continue
                pattern = re.compile(rf"{re.escape(keyword)}\s*([A-Za-z0-9\-]+)", re.IGNORECASE)
                matches = pattern.findall(text)
                if matches:
                    for value in matches:
                        log_box.insert(tk.END, f"   ✅ Found: {keyword} → {value}\n")
                        log_box.see(tk.END)
                        writer = PdfWriter()
                        writer.add_page(page)
                        combined_name = f"{extra_text}_{value}" if extra_text else value
                        output_path = os.path.join(output_dir, f"{safe_filename(combined_name)}.pdf")
                        with open(output_path, "wb") as out_file:
                            writer.write(out_file)
                        log_box.insert(tk.END, f"   📄 Saved as {combined_name}.pdf\n")
                        log_box.see(tk.END)
                    found = True
        if not found:
            log_box.insert(tk.END, f"\n❌ '{keyword}' not found in the document.\n")
        else:
            log_box.insert(tk.END, "\n✅ Done!\n")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to process PDF: {e}")

# ---------------- PDF SPLITTER ----------------
def split_pdf_auto_increment(pdf_path, output_dir, start_code, extra_text, start_page, end_page, log_box):
    try:
        if not os.path.isfile(pdf_path):
            log_box.insert(tk.END, "ERROR: PDF path does not exist.\n")
            return
        os.makedirs(output_dir, exist_ok=True)
        reader = PdfReader(pdf_path)
        total = len(reader.pages)
        log_box.insert(tk.END, f"PDF loaded. {total} pages found.\n")
        if start_page < 1: start_page = 1
        if end_page > total: end_page = total
        if start_page > end_page:
            log_box.insert(tk.END, "Invalid range: start page > end page.\n")
            return
        numeric_mode = has_numeric_suffix(start_code)
        if numeric_mode:
            log_box.insert(tk.END, "Numeric suffix detected — numeric increment mode.\n")
            current = start_code
        else:
            log_box.insert(tk.END, "No numeric suffix — append-counter mode.\n")
            current_counter = 1
            current = next_unique_filename(output_dir, f"{start_code}_{current_counter:04d}")
        for i in range(start_page, end_page + 1):
            if numeric_mode:
                candidate = next_unique_filename(output_dir, current)
            else:
                candidate = current
            final_name = f"{extra_text}_{candidate}" if extra_text else candidate
            out_name = safe_filename(final_name) + ".pdf"
            out_path = os.path.join(output_dir, out_name)
            writer = PdfWriter()
            writer.add_page(reader.pages[i - 1])
            with open(out_path, "wb") as f:
                writer.write(f)
            log_box.insert(tk.END, f"Saved page {i}/{total} → {out_name}\n")
            if numeric_mode:
                next_code = increment_numeric_suffix(current)
                if next_code is None:
                    numeric_mode = False
                    current_counter = 1
                    current = next_unique_filename(output_dir, f"{start_code}_{current_counter:04d}")
                else:
                    current = next_code
            else:
                m = re.search(r'_(\d+)$', current)
                counter_val = int(m.group(1)) + 1 if m else 1
                current = next_unique_filename(output_dir, f"{start_code}_{counter_val:04d}")
        log_box.insert(tk.END, f"\n✅ Done — pages {start_page} to {end_page} saved to {output_dir}\n")
    except Exception:
        log_box.insert(tk.END, "Unexpected error:\n")
        log_box.insert(tk.END, traceback.format_exc() + "\n")

# ---------------- PDF MERGER ----------------
def merge_pdfs(file_paths, output_path, log_box):
    try:
        if not file_paths:
            log_box.insert(tk.END, "No files selected to merge.\n")
            return False
        writer = PdfWriter()
        total_files = len(file_paths)
        log_box.insert(tk.END, f"Starting merge of {total_files} file(s)...\n")
        for idx, fp in enumerate(file_paths, start=1):
            if not os.path.isfile(fp):
                log_box.insert(tk.END, f"  ⚠️ Skipping missing file: {fp}\n")
                continue
            try:
                reader = PdfReader(fp)
                num_pages = len(reader.pages)
                log_box.insert(tk.END, f"  Adding ({idx}/{total_files}): {os.path.basename(fp)} - {num_pages} page(s)\n")
                for p in reader.pages:
                    writer.add_page(p)
            except Exception as e:
                log_box.insert(tk.END, f"    ❌ Failed reading {fp}: {e}\n")
                log_box.see(tk.END)
        if not writer.pages:
            log_box.insert(tk.END, "No pages to write. Merge aborted.\n")
            return False
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "wb") as out_f:
            writer.write(out_f)
        log_box.insert(tk.END, f"\n✅ Merge complete. Saved to: {output_path}\n")
        log_box.see(tk.END)
        return True
    except Exception:
        log_box.insert(tk.END, "Unexpected error during merge:\n")
        log_box.insert(tk.END, traceback.format_exc() + "\n")
        log_box.see(tk.END)
        return False

# ---------------- AUTO MERGE ----------------
def auto_merge_with_input(folder, sbr_filename, or_filename, log_box):
    if not folder or not os.path.isdir(folder):
        messagebox.showerror("Error", "Invalid folder selected.")
        return
    log_box.insert(tk.END, f"\n📁 Selected folder: {folder}\n")
    files = os.listdir(folder)
    pdf_files = [f for f in files if f.lower().endswith(".pdf")]
    sbr_file = os.path.join(folder, sbr_filename)
    or_file = os.path.join(folder, or_filename)
    pnp_files = [os.path.join(folder, f) for f in pdf_files if f.lower().startswith("pnp_")]
    csr_files = [os.path.join(folder, f) for f in pdf_files if f.lower().startswith("csr_")]
    if os.path.exists(sbr_file) and pnp_files:
        log_box.insert(tk.END, f"\n🔷 Merging PNP_*.pdf with {os.path.basename(sbr_file)}\n")
        for pnp in pnp_files:
            merge_pdfs([pnp, sbr_file], pnp, log_box)
    else:
        log_box.insert(tk.END, f"\n⚠️ SBR file '{sbr_filename}' not found or no PNP_*.pdf files.\n")
    if os.path.exists(or_file) and csr_files:
        log_box.insert(tk.END, f"\n🔶 Merging CSR_*.pdf with {os.path.basename(or_file)}\n")
        for csr in csr_files:
            merge_pdfs([csr, or_file], csr, log_box)
    else:
        log_box.insert(tk.END, f"\n⚠️ OR file '{or_filename}' not found or no CSR_*.pdf files.\n")
    log_box.insert(tk.END, "\n✅ Merge process completed.\n")
    log_box.see(tk.END)

# ---------------- GUI ----------------
def main():
    root = tk.Tk()
    root.title("📑 PDF Tools (OCR + Splitter + Merger + Auto Merge)")
    root.geometry("950x650")
    root.configure(bg="#f4f6f7")

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)

    # ---------- OCR TAB ----------
    ocr_tab = tk.Frame(notebook, bg="#f4f6f7")
    notebook.add(ocr_tab, text="📄 OCR Extractor")

    ocr_frame = tk.Frame(ocr_tab, bg="#f4f6f7", padx=15, pady=10)
    ocr_frame.pack(fill="x")

    tk.Label(ocr_frame, text="📄 PDF File:", bg="#f4f6f7").grid(row=0, column=0, sticky="w")
    ocr_pdf_entry = tk.Entry(ocr_frame, width=65)
    ocr_pdf_entry.grid(row=0, column=1, padx=5)
    tk.Button(ocr_frame, text="Browse", command=lambda: browse_pdf(ocr_pdf_entry), bg="#5dade2", fg="white").grid(row=0, column=2, padx=5)

    tk.Label(ocr_frame, text="🔑 Keyword:", bg="#f4f6f7").grid(row=1, column=0, sticky="w", pady=5)
    ocr_keyword_entry = tk.Entry(ocr_frame, width=40)
    ocr_keyword_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)

    tk.Label(ocr_frame, text="✏️ Extra Text:", bg="#f4f6f7").grid(row=2, column=0, sticky="w", pady=5)
    ocr_extra_entry = tk.Entry(ocr_frame, width=40)
    ocr_extra_entry.grid(row=2, column=1, sticky="w", padx=5, pady=5)

    tk.Label(ocr_frame, text="📁 Output Folder:", bg="#f4f6f7").grid(row=3, column=0, sticky="w")
    ocr_out_entry = tk.Entry(ocr_frame, width=65)
    ocr_out_entry.grid(row=3, column=1, padx=5)
    tk.Button(ocr_frame, text="Browse", command=lambda: browse_out(ocr_out_entry), bg="#5dade2", fg="white").grid(row=3, column=2, padx=5)

    ocr_log_frame = tk.LabelFrame(ocr_tab, text="Log Output", font=("Segoe UI", 10, "bold"), padx=10, pady=10, bg="#f4f6f7")
    ocr_log_frame.pack(fill="both", expand=True, padx=15, pady=10)
    ocr_log_box = scrolledtext.ScrolledText(ocr_log_frame, width=110, height=15, font=("Consolas", 9))
    ocr_log_box.pack(fill="both", expand=True)

    ocr_btn_frame = tk.Frame(ocr_tab, bg="#f4f6f7", pady=10)
    ocr_btn_frame.pack()
    tk.Button(ocr_btn_frame, text="▶ Run OCR", bg="#28b463", fg="white", width=15, height=2,
              command=lambda: process_pdf(ocr_pdf_entry.get(), ocr_keyword_entry.get(), ocr_extra_entry.get(), ocr_out_entry.get(), ocr_log_box)).pack(side="left", padx=10)
    tk.Button(ocr_btn_frame, text="🧹 Clear Log", bg="#e67e22", fg="white", width=15, height=2,
              command=lambda: clear_log(ocr_log_box)).pack(side="left", padx=10)

    # ---------- SPLITTER TAB ----------
    split_tab = tk.Frame(notebook, bg="#f4f6f7")
    notebook.add(split_tab, text="✂ PDF Splitter")

    split_frame = tk.Frame(split_tab, bg="#f4f6f7", padx=15, pady=10)
    split_frame.pack(fill="x")

    tk.Label(split_frame, text="📄 PDF File:", bg="#f4f6f7").grid(row=0, column=0, sticky="w")
    split_pdf_entry = tk.Entry(split_frame, width=65)
    split_pdf_entry.grid(row=0, column=1, padx=5)
    tk.Button(split_frame, text="Browse", command=lambda: browse_pdf(split_pdf_entry), bg="#5dade2", fg="white").grid(row=0, column=2, padx=5)

    tk.Label(split_frame, text="🆔 Start Code:", bg="#f4f6f7").grid(row=1, column=0, sticky="w", pady=5)
    split_startcode_entry = tk.Entry(split_frame, width=40)
    split_startcode_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)

    tk.Label(split_frame, text="✏️ Extra Text:", bg="#f4f6f7").grid(row=2, column=0, sticky="w", pady=5)
    split_extra_entry = tk.Entry(split_frame, width=40)
    split_extra_entry.grid(row=2, column=1, sticky="w", padx=5, pady=5)

    tk.Label(split_frame, text="📁 Output Folder:", bg="#f4f6f7").grid(row=3, column=0, sticky="w")
    split_out_entry = tk.Entry(split_frame, width=65)
    split_out_entry.grid(row=3, column=1, padx=5)
    tk.Button(split_frame, text="Browse", command=lambda: browse_out(split_out_entry), bg="#5dade2", fg="white").grid(row=3, column=2, padx=5)

    tk.Label(split_frame, text="📄 Page Range (start-end):", bg="#f4f6f7").grid(row=4, column=0, sticky="w", pady=5)
    split_start_page = tk.Entry(split_frame, width=10)
    split_start_page.grid(row=4, column=1, sticky="w", padx=5, pady=5)
    split_end_page = tk.Entry(split_frame, width=10)
    split_end_page.grid(row=4, column=1, sticky="w", padx=70, pady=5)

    split_log_frame = tk.LabelFrame(split_tab, text="Log Output", font=("Segoe UI", 10, "bold"), padx=10, pady=10, bg="#f4f6f7")
    split_log_frame.pack(fill="both", expand=True, padx=15, pady=10)
    split_log_box = scrolledtext.ScrolledText(split_log_frame, width=110, height=15, font=("Consolas", 9))
    split_log_box.pack(fill="both", expand=True)

    tk.Button(split_tab, text="▶ Split PDF", bg="#28b463", fg="white", width=15, height=2,
              command=lambda: split_pdf_auto_increment(
                  split_pdf_entry.get(),
                  split_out_entry.get(),
                  split_startcode_entry.get(),
                  split_extra_entry.get(),
                  int(split_start_page.get() or 1),
                  int(split_end_page.get() or 1),
                  split_log_box
              )).pack(pady=5)
    tk.Button(split_tab, text="🧹 Clear Log", bg="#e67e22", fg="white", width=15, height=2,
              command=lambda: clear_log(split_log_box)).pack(pady=5)

    # ---------- MERGER TAB ----------
    def build_merger_tab(notebook):
        tab = tk.Frame(notebook, bg="#f4f6f7")
        notebook.add(tab, text="🔗 PDF Merger")

        header = tk.Label(tab, text="PDF Merger", font=("Segoe UI", 14, "bold"),
                          bg="#27ae60", fg="white", pady=10)
        header.pack(fill="x")

        form3 = tk.Frame(tab, padx=15, pady=10, bg="#f4f6f7")
        form3.pack(fill="x")

        # --- File listbox + controls ---
        file_listbox = tk.Listbox(form3, width=90, height=8, selectmode=tk.EXTENDED, font=("Consolas", 10))
        file_listbox.grid(row=0, column=0, columnspan=4, padx=5, pady=5)

        def add_files_to_listbox():
            files = filedialog.askopenfilenames(filetypes=[("PDF Files", "*.pdf")])
            for f in files:
                file_listbox.insert(tk.END, f)

        def remove_selected_files():
            selected = list(file_listbox.curselection())
            for i in reversed(selected):
                file_listbox.delete(i)

        def move_up():
            sel = file_listbox.curselection()
            if not sel:
                return
            for i in sel:
                if i == 0:
                    continue
                text = file_listbox.get(i)
                above = file_listbox.get(i - 1)
                file_listbox.delete(i - 1, i)
                file_listbox.insert(i - 1, text)
                file_listbox.insert(i, above)
            file_listbox.selection_clear(0, tk.END)

        def move_down():
            sel = file_listbox.curselection()
            if not sel:
                return
            for i in reversed(sel):
                if i == file_listbox.size() - 1:
                    continue
                text = file_listbox.get(i)
                below = file_listbox.get(i + 1)
                file_listbox.delete(i, i + 1)
                file_listbox.insert(i, below)
                file_listbox.insert(i + 1, text)
            file_listbox.selection_clear(0, tk.END)

        tk.Button(form3, text="Add Files", width=12, command=add_files_to_listbox, bg="#5dade2", fg="white").grid(row=1, column=0, pady=5)
        tk.Button(form3, text="Remove Selected", width=15, command=remove_selected_files, bg="#e74c3c", fg="white").grid(row=1, column=1, pady=5)
        tk.Button(form3, text="Move Up", width=12, command=move_up, bg="#f39c12", fg="white").grid(row=1, column=2, pady=5)
        tk.Button(form3, text="Move Down", width=12, command=move_down, bg="#f39c12", fg="white").grid(row=1, column=3, pady=5)

        tk.Label(form3, text="Output File:", bg="#f4f6f7").grid(row=2, column=0, sticky="w", pady=10)
        out_entry = tk.Entry(form3, width=60)
        out_entry.grid(row=2, column=1, padx=5)
        tk.Button(form3, text="Browse", command=lambda: out_entry.insert(0, filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF Files", "*.pdf")])), bg="#5dade2", fg="white").grid(row=2, column=2)

        log_box = scrolledtext.ScrolledText(tab, width=110, height=10, font=("Consolas", 10))
        log_box.pack(fill="both", expand=True, padx=15, pady=10)

        tk.Button(tab, text="▶ Merge PDFs", bg="#28b463", fg="white", width=15,
                  command=lambda: merge_pdfs(list(file_listbox.get(0, tk.END)), out_entry.get(), log_box)).pack(pady=5)
        tk.Button(tab, text="🧹 Clear Log", bg="#e67e22", fg="white", width=15,
                  command=lambda: clear_log(log_box)).pack(pady=5)

    build_merger_tab(notebook)

    # ---------- AUTO MERGE TAB ----------
    auto_tab = tk.Frame(notebook, bg="#f4f6f7")
    notebook.add(auto_tab, text="🤖 Auto Merger")

    auto_frame = tk.Frame(auto_tab, bg="#f4f6f7", padx=15, pady=10)
    auto_frame.pack(fill="x")

    tk.Label(auto_frame, text="📁 Folder:", bg="#f4f6f7").grid(row=0, column=0, sticky="w")
    auto_folder_entry = tk.Entry(auto_frame, width=65)
    auto_folder_entry.grid(row=0, column=1, padx=5)
    tk.Button(auto_frame, text="Browse", command=lambda: browse_out(auto_folder_entry), bg="#5dade2", fg="white").grid(row=0, column=2, padx=5)

    tk.Label(auto_frame, text="SBR File Name:", bg="#f4f6f7").grid(row=1, column=0, sticky="w", pady=5)
    sbr_entry = tk.Entry(auto_frame, width=40)
    sbr_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)

    tk.Label(auto_frame, text="OR File Name:", bg="#f4f6f7").grid(row=2, column=0, sticky="w", pady=5)
    or_entry = tk.Entry(auto_frame, width=40)
    or_entry.grid(row=2, column=1, sticky="w", padx=5, pady=5)

    auto_log_box = scrolledtext.ScrolledText(auto_tab, width=110, height=15, font=("Consolas", 9))
    auto_log_box.pack(fill="both", expand=True, padx=15, pady=10)

    tk.Button(auto_tab, text="▶ Auto Merge", bg="#28b463", fg="white", width=15, height=2,
              command=lambda: auto_merge_with_input(auto_folder_entry.get(), sbr_entry.get(), or_entry.get(), auto_log_box)).pack(pady=5)
    tk.Button(auto_tab, text="🧹 Clear Log", bg="#e67e22", fg="white", width=15, height=2,
              command=lambda: clear_log(auto_log_box)).pack(pady=5)

    root.mainloop()

if __name__ == "__main__":
    main()
