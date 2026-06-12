-- 1. Database Setup: Create a new database named bookflow_db.
CREATE DATABASE bookflow_db;
USE bookflow_db;

-- 2 & 3. Table Creation and Enforcing Rules
-- Books Table: Columns for book_id, title, isbn (unique), and published_year.
-- Constraints: PRIMARY KEY, NOT NULL for title, CHECK for published_year < 2027.
CREATE TABLE Books (    book_id INT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    isbn VARCHAR(20) UNIQUE,
    published_year INT,
    CHECK (published_year < 2027)
);

-- Members Table: Columns for member_id, full_name, and email (unique).
-- Constraints: PRIMARY KEY.
CREATE TABLE Members (
    member_id INT PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE
);

-- 4. Initial Seeding: Insert 3 books and 3 members into the system to verify the rules work.
INSERT INTO Books (book_id, title, isbn, published_year) VALUES
(1, 'Database System Concepts', '9780073523323', 2010),
(2, 'Clean Code', '9780132350884', 2008),
(3, 'The Pragmatic Programmer', '9780201616224', 1999);

INSERT INTO Members (member_id, full_name, email) VALUES
(101, 'John Doe', 'john.doe@example.com'),
(102, 'Jane Smith', 'jane.smith@example.com'),
(103, 'Alice Johnson', 'alice.j@example.com');
