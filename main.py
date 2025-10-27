import tkinter as tk
from tkinter import ttk
from gui_tabs.ocr_tab import build_ocr_tab
from gui_tabs.splitter_tab import build_splitter_tab
from gui_tabs.merger_tab import build_merger_tab
from gui_tabs.auto_merge_tab import build_auto_merge_tab

def main():
    root = tk.Tk()
    root.title("📑 PDF Tools (OCR + Splitter + Merger + Auto Merge)")
    root.geometry("950x650")
    root.configure(bg="#f4f6f7")

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True)

    build_ocr_tab(notebook)
    build_splitter_tab(notebook)
    build_merger_tab(notebook)
    build_auto_merge_tab(notebook)

    root.mainloop()

if __name__ == "__main__":
    main()
