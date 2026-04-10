import json
import re
import pdfplumber

def extract_chapters_and_verses(pdf_path, output_path):
    data = {"chapters": []}
    current_chapter = None
    current_verse = None

    # Extract all text from PDF
    all_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                all_text += text + "\n"

    # Split into lines and strip
    lines = [line.strip() for line in all_text.splitlines() if line.strip()]

    # Find the start of the main content after "THE DISCIPLIC SUCCESSION"
    start_index = 0
    for idx, line in enumerate(lines):
        if "THE DISCIPLIC SUCCESSION" in line.upper():
            start_index = idx + 1  # Start from the next line
            break

    i = start_index
    while i < len(lines):
        line = lines[i]
        
        # Match chapter headers (e.g., "CHAPTER 1" or "CHAPTER ONE")
        if line.startswith("CHAPTER "):
            chapter_match = re.search(r"CHAPTER (\w+)", line)
            if chapter_match:
                chapter_num_str = chapter_match.group(1)
                # Try to convert to int, otherwise map words
                try:
                    chapter_number = int(chapter_num_str)
                except ValueError:
                    word_to_num = {
                        "ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5,
                        "SIX": 6, "SEVEN": 7, "EIGHT": 8, "NINE": 9, "TEN": 10,
                        "ELEVEN": 11, "TWELVE": 12, "THIRTEEN": 13, "FOURTEEN": 14,
                        "FIFTEEN": 15, "SIXTEEN": 16, "SEVENTEEN": 17, "EIGHTEEN": 18
                    }
                    chapter_number = word_to_num.get(chapter_num_str.upper(), 0)
                current_chapter = {
                    "chapter": chapter_number,
                    "verses": []
                }
                data["chapters"].append(current_chapter)
                current_verse = None
        
        # Match verse headers (e.g., "TEXT 1")
        elif line.startswith("TEXT "):
            verse_match = re.match(r"TEXT (\d+)", line)
            if verse_match and current_chapter:
                verse_number = int(verse_match.group(1))
                current_verse = {
                    "verse": verse_number,
                    "devanagari": "",
                    "iast": "",
                    "word_for_word": "",
                    "translation": "",
                    "purport": ""
                }
                current_chapter["verses"].append(current_verse)
                
                # Collect devanagari until line ends with ")) <verse_number> ))"
                i += 1
                devanagari_lines = []
                while i < len(lines):
                    if lines[i].endswith(f")) {verse_number} ))"):
                        devanagari_lines.append(lines[i])
                        break
                    devanagari_lines.append(lines[i])
                    i += 1
                current_verse["devanagari"] = "\n".join(devanagari_lines)
                
                # Collect IAST until line contains ";"
                i += 1
                iast_lines = []
                while i < len(lines) and ";" not in lines[i]:
                    iast_lines.append(lines[i])
                    i += 1
                current_verse["iast"] = "\n".join(iast_lines)
                
                # Collect word_for_word from current line until "TRANSLATION"
                word_for_word_lines = []
                while i < len(lines) and lines[i] != "TRANSLATION":
                    word_for_word_lines.append(lines[i])
                    i += 1
                current_verse["word_for_word"] = "\n".join(word_for_word_lines)
                
                # Collect translation until "PURPORT"
                i += 1  # skip "TRANSLATION"
                translation_lines = []
                while i < len(lines) and lines[i] != "PURPORT":
                    translation_lines.append(lines[i])
                    i += 1
                current_verse["translation"] = "\n".join(translation_lines)
                
                # Collect purport until next "TEXT" or "CHAPTER"
                i += 1  # skip "PURPORT"
                purport_lines = []
                while i < len(lines) and not (lines[i].startswith("TEXT ") or lines[i].startswith("CHAPTER ")):
                    purport_lines.append(lines[i])
                    i += 1
                current_verse["purport"] = "\n".join(purport_lines)
                i -= 1  # adjust for the outer loop increment
        
        i += 1

    # Save to JSON
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Saved JSON to {output_path}")

# Run the script
if __name__ == "__main__":
    pdf_path = "./Bhagavad-gita-As-It-Is.pdf"  # Update this if needed
    output_path = "./bhagavad-gita.json"  # Update this if needed
    extract_chapters_and_verses(pdf_path, output_path)