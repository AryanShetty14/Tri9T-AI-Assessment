"""
app/services/parser.py

Production PDF parser for the Tri9T AI Engineering Assignment.

Responsibilities
----------------
1. Read the PDF.
2. Extract text while preserving page order.
3. Detect headings.
4. Build an intermediate hierarchy.
5. Persist into SQLAlchemy models.
"""

from __future__ import annotations

import hashlib
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from turtle import heading, title
from typing import Dict, List, Optional

import pdfplumber
from pyparsing import line
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.version import DocumentVersion
from app.models.node import DocumentNode

logger = logging.getLogger(__name__)


# ---------------------------------------------------------
# Regular Expressions
# ---------------------------------------------------------

# Matches:
# 1 Heading
# 2.1 Heading
# 2.1.1 Heading
# 2.1.1.1 Heading

HEADING_PATTERN = re.compile(
    r"^\s*(?P<number>\d+(?:\.\d+)*\.?)\s+(?P<title>.+?)\s*$"
)


# ---------------------------------------------------------
# Intermediate Parser Model
# ---------------------------------------------------------

@dataclass
class ParsedNode:

    title: str

    heading_number: Optional[str]

    level: int

    body: str = ""

    page: int = 0

    order_index: int = 0

    parent: Optional["ParsedNode"] = None

    children: List["ParsedNode"] = field(default_factory=list)

    path: str = ""

    content_hash: str = ""

    tables: list = field(default_factory=list)

    lists: list = field(default_factory=list)
    
    metadata: dict = field(default_factory=dict)

    def add_child(self, child: "ParsedNode") -> None:
        child.parent = self
        self.children.append(child)


# ---------------------------------------------------------
# Parser Service
# ---------------------------------------------------------

class DocumentParser:

    def __init__(self, db: Session):

        self.db = db

        self.order_counter = 0

    # -----------------------------------------------------

    def parse_pdf(self, pdf_path: str | Path) -> List[ParsedNode]:

        """
        Reads the PDF and returns ParsedNode objects.

        No database operations occur here.
        """

        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            raise FileNotFoundError(pdf_path)

        logger.info("Parsing PDF %s", pdf_path)

        pages = self._extract_pages(pdf_path)

        return self._parse_pages(pages)

    # -----------------------------------------------------

    def _extract_pages(
        self,
        pdf_path: Path,
    ) -> list[dict]:

        """
        Returns

        [
            {
                "lines": [...],
                "tables": [...]
            },
            {
                "lines": [...],
                "tables": [...]
            }
        ]
        """

        output: list[dict] = []

        with pdfplumber.open(pdf_path) as pdf:

            for page in pdf.pages:
                text = page.extract_text() or ""

                lines = [
                    line.strip()
                    for line in text.splitlines()
                    if line.strip()
                ]
                tables = TableExtractor.extract(page)
                output.append({
                    "lines": lines,
                    "tables": tables,
                })


        logger.info(
            "Extracted %d pages",
            len(output),
        )

        return output

    # -----------------------------------------------------

    def _parse_pages(
        self,
        pages: list[dict],
    ) -> List[ParsedNode]:

        """
        Converts raw lines into ParsedNode objects.

        Parent-child relationships are NOT assigned yet.
        """

        nodes: List[ParsedNode] = []

        current: Optional[ParsedNode] = None

        for page_number, page in enumerate(
            pages,
            start=1,
        ):
            lines = page["lines"]
            tables = page["tables"]

            for line in lines:
                heading = self._match_heading(line)
                if heading:

                    number, title = heading

                    # Ignore numbered lists like:
                    # 1. Normal:
                    # 2. Elevated:
                    # 3. Hypertension Stage 1:

                    if current:
                        current.body = current.body.strip()
                        current.lists = ListExtractor.detect(
                            current.body
                        )
                        nodes.append(current)

                    current = ParsedNode(
                        title=title,
                        heading_number=number,
                        level=self._level(number),
                        page=page_number,
                        order_index=self.order_counter,
                    )

                    current.tables = tables

                    self.order_counter += 1

                else:

                    if current:
                            current.body += line + "\n"

        if current:
            current.body = current.body.strip()
            current.lists = ListExtractor.detect(
                current.body
            )
            nodes.append(current)

        logger.info(
            "Detected %d document sections",
            len(nodes),
        )
        logger.debug(
            "Finished parsing %d pages",
        len(pages),
        )

        return nodes

    # -----------------------------------------------------

    @staticmethod
    def _match_heading(
    line: str,
    ) -> Optional[tuple[str, str]]:

        line = line.strip()

        if not line:
            return None

        match = HEADING_PATTERN.match(line)

        if not match:
           return None

        number = match.group("number").strip()
        title = match.group("title").strip()

        if len(title) < 2:
           return None

        # Ignore numbered classification list items
        if re.match(
            r"^(Normal|Elevated|Hypertension|Hypertensive Crisis)\b",
            title,
            re.IGNORECASE,
        ):
            return None

        return number, title

    # -----------------------------------------------------

    @staticmethod
    def _level(
        heading: str,
    ) -> int:

        return heading.count(".") + 1

    # -----------------------------------------------------

    @staticmethod
    def compute_hash(
        title: str,
        body: str,
    ) -> str:

        normalized = "\n".join(
            [
                title.strip(),
                body.strip()
            ]
        )

        return hashlib.sha256(
            normalized.encode("utf-8")
        ).hexdigest()
        # -----------------------------------------------------
    # Public Ingestion API
    # -----------------------------------------------------

    def ingest(
        self,
        pdf_path: str | Path,
        document_title: str,
    ) -> DocumentVersion:
        """
        Parse a PDF and persist it as a new document version.
        """

        logger.info("Starting ingestion for '%s'", document_title)

        parsed_nodes = self.parse_pdf(pdf_path)
        print("=" * 50)
        print("PARSED NODES:", len(parsed_nodes))
        print("=" * 50)

        hierarchy = HierarchyBuilder().build(parsed_nodes)
        print("=" * 50)
        print("ROOT NODES:", len(hierarchy))
        print("=" * 50)

        ParserValidator().validate(hierarchy)

        try:

            document = self._get_or_create_document(
                document_title
            )

            version = self._create_version(document)

            self._persist_tree(
                roots=hierarchy,
                version=version,
            )

            self.db.commit()
            count = (
                self.db.query(DocumentNode)
                .filter(DocumentNode.version_id == version.id)
                .count()
            )
            print("=" * 50)
            print("VERSION ID:", version.id)
            print("SAVED NODES:", count)
            print("=" * 50)

            print("SAVED NODES:", count)

            self.db.refresh(version)

            logger.info(
                "Successfully ingested version %d",
                version.version_number,
            )

            return version

        except Exception:

            self.db.rollback()

            logger.exception(
                "Document ingestion failed."
            )

            raise
        # -----------------------------------------------------

    def _get_or_create_document(
        self,
        title: str,
    ) -> Document:

        document = (
            self.db.query(Document)
            .filter(Document.title == title)
            .first()
        )

        if document:
            return document

        document = Document(
            title=title,
        )

        self.db.add(document)
        self.db.flush()

        return document
        # -----------------------------------------------------

    def _create_version(
        self,
        document: Document,
    ) -> DocumentVersion:

        latest = (
            self.db.query(DocumentVersion)
            .filter(
                DocumentVersion.document_id == document.id
            )
            .order_by(
                DocumentVersion.version_number.desc()
            )
            .first()
        )

        version_number = 1

        if latest:
            version_number = latest.version_number + 1

        version = DocumentVersion(
            document_id=document.id,
            version_number=version_number,
        )

        self.db.add(version)
        self.db.flush()

        return version
        # -----------------------------------------------------

    def _persist_tree(
        self,
        roots: list[ParsedNode],
        version: DocumentVersion,
    ) -> None:

        for root in roots:

            self._save_node(
                node=root,
                version=version,
                parent=None,
            )
        # -----------------------------------------------------

    def _save_node(
        self,
        node: ParsedNode,
        version: DocumentVersion,
        parent: DocumentNode | None,
    ) -> None:

        db_node = DocumentNode(

            version_id=version.id,

            parent_id=parent.id if parent else None,

            title=node.title,

            heading_number=node.heading_number,

            level=node.level,

            path=node.path,

            body=node.body,

            content_hash=node.content_hash,

            order_index=node.order_index,
        )

        self.db.add(db_node)

        self.db.flush()

        for child in node.children:

            self._save_node(
                node=child,
                version=version,
                parent=db_node,
            )
# ==========================================================
# List Pattern
# ==========================================================

LIST_PATTERN = re.compile(
    r"^\s*(?:[-*•]|\d+\.)\s+"
)

class HierarchyBuilder:
    """
    Converts a flat sequence of ParsedNode objects into
    a proper tree while preserving document order.
    """

    def build(
        self,
        nodes: list[ParsedNode],
    ) -> list[ParsedNode]:

        roots: list[ParsedNode] = []

        stack: list[ParsedNode] = []

        for node in nodes:

            while stack and stack[-1].level >= node.level:
                stack.pop()

            if stack:
                stack[-1].add_child(node)
            else:
                roots.append(node)

            stack.append(node)

        self._populate_paths(roots)

        logger.debug(
            "Hierarchy built with %d root nodes",
            len(roots),
        )

        return roots

    def _populate_paths(
        self,
        roots: list[ParsedNode],
    ) -> None:

        def dfs(
            node: ParsedNode,
            parent_path: str,
        ) -> None:

            if parent_path:
                node.path = (
                    f"{parent_path}/{node.heading_number}"
                )
            else:
                node.path = (
                    node.heading_number
                    or node.title
                )

            node.content_hash = DocumentParser.compute_hash(
                node.title,
                node.body,
            )

            for child in node.children:
                dfs(child, node.path)

        for root in roots:
            dfs(root, "")
class ListExtractor:
    """
    Detects ordered and unordered lists
    inside a section body.
    """

    @staticmethod
    def detect(
        text: str,
    ) -> list[list[str]]:

        lines = text.splitlines()

        output: list[list[str]] = []

        current: list[str] = []

        for line in lines:

            if LIST_PATTERN.match(line):

                current.append(line)

            else:

                if current:
                    output.append(current)
                    current = []

        if current:
            output.append(current)

        return output
class TableExtractor:
    """
    Extracts tables using pdfplumber.
    """

    @staticmethod
    def extract(
        page,
    ) -> list[list[list[str]]]:

        tables = page.extract_tables()

        results: list[list[list[str]]] = []

        if not tables:
            return results

        for table in tables:

            cleaned = []

            for row in table:

                cleaned.append([
                    cell.strip() if cell else ""
                    for cell in row
                ])

            results.append(cleaned)

        return results
class ParserValidator:
    """
    Performs parser validation before
    persistence.
    """

    def validate(
        self,
        roots: list[ParsedNode],
    ) -> None:

        seen: set[str] = set()

        self._walk(
            roots,
            seen,
        )

    def _walk(
        self,
        nodes: list[ParsedNode],
        seen: set[str],
    ) -> None:

        for node in nodes:

            if node.path in seen:
                print("=" * 60)
                print("DUPLICATE PATH:", node.path)
                print("TITLE:", node.title)
                print("HEADING:", node.heading_number)
                print("=" * 60)
                raise ValueError(
                    f"Duplicate path: {node.path}"
                )

            seen.add(node.path)

            self._walk(
                node.children,
                seen,
            )