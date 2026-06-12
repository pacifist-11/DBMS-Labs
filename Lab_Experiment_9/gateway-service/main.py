import os
import logging
import httpx
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("PolyglotGateway")

app = FastAPI(
    title="BookFlow Polyglot Gateway",
    description="Stateless API Gateway routing requests to Node.js (Users) and Spring Boot (Inventory) services.",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs from environment variables with defaults
NODE_SERVICE_URL = os.getenv("NODE_SERVICE_URL", "http://localhost:5001")
SPRING_SERVICE_URL = os.getenv("SPRING_SERVICE_URL", "http://localhost:8080")

@app.get("/api/v1/users/{id}")
async def get_user_profile(id: str):
    """
    Routes user profile requests to the Node.js Microservice (Port 5001).
    """
    target_url = f"{NODE_SERVICE_URL}/users/{id}"
    logger.info(f"Gateway: Proxying GET /api/v1/users/{id} -> {target_url}")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(target_url, timeout=5.0)
        except Exception as e:
            logger.error(f"Gateway: Node.js service unreachable. Detail: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="User Service is currently unavailable."
            )
        
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User profile not found."
            )
        else:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"User Service returned error: {response.text}"
            )

@app.get("/api/v1/inventory/{id}")
async def get_book_inventory(id: int):
    """
    Routes book inventory check requests to the Spring Boot Microservice (Port 8080).
    Has centralized error handling to return clean "Service Unavailable" message if downstream is down.
    """
    target_url = f"{SPRING_SERVICE_URL}/inventory/{id}"
    logger.info(f"Gateway: Proxying GET /api/v1/inventory/{id} -> {target_url}")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(target_url, timeout=5.0)
        except Exception as e:
            # Centralized error handling: return a clean Service Unavailable message
            logger.error(f"Gateway: Spring Boot service unreachable. Detail: {e}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Spring Boot Inventory Service is currently unavailable."
            )
        
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 404:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book inventory not found."
            )
        else:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Inventory Service returned error: {response.text}"
            )

@app.get("/")
def home():
    return {
        "status": "online",
        "gateway": "BookFlow Polyglot Gateway",
        "endpoints": {
            "users": "/api/v1/users/{id}",
            "inventory": "/api/v1/inventory/{id}"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
