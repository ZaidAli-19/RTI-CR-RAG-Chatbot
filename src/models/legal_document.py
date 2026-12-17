"""Domain model representing an original government document."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional

from src.models._validation import (
    parse_datetime,
    require_non_empty_str,
    validate_optional_int,
    validate_optional_str,
)


@dataclass
class LegalDocument:
    """Represents a source legal Act or public government guidance document.

    Example: Right to Information Act, 2005.
    """

    document_id: str
    title: str
    document_type: str
    source_url: str
    source_name: str
    download_date: datetime
    language: str
    act_year: Optional[int] = None
    document_date: Optional[datetime] = None
    reuse_permission: Optional[str] = None

    def __post_init__(self) -> None:
        self.document_id = require_non_empty_str(self.document_id, "document_id")
        self.title = require_non_empty_str(self.title, "title")
        self.document_type = require_non_empty_str(self.document_type, "document_type")
        self.source_url = require_non_empty_str(self.source_url, "source_url")
        self.source_name = require_non_empty_str(self.source_name, "source_name")
        self.language = require_non_empty_str(self.language, "language")
        self.act_year = validate_optional_int(
            self.act_year, "act_year", min_value=1800, max_value=2100
        )
        self.download_date = parse_datetime(
            self.download_date, "download_date", required=True
        )  # type: ignore[assignment]
        self.document_date = parse_datetime(
            self.document_date, "document_date", required=False
        )
        self.reuse_permission = validate_optional_str(
            self.reuse_permission, "reuse_permission"
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a MongoDB-compatible dictionary."""
        return {
            "document_id": self.document_id,
            "title": self.title,
            "document_type": self.document_type,
            "act_year": self.act_year,
            "source_url": self.source_url,
            "source_name": self.source_name,
            "download_date": self.download_date,
            "document_date": self.document_date,
            "reuse_permission": self.reuse_permission,
            "language": self.language,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> LegalDocument:
        """Construct a LegalDocument from a dictionary (e.g., MongoDB document)."""
        return cls(
            document_id=data["document_id"],
            title=data["title"],
            document_type=data["document_type"],
            act_year=data.get("act_year"),
            source_url=data["source_url"],
            source_name=data["source_name"],
            download_date=data["download_date"],
            document_date=data.get("document_date"),
            reuse_permission=data.get("reuse_permission"),
            language=data["language"],
        )
