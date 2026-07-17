from fastapi import (
    APIRouter,
    Depends,
)
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.node import DocumentNode

router = APIRouter(
    prefix="/search",
    tags=["Search"],
)
@router.get("/")
def search(
    q: str,
    db: Session = Depends(get_db),
):

    nodes = (
        db.query(DocumentNode)
        .filter(
            or_(
                DocumentNode.title.ilike(f"%{q}%"),
                DocumentNode.body.ilike(f"%{q}%"),
            )
        )
        .order_by(DocumentNode.order_index)
        .all()
    )

    return nodes
