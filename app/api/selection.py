from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.version import DocumentVersion
from app.models.node import DocumentNode
from app.services.selection import SelectionService

router = APIRouter(
    prefix="/selection",
    tags=["Selection"],
)
@router.post("/")
def create_selection(
    name: str,
    version_id: int,
    node_ids: list[int],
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
            detail="Version not found.",
        )

    nodes = (
        db.query(DocumentNode)
        .filter(DocumentNode.id.in_(node_ids))
        .all()
    )

    service = SelectionService(db)

    selection = service.create_selection(
        name=name,
        version=version,
    )

    service.add_nodes(
        selection,
        nodes,
    )

    db.commit()
    db.refresh(selection)

    return selection
@router.get("/{selection_id}")
def get_selection(
    selection_id: int,
    db: Session = Depends(get_db),
):

    service = SelectionService(db)

    selection = service.get_selection(selection_id)

    if selection is None:
        raise HTTPException(
            status_code=404,
            detail="Selection not found.",
        )

    return selection
@router.get("/")
def list_selections(
    db: Session = Depends(get_db),
):

    service = SelectionService(db)

    return service.list_selections()