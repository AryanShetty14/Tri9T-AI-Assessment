from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.generation import Generation
from app.services.generation import GenerationService
from app.services.selection import SelectionService

router = APIRouter(
    prefix="/generate",
    tags=["Generation"],
)
@router.post("/")
def generate_answer(
    selection_id: int,
    question: str,
    db: Session = Depends(get_db),
):

    selection_service = SelectionService(db)

    selection = selection_service.get_selection(
        selection_id
    )

    if selection is None:
        raise HTTPException(
            status_code=404,
            detail="Selection not found.",
        )

    generation_service = GenerationService(db)

    generation = generation_service.generate(
        selection,
        question,
    )

    return generation

@router.get("/{generation_id}")
def get_generation(
    generation_id: int,
    db: Session = Depends(get_db),
):

    generation = (
        db.query(Generation)
        .filter(
            Generation.id == generation_id
        )
        .first()
    )

    if generation is None:
        raise HTTPException(
            status_code=404,
            detail="Generation not found.",
        )

    return generation