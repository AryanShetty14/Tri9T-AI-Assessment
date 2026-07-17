from sqlalchemy import (
    ForeignKey,
    Integer,
    String,
    Text,
)

from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.database.base import Base


class DocumentNode(Base):
    __tablename__ = "document_nodes"

    id: Mapped[int] = mapped_column(primary_key=True)

    version_id: Mapped[int] = mapped_column(
        ForeignKey("document_versions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("document_nodes.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    heading_number: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    level: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    path: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        index=True,
    )

    body: Mapped[str] = mapped_column(
        Text,
        default="",
    )

    content_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        index=True,
    )

    order_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    version = relationship(
        "DocumentVersion",
        back_populates="nodes",
    )

    parent = relationship(
        "DocumentNode",
        remote_side=[id],
        back_populates="children",
    )

    children = relationship(
        "DocumentNode",
        back_populates="parent",
        cascade="all, delete-orphan",
    )

    def __repr__(self):
        return f"<Node(path='{self.path}')>"