import os
import sys
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi.testclient import TestClient

# Add gateway-service directory to sys.path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gateway-service"))

try:
    from main import app
except ImportError as e:
    print(f"Error: Could not import Gateway main app. Detail: {e}")
    sys.exit(1)

client = TestClient(app)

def test_root_route():
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["status"] == "online"

@patch("httpx.AsyncClient.get")
def test_get_user_profile_success(mock_get):
    # Mock successful response from Node.js
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "_id": "user123",
        "username": "charlie",
        "email": "charlie@example.com"
    }
    mock_get.return_value = mock_response

    res = client.get("/api/v1/users/user123")
    assert res.status_code == 200
    assert res.json()["username"] == "charlie"
    # Ensure it routed to default NODE_SERVICE_URL
    mock_get.assert_called_with("http://localhost:5001/users/user123", timeout=5.0)

@patch("httpx.AsyncClient.get")
def test_get_user_profile_not_found(mock_get):
    mock_response = MagicMock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response

    res = client.get("/api/v1/users/nonexistent")
    assert res.status_code == 404
    assert res.json()["detail"] == "User profile not found."

@patch("httpx.AsyncClient.get")
def test_get_user_profile_service_down(mock_get):
    # Simulate HTTP connection error
    mock_get.side_effect = Exception("Connection refused")

    res = client.get("/api/v1/users/user123")
    assert res.status_code == 503
    assert "User Service is currently unavailable." in res.json()["detail"]

@patch("httpx.AsyncClient.get")
def test_get_inventory_success(mock_get):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": 1,
        "bookId": 101,
        "quantity": 5
    }
    mock_get.return_value = mock_response

    res = client.get("/api/v1/inventory/101")
    assert res.status_code == 200
    assert res.json()["quantity"] == 5
    # Ensure it routed to default SPRING_SERVICE_URL
    mock_get.assert_called_with("http://localhost:8080/inventory/101", timeout=5.0)

@patch("httpx.AsyncClient.get")
def test_get_inventory_not_found(mock_get):
    mock_response = MagicMock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response

    res = client.get("/api/v1/inventory/999")
    assert res.status_code == 404
    assert res.json()["detail"] == "Book inventory not found."

@patch("httpx.AsyncClient.get")
def test_get_inventory_service_down(mock_get):
    # Simulate HTTP connection error
    mock_get.side_effect = Exception("Connection refused")

    res = client.get("/api/v1/inventory/101")
    assert res.status_code == 503
    assert "Spring Boot Inventory Service is currently unavailable." in res.json()["detail"]

if __name__ == "__main__":
    # Run tests with custom print messages
    print("================================================================")
    print("          STARTING LAB EXPERIMENT 9 GATEWAY ROUTING TESTS       ")
    print("================================================================")
    
    try:
        print("\n[Test 1] Testing Gateway root status...")
        test_root_route()
        print("-> SUCCESS")

        print("\n[Test 2] Testing User profile routing (Success)...")
        test_get_user_profile_success()
        print("-> SUCCESS")

        print("\n[Test 3] Testing User profile routing (404 Not Found)...")
        test_get_user_profile_not_found()
        print("-> SUCCESS")

        print("\n[Test 4] Testing User profile routing (503 Service Down)...")
        test_get_user_profile_service_down()
        print("-> SUCCESS")

        print("\n[Test 5] Testing Inventory routing (Success)...")
        test_get_inventory_success()
        print("-> SUCCESS")

        print("\n[Test 6] Testing Inventory routing (404 Not Found)...")
        test_get_inventory_not_found()
        print("-> SUCCESS")

        print("\n[Test 7] Testing Inventory routing (503 Centralized Errors)...")
        test_get_inventory_service_down()
        print("-> SUCCESS")

        print("\n================================================================")
        print("    ALL LAB 9 GATEWAY ROUTING TESTS PASSED SUCCESSFULLY! COMPLIANT.")
        print("================================================================")
        sys.exit(0)
    except AssertionError as e:
        print(f"\n[ERROR] Assertion failed during tests: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        sys.exit(1)
