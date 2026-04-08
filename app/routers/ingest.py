import os
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Source, Chunk
from app.schemas.ingest import IngestResponse, ChunkResponse
from app.services.pdf_extractor import extract_text_from_pdf, detect_subject_and_grade
from app.services.chunker import chunk_pages, generate_source_id

router = APIRouter(prefix="/ingest", tags=["Ingestion"])

PDF_DIR = "pdfs"
os.makedirs(PDF_DIR, exist_ok=True)

@router.post("", response_model=IngestResponse)
async def ingest_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="File must be a PDF")
        
    import uuid
    file_path = os.path.join(PDF_DIR, f"{uuid.uuid4().hex}_{file.filename}")
    try:
        # Save file temporarily
        with open(file_path, "wb") as f:
            f.write(await file.read())
            
        existing_count = db.query(Source).count()
        source_id = generate_source_id(existing_count)
        
        info = detect_subject_and_grade(file.filename)
        grade = info.get("grade")
        subject = info.get("subject", "General")
        
        pages = extract_text_from_pdf(file_path)
        chunks = chunk_pages(pages, source_id, grade, subject)
        
        source = Source(
            source_id=source_id,
            filename=file.filename,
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
        
        return IngestResponse(
            source_id=source_id,
            filename=file.filename,
            grade=grade,
            subject=subject,
            total_chunks=len(chunks),
            chunks=chunk_responses,
            message="PDF ingested and chunked successfully"
        )
        
    except Exception as e:
        db.rollback()
        import traceback
        with open("error_log.txt", "w") as errf:
            errf.write(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
