"""MongoDB Atlas client, collection accessors, and health verification.

Note on Vector Search:
    Stored chunk embeddings live in the `document_chunks` collection under the
    `embedding` field. Do NOT assume a MongoDB Atlas Vector Search index exists
    yet—create the vector search index in Atlas only after confirming the Voyage AI
    embedding model and its output vector dimensions.
"""

from __future__ import annotations

import sys
from typing import Any, Optional

from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import (
    ConfigurationError,
    ConnectionFailure,
    InvalidURI,
    OperationFailure,
    PyMongoError,
    ServerSelectionTimeoutError,
)

from src.config import DEFAULT_MONGODB_DATABASE, validate_mongodb_config

COLLECTION_LEGAL_DOCUMENTS: str = "legal_documents"
COLLECTION_LEGAL_SECTIONS: str = "legal_sections"
COLLECTION_DOCUMENT_CHUNKS: str = "document_chunks"
VECTOR_EMBEDDING_FIELD: str = "embedding"

VALID_COLLECTIONS: frozenset[str] = frozenset(
    {
        COLLECTION_LEGAL_DOCUMENTS,
        COLLECTION_LEGAL_SECTIONS,
        COLLECTION_DOCUMENT_CHUNKS,
    }
)

_client: Optional[MongoClient[dict[str, Any]]] = None


class MongoDBConnectionError(ConnectionError):
    """Raised when connecting to or authenticating with MongoDB Atlas fails."""


def _build_configuration_error(exc: ConfigurationError) -> MongoDBConnectionError:
    """Convert a PyMongo ConfigurationError into a safe, actionable error."""
    if isinstance(exc, InvalidURI):
        return MongoDBConnectionError(
            "Invalid MONGODB_URI configuration. Check the MongoDB Atlas "
            "connection string format in '.env'."
        )
    message = str(exc).lower()
    if any(token in message for token in ("srv", "nameserver", "dns", "resolution")):
        return MongoDBConnectionError(
            "MongoDB Atlas SRV DNS resolution failed. Check your network "
            "connectivity, DNS settings, and cluster hostname in MONGODB_URI."
        )
    return MongoDBConnectionError(
        "Invalid MongoDB configuration or SRV DNS resolution failure. "
        "Verify MONGODB_URI in '.env'."
    )


def get_mongo_client(
    server_selection_timeout_ms: int = 5000,
) -> MongoClient[dict[str, Any]]:
    """Return a cached PyMongo MongoClient configured from environment variables.

    Reuses a single client instance across calls to avoid opening redundant
    connection pools. Credentials are read via `src.config.validate_mongodb_config()`.
    """
    global _client
    if _client is not None:
        return _client

    uri, _ = validate_mongodb_config()
    try:
        _client = MongoClient(
            uri,
            serverSelectionTimeoutMS=server_selection_timeout_ms,
        )
    except ConfigurationError as exc:
        raise _build_configuration_error(exc) from exc
    return _client


def close_mongo_client() -> None:
    """Close and clear the cached MongoClient instance if one is open."""
    global _client
    if _client is not None:
        _client.close()
        _client = None


def get_database(database_name: Optional[str] = None) -> Database[dict[str, Any]]:
    """Return the configured MongoDB database handle (default: `citizen_rights_guide`)."""
    _, configured_db = validate_mongodb_config()
    resolved_override = database_name.strip() if database_name else ""
    db_name = resolved_override or configured_db or DEFAULT_MONGODB_DATABASE
    client = get_mongo_client()
    return client[db_name]


def get_collection(
    collection_name: str, database_name: Optional[str] = None
) -> Collection[dict[str, Any]]:
    """Return one of the three known project collections."""
    if collection_name not in VALID_COLLECTIONS:
        raise ValueError(
            f"Unknown collection '{collection_name}'. "
            f"Expected one of: {', '.join(sorted(VALID_COLLECTIONS))}."
        )
    return get_database(database_name)[collection_name]


def get_legal_documents_collection(
    database_name: Optional[str] = None,
) -> Collection[dict[str, Any]]:
    """Return the `legal_documents` collection storing LegalDocument records."""
    return get_collection(COLLECTION_LEGAL_DOCUMENTS, database_name=database_name)


def get_legal_sections_collection(
    database_name: Optional[str] = None,
) -> Collection[dict[str, Any]]:
    """Return the `legal_sections` collection storing LegalSection records."""
    return get_collection(COLLECTION_LEGAL_SECTIONS, database_name=database_name)


def get_document_chunks_collection(
    database_name: Optional[str] = None,
) -> Collection[dict[str, Any]]:
    """Return the `document_chunks` collection storing DocumentChunk records.

    Vectors are stored in the `embedding` field. An Atlas Vector Search index
    must be created on `embedding` after confirming the Voyage AI model dimensions.
    """
    return get_collection(COLLECTION_DOCUMENT_CHUNKS, database_name=database_name)


def verify_connection(server_selection_timeout_ms: int = 5000) -> bool:
    """Verify MongoDB Atlas connectivity using the `ping` admin command.

    Returns:
        True when `ping` succeeds.

    Raises:
        ValueError: If `MONGODB_URI` is missing or blank in `.env`.
        MongoDBConnectionError: On configuration, authentication, or network failures.
    """
    _, db_name = validate_mongodb_config()
    client = get_mongo_client(
        server_selection_timeout_ms=server_selection_timeout_ms
    )
    try:
        client.admin.command("ping")
        return True
    except OperationFailure as exc:
        raise MongoDBConnectionError(
            "MongoDB Atlas authentication or authorization failed. Verify the "
            "database username, password, and user permissions for "
            f"'{db_name}'."
        ) from exc
    except (ServerSelectionTimeoutError, ConnectionFailure) as exc:
        raise MongoDBConnectionError(
            "Unable to reach MongoDB Atlas cluster. Check network connectivity, "
            "your Atlas Network Access IP allowlist, and MONGODB_URI."
        ) from exc
    except ConfigurationError as exc:
        raise _build_configuration_error(exc) from exc
    except PyMongoError as exc:
        raise MongoDBConnectionError(
            f"Unexpected MongoDB error while pinging cluster: {type(exc).__name__}."
        ) from exc


def main() -> int:
    """Run the MongoDB Atlas connectivity check CLI and return an exit code."""
    try:
        _, db_name = validate_mongodb_config()
        verify_connection()
        print(f"MongoDB Atlas connection verified (database: {db_name}).")
        return 0
    except (ValueError, MongoDBConnectionError) as exc:
        print(f"MongoDB connection check failed: {exc}", file=sys.stderr)
        return 1
    finally:
        close_mongo_client()


if __name__ == "__main__":
    sys.exit(main())
