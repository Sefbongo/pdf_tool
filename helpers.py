import os
import re
from tkinter import filedialog

# --- FILE & FOLDER BROWSING HELPERS ---

def browse_folder(entry_widget):
    folder_path = filedialog.askdirectory(title="Select Folder")
    if folder_path:
        entry_widget.delete(0, "end")
        entry_widget.insert(0, folder_path)

def browse_pdf(entry_widget):
    file_path = filedialog.askopenfilename(
        title="Select PDF File",
        filetypes=[("PDF Files", "*.pdf")]
    )
    if file_path:
        entry_widget.delete(0, "end")
        entry_widget.insert(0, file_path)

def browse_out(entry_widget):
    out_path = filedialog.askdirectory(title="Select Output Folder")
    if out_path:
        entry_widget.delete(0, "end")
        entry_widget.insert(0, out_path)

# --- LOG MANAGEMENT HELPERS ---

def clear_log(log_widget):
    log_widget.delete("1.0", "end")

def append_log(log_widget, message):
    log_widget.insert("end", message + "\n")
    log_widget.see("end")

# --- FILE NAMING HELPERS ---

def safe_filename(name):
    """Sanitize filename (remove invalid chars, trim, limit length)."""
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name[:255]

def ensure_unique_filename(base_path, filename):
    name, ext = os.path.splitext(filename)
    counter = 1
    new_filename = filename
    while os.path.exists(os.path.join(base_path, new_filename)):
        new_filename = f"{name}_{counter}{ext}"
        counter += 1
    return new_filename

# --- NUMERIC SUFFIX HELPERS ---

def has_numeric_suffix(code: str) -> bool:
    return bool(re.search(r'\d+$', code))

def increment_numeric_suffix(code: str) -> str | None:
    m = re.search(r'(\d+)$', code)
    if m:
        num_str = m.group(1)
        prefix = code[:m.start(1)]
        incremented = str(int(num_str) + 1)
        return prefix + incremented
    return None

def next_unique_filename(folder: str, base_name: str) -> str:
    candidate = base_name
    counter = 1
    while os.path.exists(os.path.join(folder, candidate + ".pdf")):
        candidate = f"{base_name}_{counter}"
        counter += 1
    return candidate
