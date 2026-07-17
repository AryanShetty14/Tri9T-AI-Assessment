from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    String,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.database.base import Base


class Selection(Base):
    __tablename__ = "selections"

    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    version_id: Mapped[int] = mapped_column(
        ForeignKey("document_versions.id"),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )

    version = relationship(
        "DocumentVersion",
        back_populates="selections",
    )

    nodes = relationship(
        "SelectionNode",
        back_populates="selection",
        cascade="all, delete-orphan",
    )


class SelectionNode(Base):
    __tablename__ = "selection_nodes"

    selection_id: Mapped[int] = mapped_column(
        ForeignKey("selections.id"),
        primary_key=True,
    )

    node_id: Mapped[int] = mapped_column(
        ForeignKey("document_nodes.id"),
        primary_key=True,
    )

    selection = relationship(
        "Selection",
        back_populates="nodes",
    )

    node = relationship("DocumentNode")