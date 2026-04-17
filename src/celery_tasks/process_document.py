from src.core.ai_model_manager import AIModelManager
from src.core.celery_app import celery_app
from src.core.config import settings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from src.models.document import Document, DocumentChunk, DocumentStatus
from src.models.user import User
import os
import uuid
import logging
import asyncio

logger = logging.getLogger(__name__)

@celery_app.task(bind=True)
def process_document(self, document_id: str, file_path: str):
    """Celery task wrapper: run async processing in event loop."""
    try:
        asyncio.run(_process_document_async(document_id, file_path))
    except Exception:
        logger.exception("Celery task failed for document %s", document_id)


async def _process_document_async(document_id: str, file_path: str):
    engine = create_async_engine(settings.database_url_async, echo=False)
    async_session_maker = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session_maker() as session:
        try:
            try:
                doc_id = uuid.UUID(document_id)
            except Exception:
                logger.exception("Invalid document_id: %s", document_id)
                return

            doc = await session.get(Document, doc_id)
            if not doc:
                logger.error("Document not found: %s", document_id)
                return

            if not os.path.exists(file_path):
                logger.error("File not found: %s", file_path)
                doc.status = DocumentStatus.FAILED
                await session.commit()
                return

            _, ext = os.path.splitext(file_path.lower())
            if ext == ".pdf":
                loader = PyPDFLoader(file_path)
                docs = loader.load()
                text = "\n\n".join([d.page_content for d in docs])
            else:
                loader = TextLoader(file_path, encoding="utf-8")
                docs = loader.load()
                text = "\n\n".join([d.page_content for d in docs])

            splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000, chunk_overlap=200
            )
            texts = splitter.split_text(text)

            embedding_model = await AIModelManager.get_embedding()
            for chunk_text in texts:
                emb = list(embedding_model.embed([chunk_text]))[0]
                chunk = DocumentChunk(
                    document_id=doc_id, text=chunk_text, embedding=emb
                )
                session.add(chunk)

            try:
                doc.text = text[:100000]
                doc.chunks_count = len(texts) or 1
                doc.status = DocumentStatus.PROCESSED
                await session.commit()
                logger.info(
                    "Successfully processed document %s with %d chunks",
                    document_id,
                    doc.chunks_count,
                )
            finally:
                if os.path.exists(file_path):
                    try:
                        os.remove(file_path)
                    except OSError:
                        logger.warning("Failed to delete uploaded file: %s", file_path)

        except Exception:
            await session.rollback()
            logger.exception("Error processing document %s", document_id)
            try:
                doc = await session.get(Document, uuid.UUID(document_id))
                if doc:
                    doc.status = DocumentStatus.FAILED
                    await session.commit()
            except Exception:
                logger.exception("Failed to update document status")
            finally:
                if os.path.exists(file_path):
                    try:
                        os.remove(file_path)
                    except OSError:
                        logger.warning("Failed to delete uploaded file: %s", file_path)
        finally:
            await engine.dispose()
