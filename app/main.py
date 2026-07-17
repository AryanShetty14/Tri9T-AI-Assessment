from fastapi import FastAPI

from app.database.base import Base
from app.database.session import engine

# Import models so SQLAlchemy registers them
from app.models import *
from app.api.ingest import router as ingest_router
from app.api.generate import router as generate_router
from app.api.browse import router as browse_router
from app.api.selection import router as selection_router
from app.api.search import router as search_router
from app.api.retrieve import router as retrieve_router
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Tri9T AI Assignment",
    version="1.0.0"
)

app.include_router(ingest_router)
app.include_router(generate_router)
app.include_router(browse_router)
app.include_router(selection_router)
app.include_router(search_router)
app.include_router(retrieve_router)

@app.get("/")
def root():
    return {
        "status": "running",
        "message": "Tri9T AI Engineering Assignment Backend"
    }