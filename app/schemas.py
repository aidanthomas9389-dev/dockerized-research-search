from pydantic import BaseModel
from datetime import date

class PaperResponse(BaseModel):
    id: int
    title: str
    abstract: str
    authors: str
    published: date

    class Config:
        from_attributes = True
