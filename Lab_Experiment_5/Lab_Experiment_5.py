import os
import logging
from datetime import date, datetime
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, status
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import String, Float, Date, Integer, select, text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from passlib.context import CryptContext

# =========================================================================
# Setup Logging and Configuration
# =========================================================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("LabExperiment5")

app = FastAPI(
    title="Librarian Gatekeeper API",
    description="FastAPI application validating book data, managing async DB connection, and securing member registration.",
    version="1.0.0"
)

# Database credentials and configuration
# Default URL uses user's PostgreSQL database. Can be overridden via env variable 'DATABASE_URL'
# We use standard postgresql+asyncpg for SQLAlchemy 2.x async PostgreSQL support
DB_USER = os.getenv("DB_USERNAME", "postgres")
DB_PASS = os.getenv("DB_PASSWORD", "Itctc%4011") # URL encoded Itctc@11
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "bookflow_db")

DEFAULT_PG_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_PG_URL)
SQLITE_URL = "sqlite+aiosqlite:///./bookflow_db.sqlite"

# Establish Async Database Engine
engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# =========================================================================
# Database Models (SQLAlchemy 2.x style)
# =========================================================================
class Base(DeclarativeBase):
    pass

class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    isbn: Mapped[str] = mapped_column(String(13), unique=True, nullable=False, index=True)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    published_date: Mapped[date] = mapped_column(Date, nullable=False)

class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

# Dependency to fetch the async DB session
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

# Startup Event: Verify connection to PostgreSQL and create tables
# Resilient Fallback: If local PostgreSQL is not configured/accessible, falls back to SQLite
@app.on_event("startup")
async def startup():
    global engine, AsyncSessionLocal
    try:
        # Test connection
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        logger.info("Connected to PostgreSQL database successfully.")
    except Exception as e:
        logger.warning(
            f"PostgreSQL connection failed: {e}. "
            f"Falling back to local SQLite: {SQLITE_URL}"
        )
        engine = create_async_engine(SQLITE_URL, echo=True)
        AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    # Initialize/Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database schemas initialized.")

# =========================================================================
# 1. Schema Validation (Pydantic)
# =========================================================================
class BookSchema(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, examples=["Database System Concepts"])
    isbn: str = Field(..., min_length=13, max_length=13, examples=["9780073523323"])
    price: float = Field(..., gt=0, examples=[59.99])
    published_date: date = Field(..., examples=["2026-06-01"])

    # Ensure isbn contains only digits and is exactly 13 digits
    @field_validator("isbn")
    @classmethod
    def validate_isbn_format(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("ISBN must consist of digits only")
        return v

    # Ensure published_date is not in the future
    @field_validator("published_date")
    @classmethod
    def check_published_date(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("published_date cannot be set in the future")
        return v

class BookResponse(BookSchema):
    id: int

    class Config:
        from_attributes = True

# =========================================================================
# 2. Async CRUD Operations (POST /books) & Background Logging
# =========================================================================
def log_new_book(book_title: str):
    """
    Background Task function to log book addition events to a text file.
    Runs asynchronously after the response is sent to the user.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_file_path = "book_logs.txt"
    with open(log_file_path, "a") as log_file:
        log_file.write(f"[{timestamp}] Event - New Book Added: '{book_title}'\n")
    logger.info(f"Background task: Logged '{book_title}' event to {log_file_path}")

@app.post("/books", response_model=BookResponse, status_code=status.HTTP_201_CREATED, tags=["Books"])
async def create_book(
    book_in: BookSchema,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    # Check if a book with same ISBN already exists
    stmt = select(Book).where(Book.isbn == book_in.isbn)
    result = await db.execute(stmt)
    if result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A book with this ISBN is already registered in the system."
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
            detail=f"Database error while saving the book: {str(e)}"
        )

    # Queue the background task to run after response transmission
    background_tasks.add_task(log_new_book, db_book.title)

    return db_book

# =========================================================================
# 3. Advanced Search (GET /books/search)
# =========================================================================
@app.get("/books/search", response_model=List[BookResponse], tags=["Books"])
async def search_books(q: str, db: AsyncSession = Depends(get_db)):
    """
    Perform an async SQL query using text-based matching (case-insensitive partial matching)
    on title or isbn.
    """
    if not q or len(q.strip()) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search query parameter 'q' cannot be empty."
        )
    
    # Search by matching query against title or isbn using ILIKE / LIKE case-insensitive match
    stmt = select(Book).where(
        (Book.title.ilike(f"%{q}%")) | (Book.isbn.ilike(f"%{q}%"))
    )
    result = await db.execute(stmt)
    books = result.scalars().all()
    return books

# =========================================================================
# 4. Security & Auth Module
# =========================================================================
# Setup Password Hashing Context using passlib with bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# Registration Schemas
class MemberCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, examples=["alice_smith"])
    email: str = Field(..., min_length=5, max_length=100, examples=["alice@example.com"])
    password: str = Field(..., min_length=6, description="Password must be at least 6 characters long", examples=["secret123"])

class MemberResponse(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True

class LoginSchema(BaseModel):
    username: str = Field(..., examples=["alice_smith"])
    password: str = Field(..., examples=["secret123"])

@app.post("/register", response_model=MemberResponse, status_code=status.HTTP_201_CREATED, tags=["Auth"])
async def register_member(member_in: MemberCreate, db: AsyncSession = Depends(get_db)):
    """
    Registration endpoint that validates unique member names/emails,
    hashes the passwords securely with passlib + bcrypt, and registers them.
    """
    # Check duplicate username or email
    stmt = select(Member).where(
        (Member.username == member_in.username) | (Member.email == member_in.email)
    )
    result = await db.execute(stmt)
    if result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email is already registered."
        )

    # Hash password securely
    hashed_pwd = get_password_hash(member_in.password)
    
    db_member = Member(
        username=member_in.username,
        email=member_in.email,
        hashed_password=hashed_pwd
    )
    db.add(db_member)
    try:
        await db.commit()
        await db.refresh(db_member)
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error during registration: {str(e)}"
        )

    return db_member

@app.post("/login", tags=["Auth"])
async def login(credentials: LoginSchema, db: AsyncSession = Depends(get_db)):
    """
    Verification login endpoint validating username and password using hashed matching.
    """
    stmt = select(Member).where(Member.username == credentials.username)
    result = await db.execute(stmt)
    member = result.scalars().first()
    
    if not member or not verify_password(credentials.password, member.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password credentials."
        )
        
    return {
        "status": "success",
        "message": f"Welcome back, {member.username}! Login successful.",
        "user_id": member.id
    }

# =========================================================================
# Execution Entry Point (Uvicorn)
# =========================================================================
if __name__ == "__main__":
    import uvicorn
    # Start uvicorn server on localhost:8000
    uvicorn.run("Lab_Experiment_5:app", host="127.0.0.1", port=8000, reload=True)
