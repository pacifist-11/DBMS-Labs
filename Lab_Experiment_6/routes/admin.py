from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db, Book
from schemas import BookCreate, BookUpdate, BookResponse

router = APIRouter(
    prefix="/admin/books",
    tags=["Librarian Admin"]
)

@router.post("", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def add_book(book_in: BookCreate, db: AsyncSession = Depends(get_db)):
    """
    Adds a new book to the database catalog.
    Only allows unique ISBN strings.
    """
    stmt = select(Book).where(Book.isbn == book_in.isbn)
    result = await db.execute(stmt)
    if result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A book with this ISBN already exists."
        )
    
    db_book = Book(
        title=book_in.title,
        isbn=book_in.isbn,
        price=book_in.price,
        published_date=book_in.published_date
    )
    db.add(db_book)
    try:
        await db.commit()
        await db.refresh(db_book)
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error during insertion: {str(e)}"
        )
    return db_book

@router.put("/{book_id}", response_model=BookResponse)
async def update_book(
    book_id: int,
    book_in: BookUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Updates the details of a specific book by its ID.
    Supports partial updates.
    """
    stmt = select(Book).where(Book.id == book_id)
    result = await db.execute(stmt)
    db_book = result.scalars().first()
    if not db_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with ID {book_id} not found."
        )
    
    # Update only fields that are provided
    if book_in.title is not None:
        db_book.title = book_in.title
    if book_in.isbn is not None:
        # Check if the new ISBN belongs to another book
        isbn_stmt = select(Book).where((Book.isbn == book_in.isbn) & (Book.id != book_id))
        isbn_res = await db.execute(isbn_stmt)
        if isbn_res.scalars().first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="ISBN is already used by another book."
            )
        db_book.isbn = book_in.isbn
    if book_in.price is not None:
        db_book.price = book_in.price
    if book_in.published_date is not None:
        db_book.published_date = book_in.published_date
        
    try:
        await db.commit()
        await db.refresh(db_book)
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error during update: {str(e)}"
        )
    return db_book

@router.delete("/{book_id}", status_code=status.HTTP_200_OK)
async def delete_book(book_id: int, db: AsyncSession = Depends(get_db)):
    """
    Removes a book from the system catalog using its ID.
    """
    stmt = select(Book).where(Book.id == book_id)
    result = await db.execute(stmt)
    db_book = result.scalars().first()
    if not db_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with ID {book_id} not found."
        )
        
    await db.delete(db_book)
    try:
        await db.commit()
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error during deletion: {str(e)}"
        )
    return {
        "status": "success",
        "message": f"Book with ID {book_id} has been successfully deleted from the library catalog."
    }
