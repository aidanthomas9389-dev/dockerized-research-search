from pydantic import BaseModel, ConfigDict
from datetime import date


class PaperResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    abstract: str
    authors: str
    published: date


class RAGRequest(BaseModel):
    question: str
    k: int = 5


class RAGResponse(BaseModel):
    question: str
    answer: str
    sources: list[PaperResponse]
