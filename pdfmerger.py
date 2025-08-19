import tkinter as tk
from tkinter import filedialog, messagebox
from pypdf import PdfReader, PdfWriter
from tqdm import tqdm
import os

class PDFMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Merger")

        # File listbox
        self.listbox = tk.Listbox(root, selectmode=tk.SINGLE, width=80, height=15)
        self.listbox.pack(pady=10)

        # Buttons
        btn_frame = tk.Frame(root)
        btn_frame.pack()

        tk.Button(btn_frame, text="Add PDFs", command=self.add_pdfs).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Remove Selected", command=self.remove_selected).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Move Up", command=self.move_up).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Move Down", command=self.move_down).grid(row=0, column=3, padx=5)
        tk.Button(btn_frame, text="Merge PDFs", command=self.merge_pdfs).grid(row=0, column=4, padx=5)

    def add_pdfs(self):
        files = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF Files", "*.pdf")]
        )
        for f in files:
            self.listbox.insert(tk.END, f)

    def remove_selected(self):
        selection = self.listbox.curselection()
        for i in reversed(selection):  # Remove from end to avoid index shift
            self.listbox.delete(i)

    def move_up(self):
        selection = self.listbox.curselection()
        if not selection:
            return
        index = selection[0]
        if index > 0:
            text = self.listbox.get(index)
            self.listbox.delete(index)
            self.listbox.insert(index - 1, text)
            self.listbox.select_set(index - 1)

    def move_down(self):
        selection = self.listbox.curselection()
        if not selection:
            return
        index = selection[0]
        if index < self.listbox.size() - 1:
            text = self.listbox.get(index)
            self.listbox.delete(index)
            self.listbox.insert(index + 1, text)
            self.listbox.select_set(index + 1)

    def merge_pdfs(self):
        files = self.listbox.get(0, tk.END)
        if not files:
            messagebox.showwarning("No files", "Please add PDF files first.")
            return

        writer = PdfWriter()
        total_pages = 0
        readers = []

        # Count pages
        for file_path in files:
            reader = PdfReader(file_path)
            readers.append(reader)
            total_pages += len(reader.pages)

        # Merge with progress bar
        with tqdm(total=total_pages, desc="Merging PDFs", unit="page") as pbar:
            for reader in readers:
                for page in reader.pages:
                    writer.add_page(page)
                    pbar.update(1)

        # Save result
        output_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            title="Save Merged PDF"
        )
        if not output_path:
            return

        with open(output_path, "wb") as f:
            writer.write(f)

        messagebox.showinfo("Success", f"Merged PDF saved to:\n{output_path}")

if __name__ == "__main__":
    root = tk.Tk()
    app = PDFMergerApp(root)
    root.mainloop()
