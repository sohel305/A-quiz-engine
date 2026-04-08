import re

TOPIC_KEYWORDS = [
    "shapes", "numbers", "counting", "grammar", 
    "vocabulary", "plants", "animals", "sentences", 
    "addition", "subtraction"
]

def chunk_pages(pages: list[dict], source_id: str, grade: int, subject: str, chunk_size: int = 500) -> list[dict]:
    """
    Combines all page texts and splits into chunks of approximately chunk_size at sentence boundaries.
    """
    full_text = " ".join([p["text"] for p in pages])
    
    # Split text intelligently at sentence boundaries (. or \n or ? or !)
    # We use regex to split by these delimiters, keeping the delimiter.
    # A simple approach is split by regex and re-assemble.
    sentences = re.split(r'(?<=[.!?\n])\s+', full_text)
    
    chunks = []
    current_chunk_text = ""
    chunk_index = 1

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
            
        if len(current_chunk_text) + len(sentence) <= chunk_size or not current_chunk_text:
            if current_chunk_text:
                current_chunk_text += " " + sentence
            else:
                current_chunk_text = sentence
        else:
            # Current chunk is full, save it
            topic = _detect_topic(current_chunk_text, subject)
            chunks.append({
                "chunk_id": f"{source_id}_CH_{chunk_index:02d}",
                "source_id": source_id,
                "content": current_chunk_text,
                "chunk_index": chunk_index,
                "grade": grade,
                "subject": subject,
                "topic": topic
            })
            chunk_index += 1
            current_chunk_text = sentence

    # Don't forget the last chunk
    if current_chunk_text:
        topic = _detect_topic(current_chunk_text, subject)
        chunks.append({
            "chunk_id": f"{source_id}_CH_{chunk_index:02d}",
            "source_id": source_id,
            "content": current_chunk_text,
            "chunk_index": chunk_index,
            "grade": grade,
            "subject": subject,
            "topic": topic
        })

    return chunks

def _detect_topic(text: str, default_subject: str) -> str:
    """Helper to find the first matching topic keyword, falling back to subject."""
    text_lower = text.lower()
    for kw in TOPIC_KEYWORDS:
        if kw in text_lower:
            return kw
    return default_subject

def generate_source_id(existing_count: int) -> str:
    """
    Returns a formatted source ID like SRC_001
    """
    return f"SRC_{existing_count + 1:03d}"
