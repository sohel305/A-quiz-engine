import fitz  # PyMuPDF
import re

def extract_text_from_pdf(file_path: str) -> list[dict]:
    """
    Opens PDF and extracts text per page.
    Cleans text: strips whitespace, removes extra blank lines, skips pages with < 20 chars
    """
    doc = fitz.open(file_path)
    pages_data = []

    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text()

        # Clean text
        text = text.strip()
        text = re.sub(r'\n\s*\n', '\n', text)  # remove extra blank lines
        
        if len(text) >= 20:
            pages_data.append({
                "page_number": page_num + 1,
                "text": text
            })

    doc.close()
    return pages_data

def detect_subject_and_grade(filename: str) -> dict:
    """
    Parses grade and subject from the filename.
    """
    filename_lower = filename.lower()
    
    grade = None
    if "grade1" in filename_lower:
        grade = 1
    elif "grade3" in filename_lower:
        grade = 3
    elif "grade4" in filename_lower:
        grade = 4

    subject = "General"
    if "math" in filename_lower:
        subject = "Math"
    elif "science" in filename_lower:
        subject = "Science"
    elif "english" in filename_lower:
        subject = "English"

    return {"grade": grade, "subject": subject}
