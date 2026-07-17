"""
LLM generation service.
"""

from __future__ import annotations

from google import genai
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.generation import (
    Generation,
    GenerationNode,
)
from app.models.selection import Selection

class GenerationService:

    def __init__(
        self,
        db: Session,
    ):

        self.db = db

        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )
    def _build_prompt(
        self,
        selection: Selection,
        question: str,
    ) -> str:

        context = []

        for link in selection.nodes:

            node = link.node

            context.append(
                f"{node.title}\n{node.body}"
            )

        return (
            "Answer the question using only the provided documentation.\n\n"
            + "\n\n".join(context)
            + "\n\nQuestion:\n"
            + question
        )
    def generate(
        self,
        selection: Selection,
        question: str,
    ) -> Generation:

        prompt = self._build_prompt(
            selection,
            question,
        )

        try:
            print("Using model:", settings.gemini_model)
            response = self.client.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
            )

        except Exception as e:
            raise RuntimeError(f"Generation failed: {e}")

        generation = Generation(
            selection_id=selection.id,
            prompt=question,
            response=response.text,
            is_stale=False,
        )

        self.db.add(generation)
        self.db.flush()

        for link in selection.nodes:

            node = link.node

            self.db.add(
                GenerationNode(
                    generation_id=generation.id,
                    node_id=node.id,
                    node_hash=node.content_hash,
                )
            )

        self.db.flush()
        self.db.commit()
        self.db.refresh(generation)

        return generation