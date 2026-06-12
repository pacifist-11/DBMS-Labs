from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db, Book
from schemas import BookResponse

router = APIRouter(
    prefix="/books",
    tags=["Catalog"]
)

@router.get("", response_model=List[BookResponse])
async def get_all_books(
    q: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Returns a list of all books in the library.
    Optional query parameter 'q' filters by title or isbn.
    """
    stmt = select(Book)
    if q:
        stmt = stmt.where(Book.title.ilike(f"%{q}%") | Book.isbn.ilike(f"%{q}%"))
    result = await db.execute(stmt)
    books = result.scalars().all()
    return books

@router.get("/{book_id}", response_model=BookResponse)
async def get_book_by_id(book_id: int, db: AsyncSession = Depends(get_db)):
    """
    Returns details of one specific book using its ID.
    """
    stmt = select(Book).where(Book.id == book_id)
    result = await db.execute(stmt)
    book = result.scalars().first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with ID {book_id} not found."
        )
    return book
