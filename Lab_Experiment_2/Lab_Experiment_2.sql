-- =========================================================================
-- Lab Experiment 2: The Librarian's Dashboard
-- Course: Database Management Systems (DBS)
-- =========================================================================

-- Ensure we are using the correct database setup from Lab Experiment 1
USE bookflow_db;

-- =========================================================================
-- 1. The Catalog Search (JOINs)
-- Task: Create a third table called Loans that connects member_id to book_id.
--       Write a query to show the Member Name and the Book Title they have
--       currently borrowed.
-- =========================================================================

-- Drop the table if it already exists to allow clean re-runs of the script
DROP TABLE IF EXISTS Loans;

-- Create the Loans junction table with foreign keys referencing Books and Members
CREATE TABLE Loans (
    loan_id INT PRIMARY KEY,
    member_id INT,
    book_id INT,
    loan_date DATE NOT NULL,
    return_date DATE,
    FOREIGN KEY (member_id) REFERENCES Members(member_id),
    FOREIGN KEY (book_id) REFERENCES Books(book_id)
);

-- Insert sample records into Loans to demonstrate and test the query
-- John Doe (member_id: 101) borrowed 'Database System Concepts' (book_id: 1) on 2026-06-01, return_date is NULL (currently borrowed)
-- Jane Smith (member_id: 102) borrowed 'Clean Code' (book_id: 2) on 2026-06-05, return_date is NULL (currently borrowed)
-- Alice Johnson (member_id: 103) borrowed 'The Pragmatic Programmer' (book_id: 3) on 2026-05-10, returned it on 2026-05-24 (not currently borrowed)
INSERT INTO Loans (loan_id, member_id, book_id, loan_date, return_date) VALUES
(1, 101, 1, '2026-06-01', NULL),
(2, 102, 2, '2026-06-05', NULL),
(3, 103, 3, '2026-05-10', '2026-05-24');

-- Query to retrieve the Member Name and Book Title they have currently borrowed.
-- The condition 'return_date IS NULL' guarantees we only show currently active loans.
SELECT 
    m.full_name AS "Member Name", 
    b.title AS "Book Title"
FROM Loans l
INNER JOIN Members m ON l.member_id = m.member_id
INNER JOIN Books b ON l.book_id = b.book_id
WHERE l.return_date IS NULL;


-- =========================================================================
-- 2. Collection Stats (Aggregations)
-- Task: Write a query to find the total number of books published in each year.
-- Hint: Use COUNT(book_id) and GROUP BY published_year.
-- =========================================================================

SELECT 
    published_year, 
    COUNT(book_id) AS total_books
FROM Books
GROUP BY published_year
ORDER BY published_year DESC;


-- =========================================================================
-- 3. The Donation Transaction (ACID)
-- Task: Use a Transaction (BEGIN...COMMIT) to add a new book to the Books 
--       table and simultaneously log the entry in a Donation_History table.
-- =========================================================================

-- Drop Donation_History table if it exists to allow clean re-runs
DROP TABLE IF EXISTS Donation_History;

-- Create Donation_History table to log book donations
CREATE TABLE Donation_History (
    donation_id INT PRIMARY KEY,
    book_id INT,
    donation_date DATE NOT NULL,
    donor_name VARCHAR(255),
    FOREIGN KEY (book_id) REFERENCES Books(book_id)
);

-- Start the transaction to guarantee atomicity (all or nothing)
-- Note: 'START TRANSACTION' is standard for MySQL. (Use 'BEGIN' or 'BEGIN TRANSACTION' on other SQL systems)
START TRANSACTION;

-- Step A: Insert the donated book into the Books table
INSERT INTO Books (book_id, title, isbn, published_year) 
VALUES (4, 'Introduction to Algorithms', '9780262033848', 2009);

-- Step B: Log the donation in Donation_History using the same book_id
INSERT INTO Donation_History (donation_id, book_id, donation_date, donor_name) 
VALUES (1, 4, '2026-06-12', 'Generous Donor');

-- Commit the transaction to save both inserts permanently
COMMIT;


-- =========================================================================
-- 4. Search Speed (Indexing)
-- Task: Create an Index on the isbn column. Explain why searching by ISBN 
--       is now faster for the librarian than searching by Title.
-- =========================================================================

-- Create the Index on the isbn column
CREATE INDEX idx_books_isbn ON Books(isbn);

/*
================================================================================
EXPLANATION: Why searching by ISBN is now faster than searching by Title:
================================================================================

1. B-Tree Data Structure:
   Creating an index on the 'isbn' column constructs a B-Tree search structure 
   in the database. Instead of checking every record one-by-one from top to bottom,
   the database can perform binary-search style lookups, which reduces the search 
   complexity from linear time O(N) to logarithmic time O(log N).

2. Avoiding Full Table Scans:
   - When searching by 'Title' (which is not indexed), the database engine must 
     perform a Full Table Scan. It reads every row in the 'Books' table to find 
     a match. This is slow and becomes slower as the table size increases.
   - When searching by 'ISBN' (which is now indexed), the database instantly 
     traverses the B-Tree index structure to locate the exact record block address 
     and retrieves it directly.

3. Faster Comparisons on Unique Keys:
   An ISBN is a structured, unique, and relatively short alphanumeric string, 
   ideal for direct exact-match equality lookups. Book titles can be long strings 
   with varying character sizes and patterns, which are computationally more 
   expensive to compare.

4. Drastic Reduction in Disk I/O:
   Disk operations are the primary performance bottleneck in databases. A Full 
   Table Scan requires loading all books from disk storage into memory. The 
   index lookup only reads a few database pages of the B-Tree index and then 
   fetches the target book record, minimizing disk I/O and saving system resources.
*/
