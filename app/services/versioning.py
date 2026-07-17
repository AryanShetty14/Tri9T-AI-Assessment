"""
Version comparison service.

Responsibilities
----------------
1. Compare two document versions.
2. Match logical sections.
3. Detect added, removed and modified sections.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

from sqlalchemy.orm import Session

from app.models.node import DocumentNode
from app.models.version import DocumentVersion
@dataclass
class NodeDiff:

    path: str

    status: str

    old_hash: str | None = None

    new_hash: str | None = None

    old_node: DocumentNode | None = None

    new_node: DocumentNode | None = None
class VersioningService:

    def __init__(self, db: Session):

        self.db = db

    def _load_nodes(
        self,
        version: DocumentVersion,
    ) -> Dict[str, DocumentNode]:

        nodes = (
            self.db.query(DocumentNode)
            .filter(
                DocumentNode.version_id == version.id
            )
            .all()
        )

        return {
            node.path: node
            for node in nodes
        }

    def compare(
        self,
        old_version: DocumentVersion,
        new_version: DocumentVersion,
    ) -> list[NodeDiff]:

        old_nodes = self._load_nodes(old_version)

        new_nodes = self._load_nodes(new_version)

        diffs = []

        paths = sorted(
            set(old_nodes.keys()) |
            set(new_nodes.keys())
        )

        for path in paths:

            old = old_nodes.get(path)

            new = new_nodes.get(path)

            if old is None:

                diffs.append(
                    NodeDiff(
                        path=path,
                        status="added",
                        new_hash=new.content_hash,
                        new_node=new,
                    )
                )

                continue

            if new is None:

                diffs.append(
                    NodeDiff(
                        path=path,
                        status="removed",
                        old_hash=old.content_hash,
                        old_node=old,
                    )
                )

                continue

            if old.content_hash != new.content_hash:

                diffs.append(
                    NodeDiff(
                        path=path,
                        status="modified",
                        old_hash=old.content_hash,
                        new_hash=new.content_hash,
                        old_node=old,
                        new_node=new,
                    )
                )

        return diffs