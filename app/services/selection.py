"""
Selection management service.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.selection import Selection
from app.models.selection import Selection,SelectionNode
from app.models.node import DocumentNode
from app.models.version import DocumentVersion
class SelectionService:

    def __init__(
        self,
        db: Session,
    ):
        self.db = db
    def create_selection(
        self,
        name: str,
        version: DocumentVersion,
    ) -> Selection:

        selection = Selection(
            name=name,
            version_id=version.id,
        )

        self.db.add(selection)
        self.db.flush()

        return selection
    def add_nodes(
        self,
        selection: Selection,
        nodes: list[DocumentNode],
    ) -> None:

        for node in nodes:

            self.db.add(
                SelectionNode(
                    selection_id=selection.id,
                    node_id=node.id,
                )
            )

        self.db.flush()
    def get_selection(
        self,
        selection_id: int,
    ) -> Selection | None:

        return (
            self.db.query(Selection)
            .filter(
                Selection.id == selection_id
            )
            .first()
        )
    def list_selections(
        self,
    ) -> list[Selection]:

        return (
            self.db.query(Selection)
            .order_by(
                Selection.created_at.desc()
            )
            .all()
        )