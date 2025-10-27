# auto_merger.py
import os
from pdf_merger import merge_pdfs
from tkinter import messagebox

def auto_merge_with_input(folder, sbr_filename, or_filename, log_box):
    if not folder or not os.path.isdir(folder):
        messagebox.showerror("Error", "Invalid folder selected.")
        return
    log_box.insert("end", f"\n📁 Selected folder: {folder}\n")
    files = os.listdir(folder)
    pdf_files = [f for f in files if f.lower().endswith(".pdf")]
    sbr_file = os.path.join(folder, sbr_filename)
    or_file = os.path.join(folder, or_filename)
    pnp_files = [os.path.join(folder, f) for f in pdf_files if f.lower().startswith("pnp_")]
    csr_files = [os.path.join(folder, f) for f in pdf_files if f.lower().startswith("csr_")]
    if os.path.exists(sbr_file) and pnp_files:
        log_box.insert("end", f"\n🔷 Merging PNP_*.pdf with {os.path.basename(sbr_file)}\n")
        for pnp in pnp_files:
            merge_pdfs([pnp, sbr_file], pnp, log_box)
    else:
        log_box.insert("end", f"\n⚠️ SBR file '{sbr_filename}' not found or no PNP_*.pdf files.\n")
    if os.path.exists(or_file) and csr_files:
        log_box.insert("end", f"\n🔶 Merging CSR_*.pdf with {os.path.basename(or_file)}\n")
        for csr in csr_files:
            merge_pdfs([csr, or_file], csr, log_box)
    else:
        log_box.insert("end", f"\n⚠️ OR file '{or_filename}' not found or no CSR_*.pdf files.\n")
    log_box.insert("end", "\n✅ Merge process completed.\n")
    log_box.see("end")
