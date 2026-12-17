"""MongoDB Atlas client and collection helpers."""

from __future__ import annotations

from importlib import import_module
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from src.database.mongodb_client import (
        COLLECTION_DOCUMENT_CHUNKS,
        COLLECTION_LEGAL_DOCUMENTS,
        COLLECTION_LEGAL_SECTIONS,
        VECTOR_EMBEDDING_FIELD,
        MongoDBConnectionError,
        close_mongo_client,
        get_collection,
        get_database,
        get_document_chunks_collection,
        get_legal_documents_collection,
        get_legal_sections_collection,
        get_mongo_client,
        verify_connection,
    )

__all__ = [
    "COLLECTION_LEGAL_DOCUMENTS",
    "COLLECTION_LEGAL_SECTIONS",
    "COLLECTION_DOCUMENT_CHUNKS",
    "VECTOR_EMBEDDING_FIELD",
    "MongoDBConnectionError",
    "get_mongo_client",
    "close_mongo_client",
    "get_database",
    "get_collection",
    "get_legal_documents_collection",
    "get_legal_sections_collection",
    "get_document_chunks_collection",
    "verify_connection",
]


def __getattr__(name: str) -> Any:
    """Lazily expose client helpers without pre-importing `mongodb_client` on `python -m`."""
    if name in __all__:
        module = import_module("src.database.mongodb_client")
        return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    """Include lazily exported public symbols in `dir(src.database)`."""
    return sorted(set(globals()) | set(__all__))
