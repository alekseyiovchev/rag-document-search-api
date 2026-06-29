from openai import OpenAI

from app.core.config import get_settings


class LLMService:
    def __init__(self) -> None:
        settings = get_settings()

        self.client = OpenAI(
            base_url=settings.llm_base_url,
            api_key=settings.llm_api_key,
        )
        self.model = settings.llm_model

    def generate(self, question: str, context: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Answer only from the provided context. "
                        "If the answer is absent, say that the "
                        "provided documents do not contain the answer."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Context:\n{context}\n\n"
                        f"Question:\n{question}"
                    ),
                },
            ],
            temperature=0.1,
            max_tokens=400,
        )

        answer = response.choices[0].message.content or ""

        if not answer.strip():
            raise RuntimeError("LLM returned an empty response")

        return answer.strip()