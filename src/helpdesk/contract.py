"""How our two halves connect. The chat page sends a Question, the search returns an Answer.
Tell each other before changing this file."""

from typing import Literal, Self
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, model_validator


class Question(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    # Country and groups come from the login, never from what the employee writes.
    country: Literal["EG", "SA", "AE", "JO"]
    groups: set[str] = set()  # Such as "finance". Decides which documents they may read.
    id: UUID = Field(default_factory=uuid4)  # Also used for the ticket, to avoid doubles


class Source(BaseModel):
    number: str  # Such as "VPN-691"
    title: str
    quote: str  # The exact words that support the answer


class Answer(BaseModel):
    text: str = ""
    sources: list[Source] = []
    # Empty when the AI answered. Otherwise a person takes over.
    needs_human: Literal["no_answer", "risky_topic", "suspicious"] | None = None

    @model_validator(mode="after")
    def text_needs_a_source(self) -> Self:
        if self.text and not self.sources:
            raise ValueError("Text shown to the employee needs a source")
        if not self.text and not self.needs_human:
            raise ValueError("Give an answer, or say why a person is needed")
        return self
