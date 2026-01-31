from sqlalchemy import Column, Integer, String, Date
from pgvector.sqlalchemy import Vector
from app.db.database import Base

class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    abstract = Column(String, nullable=False)
    authors = Column(String, nullable=False)
    published = Column(Date, nullable=False)

    # Vector embedding column
    embedding = Column(Vector(1536))

