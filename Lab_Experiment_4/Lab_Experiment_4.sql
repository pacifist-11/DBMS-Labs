-- =========================================================================
-- Lab Experiment 4: The Intelligent Catalog (pgvector Semantic Search)
-- Course: Database Management Systems (DBS)
-- =========================================================================

-- Ensure we are using the correct database
-- Note: Replace this database name with your PostgreSQL database if different
\c bookflow_db;

-- =========================================================================
-- 1. Semantic Search Setup (Vector Column Creation)
-- Task: Enable the pgvector extension and add a VECTOR(3) column to the Books table.
-- =========================================================================

-- Enable the pgvector extension in PostgreSQL
CREATE EXTENSION IF NOT EXISTS vector;

-- Add a new column called 'embedding' of type VECTOR(3) to the existing 'Books' table
ALTER TABLE Books ADD COLUMN IF NOT EXISTS embedding VECTOR(3);

-- Verify that the column has been added to the table structure
\d Books;


-- =========================================================================
-- 2. Similarity Querying
-- Task: Manually insert mock vector embeddings representing book themes.
--       Query the top 3 closest books to a search vector provided by the instructor
--       using L2 distance (<->) or Cosine Similarity (<=>).
-- =========================================================================

-- A. Update existing books with mock vectors
-- Dimension meanings: [Sci-Fi/Space, Coding/Engineering, Mathematics/Theory]
UPDATE Books SET embedding = '[0.10, 0.85, 0.40]' WHERE book_id = 1; -- Database System Concepts
UPDATE Books SET embedding = '[0.05, 0.95, 0.20]' WHERE book_id = 2; -- Clean Code
UPDATE Books SET embedding = '[0.20, 0.90, 0.35]' WHERE book_id = 3; -- The Pragmatic Programmer

-- B. Insert new books to represent distinct space themes (Sci-Fi category)
INSERT INTO Books (book_id, title, isbn, published_year, embedding) VALUES
(5, 'The Martian', '9780553418026', 2014, '[0.95, 0.30, 0.10]'),
(6, 'Dune', '9780441172719', 1965, '[0.98, 0.10, 0.25]'),
(7, 'Project Hail Mary', '9780593135204', 2021, '[0.92, 0.35, 0.15]')
ON CONFLICT (book_id) DO NOTHING;

-- C. Search Vector Similarity Queries
-- Let us assume the instructor's search vector for "space theme / sci-fi" is: [0.90, 0.25, 0.15]

\echo '\n--- Similarity Query: Finding Top 3 Closest Books using L2 Distance (<->) ---'
-- L2 Distance (<->) measures straight-line distance. Lower L2 distance means higher similarity.
SELECT 
    book_id, 
    title, 
    isbn, 
    embedding,
    (embedding <-> '[0.90, 0.25, 0.15]') AS l2_distance
FROM Books
ORDER BY embedding <-> '[0.90, 0.25, 0.15]'
LIMIT 3;

\echo '\n--- Similarity Query: Finding Top 3 Closest Books using Cosine Similarity (<=>) ---'
-- Cosine Similarity measures vector angle. 1 - (embedding <=> search_vector) calculates cosine similarity.
-- Closer to 1.0 indicates a higher similarity.
SELECT 
    book_id, 
    title, 
    isbn, 
    embedding,
    (1 - (embedding <=> '[0.90, 0.25, 0.15]')) AS cosine_similarity
FROM Books
ORDER BY embedding <=> '[0.90, 0.25, 0.15]'
LIMIT 3;
