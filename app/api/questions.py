from fastapi import APIRouter, HTTPException

from app.schemas.questions import QuestionRequest, QuestionResponse
from app.services.rag import RAGService


router = APIRouter(tags=["questions"])


@router.post("/ask", response_model=QuestionResponse)
def ask_question(
    request: QuestionRequest,
) -> QuestionResponse:
    try:
        result = RAGService().ask(
            question=request.question,
            document_id=request.document_id,
        )

        return QuestionResponse(**result)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Question processing failed: {exc}",
        ) from exc