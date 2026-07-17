from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Text,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.database.base import Base


class Generation(Base):
    __tablename__ = "generations"

    id: Mapped[int] = mapped_column(primary_key=True)

    selection_id: Mapped[int] = mapped_column(
        ForeignKey("selections.id"),
        nullable=False,
    )

    prompt: Mapped[str] = mapped_column(Text)

    response: Mapped[str] = mapped_column(Text)

    is_stale: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
    )

    selection = relationship("Selection")

    nodes = relationship(
        "GenerationNode",
        cascade="all, delete-orphan",
    )


class GenerationNode(Base):
    __tablename__ = "generation_nodes"

    generation_id: Mapped[int] = mapped_column(
        ForeignKey("generations.id"),
        primary_key=True,
    )

    node_id: Mapped[int] = mapped_column(
        ForeignKey("document_nodes.id"),
        primary_key=True,
    )

    node_hash: Mapped[str] = mapped_column(Text)

    node = relationship("DocumentNode")