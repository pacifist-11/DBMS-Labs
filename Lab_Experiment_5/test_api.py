import os
import sys
from datetime import date, timedelta
from fastapi.testclient import TestClient

# Configure environment database URL to SQLite for testing
# This avoids touching/modifying the production/local PostgreSQL database and keeps tests self-contained
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test_temp.sqlite"

try:
    from Lab_Experiment_5 import app
except ImportError as e:
    print(f"Error: Could not import Lab_Experiment_5. Make sure the file exists in the same directory. Detail: {e}")
    sys.exit(1)

client = TestClient(app)

def clean_files():
    """Removes databases and logs generated during test execution."""
    for f in ["./test_temp.sqlite", "book_logs.txt"]:
        if os.path.exists(f):
            try:
                os.remove(f)
            except Exception:
                pass

def run_tests():
    clean_files()
    print("================================================================")
    print("          STARTING LAB EXPERIMENT 5 VERIFICATION TESTS          ")
    print("================================================================")
    
    try:
        # Wrap in 'with' statement to trigger FastAPI startup and shutdown event handlers
        with TestClient(app) as client:
            # 1. Test Valid Book creation
            print("\n[Test 1] Testing Valid Book creation (POST /books)...")
            res = client.post("/books", json={
                "title": "Database Systems",
                "isbn": "9781234567890",
                "price": 89.99,
                "published_date": "2026-05-10"
            })
            assert res.status_code == 201, f"Expected 201, got {res.status_code}"
            data = res.json()
            assert data["title"] == "Database Systems"
            assert data["isbn"] == "9781234567890"
            assert data["price"] == 89.99
            print("-> SUCCESS: Valid book created.")

            # 2. Test Invalid ISBN length
            print("\n[Test 2] Testing Pydantic validation (Short ISBN)...")
            res = client.post("/books", json={
                "title": "Invalid Book",
                "isbn": "123",
                "price": 89.99,
                "published_date": "2026-05-10"
            })
            assert res.status_code == 422, f"Expected 422 validation error, got {res.status_code}"
            print("-> SUCCESS: Correctly rejected short ISBN.")

            # 3. Test Invalid Price (negative)
            print("\n[Test 3] Testing Pydantic validation (Negative price)...")
            res = client.post("/books", json={
                "title": "Invalid Price",
                "isbn": "9781111111111",
                "price": -10.0,
                "published_date": "2026-05-10"
            })
            assert res.status_code == 422, f"Expected 422 validation error, got {res.status_code}"
            print("-> SUCCESS: Correctly rejected negative price.")

            # 4. Test Future Published Date
            print("\n[Test 4] Testing Pydantic validation (Future date)...")
            future_date = (date.today() + timedelta(days=10)).strftime("%Y-%m-%d")
            res = client.post("/books", json={
                "title": "Future Book",
                "isbn": "9782222222222",
                "price": 50.0,
                "published_date": future_date
            })
            assert res.status_code == 422, f"Expected 422 validation error, got {res.status_code}"
            print("-> SUCCESS: Correctly rejected future date.")

            # 5. Test Advanced Search
            print("\n[Test 5] Testing Advanced Search endpoint (GET /books/search)...")
            # Create another book first to ensure search matches
            client.post("/books", json={
                "title": "Advanced Python Programming",
                "isbn": "9780000000000",
                "price": 45.0,
                "published_date": "2025-10-10"
            })
            
            # Search query matching "Python"
            res = client.get("/books/search?q=Python")
            assert res.status_code == 200
            results = res.json()
            assert len(results) >= 1
            assert results[0]["title"] == "Advanced Python Programming"
            print("-> SUCCESS: Search returned matching books.")

            # 6. Test Registration
            print("\n[Test 6] Testing Security Registration & Password Hashing (POST /register)...")
            res = client.post("/register", json={
                "username": "john_doe",
                "email": "john@example.com",
                "password": "supersecurepassword"
            })
            assert res.status_code == 201
            assert res.json()["username"] == "john_doe"
            print("-> SUCCESS: Member registered successfully.")

            # 7. Test Login Verification
            print("\n[Test 7] Testing Login Authentication & Password Matching (POST /login)...")
            # Try with correct password
            res = client.post("/login", json={
                "username": "john_doe",
                "password": "supersecurepassword"
            })
            assert res.status_code == 200
            assert res.json()["status"] == "success"
            
            # Try with wrong password
            res = client.post("/login", json={
                "username": "john_doe",
                "password": "wrongpassword"
            })
            assert res.status_code == 401
            print("-> SUCCESS: Login authenticated credentials correctly.")

            # 8. Test Background Task logging
            print("\n[Test 8] Testing Background Task logging to file...")
            assert os.path.exists("book_logs.txt"), "Background log file 'book_logs.txt' does not exist."
            with open("book_logs.txt", "r") as f:
                logs = f.read()
            assert "Database Systems" in logs, "Logs do not contain 'Database Systems'."
            assert "Advanced Python Programming" in logs, "Logs do not contain 'Advanced Python Programming'."
            print("-> SUCCESS: Background task logged occurrences correctly to book_logs.txt.")

        print("\n================================================================")
        print("       ALL TESTS PASSED SUCCESSFULLY! API IS FULLY COMPLIANT.   ")
        print("================================================================")
        
    except AssertionError as e:
        print(f"\n[ERROR] Test assertion failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error during tests: {e}")
        sys.exit(1)
    finally:
        clean_files()

if __name__ == "__main__":
    run_tests()
