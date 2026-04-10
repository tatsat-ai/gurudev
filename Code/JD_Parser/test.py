import pdfplumber

PDF_PATH = "O:/RAG/Jaiva-dharma-5Ed-2013.pdf"

with pdfplumber.open(PDF_PATH) as pdf:
    total = len(pdf.pages)
    print(f"Total pages: {total}")
    for i in range(879, total):
        text = pdf.pages[i].extract_text()
        if text:
            first_line = text.strip().split('\n')[0]
            print(f"Page {i+1}: {first_line[:80]}")