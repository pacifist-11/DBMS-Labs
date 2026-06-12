import os
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure the current directory is in search path for python imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import engine, Base, postgres_fallback_test
from routes import catalog, admin

app = FastAPI(
    title="BookFlow Library API",
    description="FastAPI application structure using modular APIRouters separating Public Catalog and Librarian Admin operations.",
    version="1.0.0"
)

# Enable CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Connect/include APIRouters from different modules
app.include_router(catalog.router)
app.include_router(admin.router)

# Startup hook to initialize databases (PostgreSQL or SQLite fallback)
@app.on_event("startup")
async def startup_event():
    await postgres_fallback_test()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/")
def home():
    return {
        "status": "online",
        "project": "BookFlow Modular Library API",
        "documentation": "/docs",
        "public_catalog_prefix": "/books",
        "admin_prefix": "/admin/books"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
