from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
)
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.services.document_parser import DocumentParser

router = APIRouter(
    prefix="/ingest",
    tags=["Ingestion"],
)


@router.post("/")
async def ingest_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported.",
        )

    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)

    pdf_path = upload_dir / file.filename

    with open(pdf_path, "wb") as buffer:
        buffer.write(await file.read())

    parser = DocumentParser(db)

    version = parser.ingest(
        pdf_path=pdf_path,
        document_title=file.filename,
    )

    return {
        "message": "Document ingested successfully.",
        "document_id": version.document_id,
        "version_id": version.id,
        "version": version.version_number,
    }