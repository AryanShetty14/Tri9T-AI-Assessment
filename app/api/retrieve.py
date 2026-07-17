from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.node import DocumentNode

router = APIRouter(
    prefix="/retrieve",
    tags=["Retrieve"],
)
@router.get("/{node_id}")
def retrieve_node(
    node_id: int,
    db: Session = Depends(get_db),
):

    node = (
        db.query(DocumentNode)
        .filter(DocumentNode.id == node_id)
        .first()
    )

    if node is None:
        raise HTTPException(
            status_code=404,
            detail="Node not found.",
        )

    return node