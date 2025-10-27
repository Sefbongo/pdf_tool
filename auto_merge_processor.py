import os
from tkinter import messagebox
from merger_processor import merge_pdfs  # your existing merge function

def auto_merge_with_input(folder, sbr_filename, or_filename, log_box):
    if not folder or not os.path.isdir(folder):
        messagebox.showerror("Error", "Invalid folder selected.")
        return

    log_box.insert("end", f"\n📁 Selected folder: {folder}\n")

    files = os.listdir(folder)
    pdf_files = [f for f in files if f.lower().endswith(".pdf")]

    sbr_file = os.path.join(folder, sbr_filename)
    or_file = os.path.join(folder, or_filename)

    # Select files, exclude SBR and OR themselves
    pnp_files = [f for f in pdf_files if f.lower().startswith("pnp_") and f != sbr_filename]
    csr_files = [f for f in pdf_files if f.lower().startswith("csr_") and f != or_filename]

    # Merge PNP + SBR
    if os.path.exists(sbr_file) and pnp_files:
        log_box.insert("end", f"\n🔷 Merging PNP_*.pdf with {os.path.basename(sbr_file)}\n")
        for pnp in pnp_files:
            engine_no = os.path.splitext(pnp)[0].split("_")[1]
            output_file = os.path.join(folder, f"PNP_SBR_{engine_no}.pdf")

            # Checkpoint: skip if output already exists
            if os.path.exists(output_file):
                log_box.insert("end", f"⏭ Skipping {pnp} — merged file already exists.\n")
                continue

            merge_pdfs([os.path.join(folder, pnp), sbr_file], output_file, log_box)
            os.remove(os.path.join(folder, pnp))
            log_box.insert("end", f"🗑 Deleted source file: {pnp}\n")
    else:
        log_box.insert("end", f"\n⚠️ SBR file '{sbr_filename}' not found or no PNP_*.pdf files.\n")

    # Merge CSR + OR
    if os.path.exists(or_file) and csr_files:
        log_box.insert("end", f"\n🔶 Merging CSR_*.pdf with {os.path.basename(or_file)}\n")
        for csr in csr_files:
            engine_no = os.path.splitext(csr)[0].split("_")[1]
            output_file = os.path.join(folder, f"CSR_OR_{engine_no}.pdf")

            # Checkpoint: skip if output already exists
            if os.path.exists(output_file):
                log_box.insert("end", f"⏭ Skipping {csr} — merged file already exists.\n")
                continue

            merge_pdfs([os.path.join(folder, csr), or_file], output_file, log_box)
            os.remove(os.path.join(folder, csr))
            log_box.insert("end", f"🗑 Deleted source file: {csr}\n")
    else:
        log_box.insert("end", f"\n⚠️ OR file '{or_filename}' not found or no CSR_*.pdf files.\n")

    log_box.insert("end", "\n✅ Merge process completed.\n")
    log_box.see("end")
