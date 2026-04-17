from typing import Annotated, List
import os
import uuid
import logging

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException,
    Response,
    status,
)
import aiofiles
from sqlalchemy.exc import SQLAlchemyError

from src.core.ai_model_manager import AIModelManager
from src.core.db import get_async_session
from src.auth.dependencies import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession
from src.crud.document_crud import (
    create_document,
    delete_document,
    delete_document_by_id,
    get_all_user_documents,
    get_document_with_chunks,
    get_relevant_document_chunks,
)
from src.schemas.document_schema import (
    DocumentReadSchema,
    PostDocumentResponseSchema,
    AskRequestSchema,
    AskResponseSchema,
    SourceItemSchema,
    SummaryResponseSchema,
)
from src.models.document import DocumentStatus
from src.models.user import User
from src.celery_tasks.process_document import process_document

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1")


@router.post("/documents", response_model=PostDocumentResponseSchema)
async def upload_document(
    db: Annotated[AsyncSession, Depends(get_async_session)],
    current_user: Annotated[User, Depends(get_current_user)],
    file: UploadFile = File(...),
):
    allowed_extensions = {".pdf", ".md", ".txt"}
    filename = os.path.basename(file.filename)
    _, ext = os.path.splitext(filename.lower())
    if ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported document type. Allowed extensions: pdf, md, txt.",
        )
    try:
        new_doc = await create_document(
            db,
            user_id=current_user.id,
            filename=filename,
        )
    except FileExistsError | SQLAlchemyError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    uploads_dir = os.path.join(os.getcwd(), "uploads")
    os.makedirs(uploads_dir, exist_ok=True)

    safe_filename = f"{new_doc.id}_{uuid.uuid4().hex}_{filename}"
    file_path = os.path.join(uploads_dir, safe_filename)

    try:
        async with aiofiles.open(file_path, "wb") as out_file:
            while content := await file.read(1024 * 1024):
                await out_file.write(content)
    except Exception as e:
        logger.error(f"File upload failed: {e}")
        try:
            await delete_document(db, new_doc)
        except SQLAlchemyError as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to save file."
        )

    process_document.delay(str(new_doc.id), file_path)

    return PostDocumentResponseSchema(
        document_id=str(new_doc.id), status=new_doc.status.value.lower()
    )


@router.get("/documents", response_model=List[DocumentReadSchema])
async def get_all(
    db: Annotated[AsyncSession, Depends(get_async_session)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    try:
        return await get_all_user_documents(db, current_user.id)
    except SQLAlchemyError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/ask", response_model=AskResponseSchema)
async def ask(
    request: AskRequestSchema,
    db: Annotated[AsyncSession, Depends(get_async_session)],
    current_user: Annotated[User, Depends(get_current_user)],
):

    embedding_model = await AIModelManager.get_embedding()
    llm = AIModelManager.get_llm()

    try:
        q_emb = list(embedding_model.query_embed(request.question))[0]
    except Exception as e:
        logger.error(f"Embedding generation failed: {e}")
        raise HTTPException(
            status_code=500, detail="Failed to process question embedding."
        )

    try:
        rows = await get_relevant_document_chunks(
            db,
            current_user.id,
            q_emb,
            document_ids=request.document_ids,
            limit=5,
        )
    except SQLAlchemyError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not rows:
        return AskResponseSchema(
            answer="I couldn't find any relevant information in your documents to answer that.",
            sources=[],
        )

    context_segments = []
    sources = []

    for r in rows:
        context_segments.append(f"Document: {r.doc_name}\nContent: {r.text}")
        sources.append(SourceItemSchema(document=r.doc_name, chunk_id=r.id))

    context_text = "\n\n---\n\n".join(context_segments)

    prompt = (
        "You are a professional assistant. Use the provided context to answer the question accurately.\n"
        "If the answer isn't in the context, say you don't know. Cite your sources.\n\n"
        f"Context:\n{context_text}\n\n"
        f"Question: {request.question}\n\n"
        "Answer:"
    )

    try:
        response = await llm.ainvoke(prompt)
        answer_text = (
            response.content if hasattr(response, "content") else str(response)
        )
    except Exception as e:
        logger.exception("Groq LLM invocation failed")
        raise HTTPException(
            status_code=502, detail="AI provider error. Please try again later."
        )

    return AskResponseSchema(answer=answer_text, sources=sources)


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete(
    document_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_async_session)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Response:
    try:
        document = await delete_document_by_id(db, document_id, current_user.id)
    except SQLAlchemyError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    uploads_dir = os.path.join(os.getcwd(), "uploads")
    if os.path.isdir(uploads_dir):
        prefix = f"{document_id}_"
        for name in os.listdir(uploads_dir):
            if name.startswith(prefix):
                try:
                    os.remove(os.path.join(uploads_dir, name))
                except OSError:
                    logger.warning("Failed to delete uploaded file: %s", name)

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/summary", response_model=SummaryResponseSchema)
async def get_document_summary(
    document_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_async_session)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    try:
        doc, chunks = await get_document_with_chunks(db, document_id, current_user.id)
    except SQLAlchemyError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    if doc.status != DocumentStatus.PROCESSED:
        raise HTTPException(
            status_code=400,
            detail=f"Document is not ready. Current status: {doc.status.value.lower()}.",
        )

    if not chunks:
        raise HTTPException(
            status_code=404, detail="Document has no content to summarize."
        )

    llm = AIModelManager.get_llm()

    context_text = "\n\n".join(chunks)

    prompt = (
        "You are a professional assistant. Provide a clear and concise summary of the following document.\n"
        "Focus on the key points, main ideas, and important conclusions.\n\n"
        f"Document: {doc.name}\n\n"
        f"Content:\n{context_text}\n\n"
        "Summary:"
    )

    try:
        response = await llm.ainvoke(prompt)
        summary_text = (
            response.content if hasattr(response, "content") else str(response)
        )
    except Exception as e:
        logger.exception("Groq LLM invocation failed during summarization")
        raise HTTPException(
            status_code=502, detail="AI provider error. Please try again later."
        )

    return SummaryResponseSchema(summary=summary_text, document_id=document_id)
