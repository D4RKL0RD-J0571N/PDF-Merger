import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinterdnd2 import DND_FILES, TkinterDnD
from pypdf import PdfReader, PdfWriter
import threading
import os


class PDFMerger:
    @staticmethod
    def merge(files, output_path, progress_callback=None):
        writer = PdfWriter()
        readers = []
        total_pages = 0

        # Count pages first
        for file_path in files:
            try:
                reader = PdfReader(file_path)
                readers.append(reader)
                total_pages += len(reader.pages)
            except Exception as e:
                raise Exception(f"Failed to read {file_path}: {e}")

        # Merge with progress callback
        count = 0
        for reader in readers:
            for page in reader.pages:
                writer.add_page(page)
                count += 1
                if progress_callback:
                    progress_callback(count, total_pages)

        with open(output_path, "wb") as f:
            writer.write(f)


class PDFMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Merger")

        self.file_paths = []  # store real paths separately

        # File listbox with drag & drop support
        self.listbox = tk.Listbox(root, selectmode=tk.EXTENDED, width=80, height=15)
        self.listbox.pack(pady=10)

        # Register listbox as drop target
        self.listbox.drop_target_register(DND_FILES)
        self.listbox.dnd_bind("<<Drop>>", self.on_drop)

        # Buttons
        btn_frame = tk.Frame(root)
        btn_frame.pack()

        tk.Button(btn_frame, text="Add PDFs", command=self.add_pdfs).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="Remove Selected", command=self.remove_selected).grid(row=0, column=1, padx=5)
        tk.Button(btn_frame, text="Move Up", command=self.move_up).grid(row=0, column=2, padx=5)
        tk.Button(btn_frame, text="Move Down", command=self.move_down).grid(row=0, column=3, padx=5)
        tk.Button(btn_frame, text="Merge PDFs", command=self.merge_pdfs).grid(row=0, column=4, padx=5)

        # Progress bar
        self.progress = ttk.Progressbar(root, orient="horizontal", mode="determinate", length=400)
        self.progress.pack(pady=10)

        # Status label
        self.status_label = tk.Label(root, text="")
        self.status_label.pack()

    def add_files(self, files):
        """Helper to add files from dialog or drag & drop"""
        for f in files:
            if f.lower().endswith(".pdf") and f not in self.file_paths:
                self.file_paths.append(f)
                self.listbox.insert(tk.END, os.path.basename(f))

    def add_pdfs(self):
        files = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF Files", "*.pdf")]
        )
        self.add_files(files)

    def on_drop(self, event):
        # event.data may contain multiple paths with { } wrapping
        raw_files = self.root.tk.splitlist(event.data)
        self.add_files(raw_files)

    def remove_selected(self):
        selection = list(self.listbox.curselection())
        if not selection:
            return
        for i in reversed(selection):
            self.listbox.delete(i)
            self.file_paths.pop(i)

    def move_up(self):
        selection = self.listbox.curselection()
        if not selection:
            return
        index = selection[0]
        if index > 0:
            self.file_paths[index], self.file_paths[index - 1] = self.file_paths[index - 1], self.file_paths[index]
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
            self.file_paths[index], self.file_paths[index + 1] = self.file_paths[index + 1], self.file_paths[index]
            text = self.listbox.get(index)
            self.listbox.delete(index)
            self.listbox.insert(index + 1, text)
            self.listbox.select_set(index + 1)

    def merge_pdfs(self):
        if not self.file_paths:
            messagebox.showwarning("No files", "Please add PDF files first.")
            return

        output_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            title="Save Merged PDF"
        )
        if not output_path:
            return

        thread = threading.Thread(target=self._do_merge, args=(output_path,))
        thread.start()

    def _do_merge(self, output_path):
        try:
            def progress_callback(current, total):
                self.progress["maximum"] = total
                self.progress["value"] = current
                self.status_label.config(text=f"Merging... {current}/{total} pages")
                self.root.update_idletasks()

            PDFMerger.merge(self.file_paths, output_path, progress_callback)
            self.status_label.config(text="Merge complete!")
            messagebox.showinfo("Success", f"Merged PDF saved to:\n{output_path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            self.progress["value"] = 0


if __name__ == "__main__":
    root = TkinterDnD.Tk()  # use TkinterDnD-enabled root
    app = PDFMergerApp(root)
    root.mainloop()
