from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.node import DocumentNode
from app.models.version import DocumentVersion

router = APIRouter(
    prefix="/browse",
    tags=["Browse"],
)
@router.get("/{version_id}")
def browse_document(
    version_id: int,
    db: Session = Depends(get_db),
):

    version = (
        db.query(DocumentVersion)
        .filter(DocumentVersion.id == version_id)
        .first()
    )

    if version is None:
        raise HTTPException(
            status_code=404,
            detail="Document version not found.",
        )

    nodes = (
        db.query(DocumentNode)
        .filter(
            DocumentNode.version_id == version_id
        )
        .order_by(DocumentNode.order_index)
        .all()
    )

    return {
        "version_id": version.id,
        "version": version.version_number,
        "nodes": nodes,
    }
@router.get("/")
def list_versions(
    db: Session = Depends(get_db),
):

    return db.query(DocumentVersion).all()