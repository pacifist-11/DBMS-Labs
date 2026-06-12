// =========================================================================
// Lab Experiment 3: Flexible Data & The Aggregation Pipeline
// Course: Database Management Systems (DBS)
// =========================================================================

// Switch to the target library database
use bookflow_db;

// =========================================================================
// 1. Document Modeling
// Task: Create a collection named book_metadata. Insert documents that include
//       Embedded Patterns (reviews array inside book) and Referenced Patterns 
//       (linking review to member_id from SQL database).
// =========================================================================

// Drop the collection if it exists to allow clean re-runs of the script
db.book_metadata.drop();

// Insert sample polymorphic documents (embedded reviews, referenced user IDs, polymorphic specs)
db.book_metadata.insertMany([
  {
    title: "Database System Concepts",
    published_year: 2021,
    format: "Digital - EPUB",
    technical_specs: {
      file_size_mb: 24.5,
      has_drm: true,
      encoding: "UTF-8"
    },
    reviews: [
      {
        reviewer_name: "Alice Johnson",
        rating: 5,
        comments: "Comprehensive and modern database concepts guide. Highly recommended.",
        member_id: 103 // Referenced Pattern: links to member_id in the SQL database
      },
      {
        reviewer_name: "John Doe",
        rating: 4.2,
        comments: "Excellent explanations, but could use more SQL exercises.",
        member_id: 101 // Referenced Pattern
      }
    ]
  },
  {
    title: "Clean Code",
    published_year: 2008,
    format: "Physical - Paperback",
    technical_specs: {
      dimensions: "7.3 x 0.9 x 9.1 inches",
      weight_grams: 680,
      pages: 464,
      publisher: "Prentice Hall"
    },
    reviews: [
      {
        reviewer_name: "Jane Smith",
        rating: 5,
        comments: "A software development masterpiece. Must-read for every developer.",
        member_id: 102 // Referenced Pattern
      }
    ]
  },
  {
    title: "Introduction to Algorithms",
    published_year: 2022,
    format: "Digital - PDF",
    technical_specs: {
      file_size_mb: 45.2,
      has_bookmarking: true,
      version: "4th Edition"
    },
    reviews: [
      {
        reviewer_name: "Charlie Brown",
        rating: 4.8,
        comments: "The gold standard for algorithms. In-depth mathematical analysis.",
        member_id: 104 // Referenced Pattern
      },
      {
        reviewer_name: "Emma Watson",
        rating: 3.5,
        comments: "Great reference book, but way too dense for coding interview prep.",
        member_id: 105 // Referenced Pattern
      }
    ]
  },
  {
    title: "The Pragmatic Programmer",
    published_year: 2019,
    format: "Physical - Hardcover",
    technical_specs: {
      dimensions: "6.1 x 1.1 x 9.0 inches",
      weight_grams: 590,
      pages: 352
    },
    reviews: [
      {
        reviewer_name: "David Miller",
        rating: 4.9,
        comments: "Practical tips that are timeless. Changed my career trajectory.",
        member_id: 106 // Referenced Pattern
      }
    ]
  }
]);

print("Document Modeling: Sample book metadata loaded successfully.");


// =========================================================================
// 2. Advanced Querying
// Task: 
// - Write a query using Comparison Operators (e.g. $gt, $in) to find books 
//   with a rating greater than 4.
// - Use a Regex query to find books where the "format" includes the word "Digital."
// =========================================================================

print("\n--- Advanced Query 2a: Find books with a rating greater than 4 ($gt) ---");
// Query using comparison operator $gt inside the embedded reviews array
db.book_metadata.find(
  { "reviews.rating": { $gt: 4.0 } },
  { title: 1, "reviews.reviewer_name": 1, "reviews.rating": 1, _id: 0 }
).pretty();

print("\n--- Advanced Query 2b: Find books published in specific formats using $in ---");
// Query using comparison operator $in to match specific formats
db.book_metadata.find(
  { format: { $in: ["Digital - PDF", "Digital - EPUB"] } },
  { title: 1, format: 1, _id: 0 }
).pretty();

print("\n--- Advanced Query 2c: Regex query matching 'Digital' in the 'format' field ---");
// Query using regular expression (case-insensitive option 'i')
db.book_metadata.find(
  { format: { $regex: /Digital/i } },
  { title: 1, format: 1, _id: 0 }
).pretty();


// =========================================================================
// 3. The Aggregation Pipeline
// Task: Build a pipeline to:
//       1. $match books published after 2020.
//       2. $unwind the reviews array.
//       3. $group by book title and calculate the average rating.
// =========================================================================

print("\n--- Aggregation Pipeline: Top Rated Books published after 2020 ---");
db.book_metadata.aggregate([
  // Stage 1: Filter books published after 2020
  {
    $match: {
      published_year: { $gt: 2020 }
    }
  },
  // Stage 2: Unwind the reviews array to treat each review as a separate item
  {
    $unwind: "$reviews"
  },
  // Stage 3: Group by book title and calculate the average rating
  {
    $group: {
      _id: "$title",
      average_rating: { $avg: "$reviews.rating" },
      total_reviews: { $sum: 1 }
    }
  },
  // Stage 4: Sort descending by average rating
  {
    $sort: {
      average_rating: -1
    }
  }
]).pretty();


// =========================================================================
// 4. Indexing for Speed
// Task:
// - Create a Text Index on the "comments" field within the reviews to allow 
//   fast keyword searching across all reader feedback.
// - Use .explain() to verify if your query is using the index or doing a 
//   collection scan.
// =========================================================================

// Create the Text Index on the reviews.comments path
db.book_metadata.createIndex({ "reviews.comments": "text" });
print("\nIndexing: Text Index on 'reviews.comments' created successfully.");

print("\n--- Text Search Query: Finding comments containing the word 'masterpiece' ---");
db.book_metadata.find(
  { $text: { $search: "masterpiece" } },
  { title: 1, "reviews.reviewer_name": 1, "reviews.comments": 1, _id: 0 }
).pretty();

print("\n--- Index Verification: Running .explain() on Text Search ---");
// Running .explain("queryPlanner") to verify index usage (IXSCAN vs COLLSCAN)
db.book_metadata.find({ $text: { $search: "masterpiece" } }).explain("queryPlanner");

/*
================================================================================
EXPLAIN ANALYSIS: Index Usage vs. Collection Scan
================================================================================

1. Verification in Explain Output:
   In the returned JSON from the .explain("queryPlanner") call above, inspect 
   the 'queryPlanner.winningPlan' field:
   - Search for the "stage" value. It will show "TEXT_MATCH" / "IXSCAN" (Index Scan) 
     using the index named "reviews.comments_text" instead of "COLLSCAN" (Collection Scan).
   - This proves the query instantly jumps to the index index-key rather than loading 
     and scanning every single document in the collection.

2. Benefits of Text Index:
   - Without the text index: Finding keywords inside comments requires scanning all 
     books (O(N) time), tokenizing string comments on the fly, and matching substrings, 
     which is extremely slow for large collections.
   - With the text index: MongoDB pre-tokenizes, stems, and indexes words, enabling 
     logarithmic O(log N) search lookups.
*/
