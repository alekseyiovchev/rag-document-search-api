from fastapi import FastAPI

from app.api.documents import router as documents_router
from app.api.questions import router as questions_router
from app.core.config import get_settings
from app.db import models
from app.db.session import Base, engine


settings = get_settings()

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
)

app.include_router(documents_router)
app.include_router(questions_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}