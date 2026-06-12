from datetime import date
from typing import Optional
from pydantic import BaseModel, Field

class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, examples=["Database System Concepts"])
    isbn: str = Field(..., description="ISBN must be a string", examples=["9780073523323"])
    price: float = Field(..., ge=0, description="Price must be a non-negative number", examples=[59.99])
    published_date: date = Field(..., examples=["2010-06-01"])

class BookCreate(BookBase):
    pass

class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    isbn: Optional[str] = Field(None, description="ISBN must be a string")
    price: Optional[float] = Field(None, ge=0, description="Price must be a non-negative number")
    published_date: Optional[date] = None

class BookResponse(BookBase):
    id: int

    class Config:
        from_attributes = True
