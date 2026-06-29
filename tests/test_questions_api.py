from fastapi.testclient import TestClient

from app.main import app
from app.services.rag import RAGService


client = TestClient(app)


def test_ask_returns_answer_and_sources(monkeypatch) -> None:
    def fake_ask(
        self,
        question: str,
        document_id,
    ) -> dict:
        return {
            "answer": "Customers can request a refund within 14 days.",
            "sources": [
                {
                    "document_id": "4dbe9a1d-5e1f-4a9e-af5b-1fe41d237926",
                    "filename": "refund_policy.txt",
                    "chunk_index": 0,
                    "score": 0.91,
                    "text": (
                        "Customers can request a full refund "
                        "within 14 days of purchase."
                    ),
                }
            ],
        }

    monkeypatch.setattr(RAGService, "ask", fake_ask)

    response = client.post(
        "/ask",
        json={
            "question": (
                "How many days does a customer have "
                "to request a refund?"
            ),
            "document_id": None,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answer"] == (
        "Customers can request a refund within 14 days."
    )
    assert len(data["sources"]) == 1
    assert data["sources"][0]["filename"] == "refund_policy.txt"
    assert data["sources"][0]["score"] == 0.91


def test_ask_returns_empty_sources_for_irrelevant_question(
    monkeypatch,
) -> None:
    def fake_ask(
        self,
        question: str,
        document_id,
    ) -> dict:
        return {
            "answer": (
                "The provided documents do not contain "
                "enough relevant information."
            ),
            "sources": [],
        }

    monkeypatch.setattr(RAGService, "ask", fake_ask)

    response = client.post(
        "/ask",
        json={
            "question": "Who is the CEO of the company?",
            "document_id": None,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["sources"] == []
    assert "do not contain" in data["answer"]


def test_ask_rejects_too_short_question() -> None:
    response = client.post(
        "/ask",
        json={
            "question": "Hi",
            "document_id": None,
        },
    )

    assert response.status_code == 422