from pypdf import PdfReader, PdfWriter
from tqdm import tqdm

# PDF paths and order
pdf1 = r"C:\Users\Jostin\Desktop\pdf 01.pdf"
pdf2 = r"C:\Users\Jostin\Desktop\pdf 02.pdf"
merge_order = [pdf1, pdf2]  # Change this to control merge order

writer = PdfWriter()

# First, count total pages to show proper progress
total_pages = 0
readers = []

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

# Save the result
output_path = r"C:\Users\Jostin\Desktop\merged_output.pdf"
with open(output_path, "wb") as f:
    writer.write(f)

print(f"\n✅ Merged PDF saved to: {output_path}")
