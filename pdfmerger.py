import tkinter as tk
from tkinter import filedialog
from pypdf import PdfReader, PdfWriter
from tqdm import tqdm
import os

def main():
    root = tk.Tk()
    root.withdraw()  # Hide the main window

    # Select multiple PDFs
    merge_order = filedialog.askopenfilenames(
        title="Select PDFs to Merge",
        filetypes=[("PDF files", "*.pdf")]
    )

    if not merge_order:
        print("⚠️ No files selected.")
        return

    writer = PdfWriter()
    total_pages = 0
    readers = []

    # Count pages
    for file_path in merge_order:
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
    first_file = merge_order[0]
    output_path = os.path.join(os.path.dirname(first_file), "merged_output.pdf")

    with open(output_path, "wb") as f:
        writer.write(f)

    print(f"\n✅ Merged PDF saved to: {output_path}")

if __name__ == "__main__":
    main()
