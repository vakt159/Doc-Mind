import logging
import asyncio
from langchain_groq import ChatGroq
from fastembed import TextEmbedding
from src.core.config import settings

logger = logging.getLogger(__name__)


class AIModelManager:
    """Singleton to manage heavy model loading."""

    _embedding_model = None
    _llm_model = None
    _lock = asyncio.Lock()

    @classmethod
    async def get_embedding(cls):
        async with cls._lock:
            if cls._embedding_model is None:
                cls._embedding_model = TextEmbedding(model_name=settings.TEXT_EMBEDDING_MODEL)
            return cls._embedding_model

    @classmethod
    def get_llm(cls):
        if cls._llm_model is None:
            logger.info("Initializing LLM...")
            cls._llm_model = ChatGroq(
                api_key=settings.GROQ_API_KEY, model=settings.GROQ_MODEL
            )
        return cls._llm_model
