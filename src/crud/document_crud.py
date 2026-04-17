from typing import List, Optional
import uuid

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.document import Document, DocumentStatus, DocumentChunk


async def create_document(db: AsyncSession, user_id: int, filename: str):
    if await check_if_user_upload_file(db, user_id, filename):
        raise FileExistsError("You have already uploaded that file")

    new_doc = Document(
        user_id=user_id,
        name=filename,
        status=DocumentStatus.PROCESSING,
        chunks_count=0,
    )
    try:
        db.add(new_doc)
        await db.commit()
        await db.refresh(new_doc)
        return new_doc
    except SQLAlchemyError:
        await db.rollback()
        raise


async def check_if_user_upload_file(db: AsyncSession, user_id: int, filename: str):
    result = await db.execute(
        select(Document).where(Document.name == filename, Document.user_id == user_id)
    )
    return result.scalar_one_or_none() is not None


async def delete_document(db: AsyncSession, document: Document):
    try:
        await db.delete(document)
        await db.commit()
    except SQLAlchemyError:
        await db.rollback()
        raise


async def delete_document_by_id(
    db: AsyncSession, document_id: uuid.UUID, user_id: int
) -> Optional[Document]:
    try:
        result = await db.execute(
            select(Document).where(
                Document.id == document_id, Document.user_id == user_id
            )
        )
        document = result.scalar_one_or_none()
        if document is None:
            return None

        await db.delete(document)
        await db.commit()
        return document
    except SQLAlchemyError:
        await db.rollback()
        raise


async def get_all_user_documents(db: AsyncSession, user_id: int) -> List[Document]:
    try:
        result = await db.execute(
            select(Document)
            .where(Document.user_id == user_id)
            .order_by(Document.created_at.desc())
        )
        return result.scalars().all()
    except SQLAlchemyError:
        raise


async def get_document_by_id_for_user(
    db: AsyncSession, document_id: uuid.UUID, user_id: int
) -> Optional[Document]:
    result = await db.execute(
        select(Document).where(Document.id == document_id, Document.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def get_relevant_document_chunks(
    db: AsyncSession,
    user_id: int,
    q_emb: list[float],
    document_ids: Optional[list[uuid.UUID]] = None,
    limit: int = 5,
):
    stmt = (
        select(DocumentChunk.id, DocumentChunk.text, Document.name.label("doc_name"))
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(Document.user_id == user_id)
    )

    if document_ids:
        stmt = stmt.where(DocumentChunk.document_id.in_(document_ids))

    stmt = stmt.order_by(DocumentChunk.embedding.op("<->")(q_emb)).limit(limit)
    result = await db.execute(stmt)
    return result.all()


async def get_document_chunks_texts(
    db: AsyncSession, document_id: uuid.UUID
) -> List[str]:
    result = await db.execute(
        select(DocumentChunk.text)
        .where(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.id)
    )
    return result.scalars().all()


async def get_document_with_chunks(
    db: AsyncSession, document_id: uuid.UUID, user_id: int
):
    document = await get_document_by_id_for_user(db, document_id, user_id)
    if document is None:
        return None, []

    chunks = await get_document_chunks_texts(db, document_id)
    return document, chunks
