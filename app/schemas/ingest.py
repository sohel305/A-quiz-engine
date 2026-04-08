from pydantic import BaseModel
from typing import Optional, List

class ChunkResponse(BaseModel):
    chunk_id: str
    chunk_index: int
    topic: Optional[str] = None
    content_preview: str

class IngestResponse(BaseModel):
    source_id: str
    filename: str
    grade: Optional[int] = None
    subject: str
    total_chunks: int
    chunks: List[ChunkResponse]
    message: str
