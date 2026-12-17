"""Domain model representing an individual statutory section."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from src.models._validation import (
    require_non_empty_str,
    validate_optional_int,
    validate_optional_str,
)


@dataclass
class LegalSection:
    """Represents a single section extracted from a legal Act.

    References its parent LegalDocument via `document_id`.
    Example: Section 6 - Request for obtaining information.
    """

    section_id: str
    document_id: str
    section_number: str
    content: str
    language: str
    section_title: Optional[str] = None
    page_number: Optional[int] = None

    def __post_init__(self) -> None:
        self.section_id = require_non_empty_str(self.section_id, "section_id")
        self.document_id = require_non_empty_str(self.document_id, "document_id")
        self.section_number = require_non_empty_str(
            self.section_number, "section_number"
        )
        self.section_title = validate_optional_str(
            self.section_title, "section_title"
        )
        self.content = require_non_empty_str(self.content, "content")
        self.page_number = validate_optional_int(
            self.page_number, "page_number", min_value=1
        )
        self.language = require_non_empty_str(self.language, "language")

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a MongoDB-compatible dictionary."""
        return {
            "section_id": self.section_id,
            "document_id": self.document_id,
            "section_number": self.section_number,
            "section_title": self.section_title,
            "content": self.content,
            "page_number": self.page_number,
            "language": self.language,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> LegalSection:
        """Construct a LegalSection from a dictionary (e.g., MongoDB document)."""
        return cls(
            section_id=data["section_id"],
            document_id=data["document_id"],
            section_number=data["section_number"],
            section_title=data.get("section_title"),
            content=data["content"],
            page_number=data.get("page_number"),
            language=data["language"],
        )
