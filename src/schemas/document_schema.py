import uuid

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import List, Optional


class PostDocumentResponseSchema(BaseModel):
    document_id: str
    status: str


class AskRequestSchema(BaseModel):
    question: str
    document_ids: Optional[List[uuid.UUID]] = None


class DocumentReadSchema(BaseModel):
    id: uuid.UUID
    name: str
    status: str
    chunks_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SourceItemSchema(BaseModel):
    document: str
    chunk_id: uuid.UUID


class AskResponseSchema(BaseModel):
    answer: str
    sources: List[SourceItemSchema]

class SummaryResponseSchema(BaseModel):
    summary: str
    document_id: uuid.UUID