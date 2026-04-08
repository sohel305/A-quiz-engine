from app.database import SessionLocal
from app.services.pdf_extractor import extract_text_from_pdf, detect_subject_and_grade
from app.services.chunker import chunk_pages, generate_source_id
from app.models import Source, Chunk
from app.schemas.ingest import IngestResponse, ChunkResponse

def test_manual_ingest():
    db = SessionLocal()
    try:
        existing_count = db.query(Source).count()
        source_id = generate_source_id(existing_count)
        
        filename = "peblo_pdf_grade3_science_plants_animals.pdf"
        file_path = "pdfs/peblo_pdf_grade3_science_plants_animals.pdf"
        
        info = detect_subject_and_grade(filename)
        grade = info.get("grade")
        subject = info.get("subject", "General")
        
        pages = extract_text_from_pdf(file_path)
        chunks = chunk_pages(pages, source_id, grade, subject)
        
        source = Source(
            source_id=source_id,
            filename=filename,
            grade=grade,
            subject=subject,
            total_chunks=len(chunks)
        )
        db.add(source)
            
        chunk_responses = []
        for chunk_data in chunks:
            chunk = Chunk(
                chunk_id=chunk_data["chunk_id"],
                source_id=chunk_data["source_id"],
                content=chunk_data["content"],
                chunk_index=chunk_data["chunk_index"],
                grade=chunk_data["grade"],
                subject=chunk_data["subject"],
                topic=chunk_data["topic"]
            )
            db.add(chunk)
            chunk_responses.append(ChunkResponse(
                chunk_id=chunk.chunk_id,
                chunk_index=chunk.chunk_index,
                topic=chunk.topic,
                content_preview=chunk.content[:100]
            ))
            
        db.commit()
        
        res = IngestResponse(
            source_id=source_id,
            filename=filename,
            grade=grade,
            subject=subject,
            total_chunks=len(chunks),
            chunks=chunk_responses,
            message="PDF ingested and chunked successfully"
        )
        print("Success! Pydantic Response created:", res.model_dump_json())
    except Exception as e:
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_manual_ingest()
