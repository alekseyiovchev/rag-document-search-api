import uuid

from app.core.config import get_settings
from app.services.embeddings import EmbeddingService
from app.services.llm import LLMService
from app.services.vector_store import VectorStore


class RAGService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()
        self.llm_service = LLMService()

    def ask(
        self,
        question: str,
        document_id: uuid.UUID | None,
    ) -> dict:
        query_vector = self.embedding_service.embed(question)

        sources = self.vector_store.search(
            query_vector=query_vector,
            document_id=document_id,
            limit=self.settings.retrieval_limit,
            score_threshold=self.settings.score_threshold,
        )

        if not sources:
            return {
                "answer": (
                    "The provided documents do not contain "
                    "enough relevant information."
                ),
                "sources": [],
            }

        context_parts = [
            (
                f"[Source {index}]\n"
                f"Filename: {source['filename']}\n"
                f"Text: {source['text']}"
            )
            for index, source in enumerate(sources, start=1)
        ]

        context = "\n\n".join(context_parts)

        answer = self.llm_service.generate(
            question=question,
            context=context,
        )

        return {
            "answer": answer,
            "sources": sources,
        }