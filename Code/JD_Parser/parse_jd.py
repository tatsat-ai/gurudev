import pdfplumber
import json
import re

PDF_PATH = "O:/RAG/Jaiva-dharma-5Ed-2013.pdf"
OUTPUT_PATH = "C:/Code/JD_Parser/jaiva_dharma.json"

def clean_line(line):
    """Strip leading/trailing whitespace"""
    return line.strip()

def is_page_header(line):
    """Detect and skip page headers"""
    # Even pages: "191 Jaiva-dharma Chapter 8" style
    # Odd pages: "Nitya-dharma & Vaisnava Behavior 191" style
    if re.search(r'^\d+\s+jaiva.dharma', line, re.IGNORECASE):
        return True
    if re.search(r'jaiva.dharma\s+\d+$', line, re.IGNORECASE):
        return True
    # Real page headers look like "JaiVa-DHarMa cHaPTEr 1" - have text before "chapter"
    if re.search(r'\w+.+chapter\s+\d+\s*$', line, re.IGNORECASE) and len(line) < 60:
        return True
    # Short lines ending in page number that look like chapter titles
    if re.search(r'\s+\d{2,3}$', line) and len(line) < 60:
        return True
    return False

def is_chapter_end(line):
    return bool(re.search(r'thus ends', line, re.IGNORECASE))

def is_chapter_start(line):
    return bool(re.match(r'^chapter\s+\d+\s*$', line, re.IGNORECASE))

def is_division_start(line):
    patterns = [
        r'^first\s+division\s*$',
        r'^second\s+division\s*$',
        r'^third\s+division\s*$',
    ]
    return any(re.match(p, line, re.IGNORECASE) for p in patterns)

def is_division_end(line):
    return bool(re.match(r'^end\s+of\s+the\s+(first|second|third)\s+division\s*$', 
                         line, re.IGNORECASE))
    
def detect_speaker(line):
    """Detect dialogue speaker - Name followed by colon"""
    match = re.match(r'^([A-ZÇŚŃĀĪŪa-z][a-zäéīūāçśñ\s]{2,30}):\s*(.*)', line)
    if match:
        return match.group(1).strip(), match.group(2).strip()
    return None, line

def extract_text_from_pdf(pdf_path):
    """Extract all text from PDF page by page"""
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages[45:880], start=46):
            text = page.extract_text()
            if text:
                pages.append((i + 1, text))
    return pages

def parse(pages):
    book = {
        "title": "Jaiva-dharma",
        "author": "Śrīla Bhaktivedānta Nārāyaṇa Gosvāmī Mahārāja",
        "divisions": []
    }

    current_division = {"division": 1, "title": "First Division", "chapters": []}
    current_chapter = None
    current_paragraph = []
    current_speaker = "Narrator"

    def save_paragraph():
        if current_paragraph and current_chapter is not None:
            text = " ".join(current_paragraph).strip()
            if text:
                current_chapter["passages"].append({
                    "speaker": current_speaker,
                    "text": text
                })
        current_paragraph.clear()

    division_count = 1

    for page_num, page_text in pages:
        lines = page_text.split('\n')

        i = 0
        while i < len(lines):
            line = clean_line(lines[i])

            # Skip empty lines — save current paragraph
            if not line:
                save_paragraph()
                i += 1
                continue

            # Division marker
            if is_division_end(line):
                print(f"Division end on page {page_num}: [{line}]")
                save_paragraph()
                if current_chapter:
                    current_division["chapters"].append(current_chapter)
                    current_chapter = None
                book["divisions"].append(current_division)
                current_division = None  # ADD THIS
                i += 1
                continue

            if is_division_start(line):
                print(f"Division start on page {page_num}: [{line}]")
                division_count += 1
                titles = {2: "Second Division", 3: "Third Division"}
                current_division = {
                    "division": division_count,
                    "title": titles.get(division_count, f"Division {division_count}"),
                    "chapters": []
                }
                i += 1
                continue

            # Chapter end marker
            if is_chapter_end(line):
                save_paragraph()
                i += 1
                continue

            # Chapter start
            if is_chapter_start(line):
                print(f"Found chapter: [{line}] on page {page_num}")
                save_paragraph()
                if current_chapter:
                    current_division["chapters"].append(current_chapter)

                # Get chapter number
                num_match = re.search(r'\d+', line)
                chapter_num = int(num_match.group()) if num_match else 0

                # Next non-empty line is chapter title
                title_line = ""
                j = i + 1
                while j < len(lines):
                    next_line = clean_line(lines[j])
                    if next_line and not is_page_header(next_line):
                        title_line = next_line
                        i = j
                        break
                    j += 1

                current_chapter = {
                    "chapter": chapter_num,
                    "title": title_line,
                    "passages": []
                }
                current_speaker = "Narrator"
                i += 1
                continue

            # Skip page headers
            if is_page_header(line):
                i += 1
                continue

            # Detect speaker change
            speaker, remainder = detect_speaker(line)
            if speaker:
                save_paragraph()
                current_speaker = speaker
                if remainder:
                    current_paragraph.append(remainder)
                i += 1
                continue

            # Regular content line
            current_paragraph.append(line)
            i += 1

    # Save any remaining content
    save_paragraph()
    if current_division is not None:
        if current_chapter:
            current_division["chapters"].append(current_chapter)
        book["divisions"].append(current_division)

    return book

def main():
    print("Extracting text from PDF...")
    pages = extract_text_from_pdf(PDF_PATH)
    print(f"Extracted {len(pages)} pages")

    print("Parsing structure...")
    book = parse(pages)

    total_passages = sum(
        len(ch["passages"])
        for div in book["divisions"]
        for ch in div["chapters"]
    )
    print(f"Found {len(book['divisions'])} divisions")
    print(f"Found {sum(len(d['chapters']) for d in book['divisions'])} chapters")
    print(f"Found {total_passages} passages")

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(book, f, ensure_ascii=False, indent=2)
    print(f"Saved to {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
