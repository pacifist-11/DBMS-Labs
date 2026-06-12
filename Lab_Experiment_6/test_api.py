import os
import sys
from fastapi.testclient import TestClient

# Use an isolated SQLite database for automated testing
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test_lab6_temp.sqlite"

# Set path context
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from main import app
except ImportError as e:
    print(f"Error importing modular main app: {e}")
    sys.exit(1)

client = TestClient(app)

def clean_files():
    for f in ["./test_lab6_temp.sqlite"]:
        if os.path.exists(f):
            try:
                os.remove(f)
            except Exception:
                pass

def run_tests():
    clean_files()
    print("================================================================")
    print("          STARTING LAB EXPERIMENT 6 VERIFICATION TESTS          ")
    print("================================================================")

    try:
        # Wrap everything in context manager to trigger startup database creation
        with TestClient(app) as test_client:
            
            # 1. Test entry endpoint
            print("\n[Test 1] Testing root entry point...")
            res = test_client.get("/")
            assert res.status_code == 200
            assert res.json()["status"] == "online"
            print("-> SUCCESS: Root endpoint online.")

            # 2. Test POST /admin/books (Add Book)
            print("\n[Test 2] Testing Add Book (POST /admin/books)...")
            res = test_client.post("/admin/books", json={
                "title": "Clean Code",
                "isbn": "9780132350884",
                "price": 42.50,
                "published_date": "2008-08-01"
            })
            assert res.status_code == 201, f"Expected 201, got {res.status_code}"
            book_data = res.json()
            assert book_data["title"] == "Clean Code"
            assert book_data["isbn"] == "9780132350884"
            assert book_data["price"] == 42.50
            book_id = book_data["id"]
            print(f"-> SUCCESS: Book added successfully with ID {book_id}.")

            # 3. Test Pydantic Validation (Negative Price)
            print("\n[Test 3] Testing Pydantic validation (Negative price check)...")
            res = test_client.post("/admin/books", json={
                "title": "Invalid Price",
                "isbn": "9781111111111",
                "price": -5.00,
                "published_date": "2026-01-01"
            })
            assert res.status_code == 422, f"Expected 422, got {res.status_code}"
            print("-> SUCCESS: Correctly rejected negative price.")

            # 4. Test GET /books (Catalog list)
            print("\n[Test 4] Testing GET /books (Public Catalog List)...")
            res = test_client.get("/books")
            assert res.status_code == 200
            books = res.json()
            assert len(books) >= 1
            assert any(b["id"] == book_id for b in books)
            print("-> SUCCESS: Books list returned correctly.")

            # 5. Test GET /books/{book_id} (Catalog details)
            print("\n[Test 5] Testing GET /books/{book_id} (Specific Book details)...")
            res = test_client.get(f"/books/{book_id}")
            assert res.status_code == 200
            assert res.json()["title"] == "Clean Code"
            print("-> SUCCESS: Correct book details returned.")

            # 6. Test PUT /admin/books/{book_id} (Update Book)
            print("\n[Test 6] Testing Update Book (PUT /admin/books/{book_id})...")
            res = test_client.put(f"/admin/books/{book_id}", json={
                "price": 49.99
            })
            assert res.status_code == 200
            assert res.json()["price"] == 49.99
            print("-> SUCCESS: Book price updated to 49.99.")

            # 7. Test PUT Pydantic Validation (Update with negative price)
            print("\n[Test 7] Testing Pydantic validation on Update (Negative price check)...")
            res = test_client.put(f"/admin/books/{book_id}", json={
                "price": -10.00
            })
            assert res.status_code == 422
            print("-> SUCCESS: Correctly rejected negative price update.")

            # 8. Test DELETE /admin/books/{book_id} (Delete Book)
            print("\n[Test 8] Testing Delete Book (DELETE /admin/books/{book_id})...")
            res = test_client.delete(f"/admin/books/{book_id}")
            assert res.status_code == 200
            assert res.json()["status"] == "success"
            print("-> SUCCESS: Book deleted successfully.")

            # 9. Test GET /books/{book_id} after deletion (returns 404)
            print("\n[Test 9] Testing GET /books/{book_id} after deletion (404 check)...")
            res = test_client.get(f"/books/{book_id}")
            assert res.status_code == 404
            print("-> SUCCESS: Book not found (404) returned as expected.")

        print("\n================================================================")
        print("    ALL LAB 6 MODULAR API TESTS PASSED SUCCESSFULLY! COMPLIANT. ")
        print("================================================================")

    except AssertionError as e:
        print(f"\n[ERROR] Test assertion failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error during test execution: {e}")
        sys.exit(1)
    finally:
        clean_files()

if __name__ == "__main__":
    run_tests()
