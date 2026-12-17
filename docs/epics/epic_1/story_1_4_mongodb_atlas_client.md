# Story 1.4: MongoDB Atlas Client & Health Verification (`src/database/mongodb_client.py`)

**Epic:** Epic 1 — Project Foundation, Environment & Database Setup  
**Status:** Completed (Implemented and verified against live MongoDB Atlas)

---

## User Story
As a developer, I want a clean, reusable PyMongo database module (`src/database/mongodb_client.py`) so the application can connect to MongoDB Atlas, verify connectivity with `ping`, and access the three collections without creating duplicate clients or hardcoding credentials.

---

## Scope & Boundaries
- **In Scope:** PyMongo `MongoClient` lifecycle management, environment-based URI/DB loading, `ping` verification, clear connection/authentication error handling, and accessors for `legal_documents`, `legal_sections`, and `document_chunks`.
- **Out of Scope:** Inserting documents, creating MongoDB Atlas Vector Search indexes (deferred until Epic 4 after confirming embedding model dimensions), or inventing mock Atlas credentials.

---

## Prerequisites
- Story 1.2 completed (`src/config.py` loads `MONGODB_URI` and `MONGODB_DATABASE`).
- *(User Action required for live Atlas verification)*:
  1. Create a MongoDB Atlas free cluster (M0).
  2. Create a database user with read/write permissions on `citizen_rights_guide`.
  3. Add your IP address in Atlas Network Access.
  4. Put the connection string into `.env` under `MONGODB_URI=`.

---

## Detailed Tasks

### T1.4.1 — Implement Reusable `MongoClient` Management
- In `src/database/mongodb_client.py`:
  - Maintain a module-level cached `MongoClient` instance (e.g., `get_mongo_client()`) so multiple calls do not open unnecessary connection pools.
  - Read `MONGODB_URI` and `MONGODB_DATABASE` (`citizen_rights_guide`) via `src/config.py`.
  - Set sensible timeouts (e.g., `serverSelectionTimeoutMS=5000`) so failures surface promptly.
  - Provide a `close_mongo_client()` helper for clean shutdown.

### T1.4.2 — Expose Database & Collection Accessors
- Provide `get_database()` returning the `citizen_rights_guide` database handle.
- Provide explicit constants and accessors for the three collections:
  - `COLLECTION_LEGAL_DOCUMENTS = "legal_documents"`
  - `COLLECTION_LEGAL_SECTIONS = "legal_sections"`
  - `COLLECTION_DOCUMENT_CHUNKS = "document_chunks"`
  - Helper functions: `get_legal_documents_collection()`, `get_legal_sections_collection()`, `get_document_chunks_collection()` (or `get_collection(name)`).
- Add clear docstrings noting that the vector field on `document_chunks` is named `embedding` and that the Atlas Vector Search index will be created later after confirming the Voyage AI model dimensions.

### T1.4.3 — Implement `verify_connection()` Using `ping`
- Implement `verify_connection() -> bool` running `client.admin.command("ping")`.
- Catch `pymongo.errors.ConfigurationError`, `OperationFailure` (auth issues), and `ServerSelectionTimeoutError` / `ConnectionFailure` with clear, actionable error messages (without leaking `MONGODB_URI` credentials in logs).
- Include a `if __name__ == "__main__":` CLI check block so running `python -m src.database.mongodb_client` checks connectivity cleanly.

### T1.4.4 — Export & Test
- Export key helpers in `src/database/__init__.py`.
- Test error handling when `MONGODB_URI` is missing/invalid.
- *(Once User sets `MONGODB_URI` in `.env`)*: Run `python -m src.database.mongodb_client` to confirm live Atlas `ping` succeeds.

---

## Acceptance Criteria
1. `src/database/mongodb_client.py` uses `pymongo.MongoClient` with zero hardcoded credentials.
2. Repeated calls to `get_mongo_client()` reuse the same client instance.
3. Database name defaults to `citizen_rights_guide` and provides access to `legal_documents`, `legal_sections`, and `document_chunks`.
4. `verify_connection()` uses `ping` and reports clear errors on missing URI, auth failure, or unreachable cluster.
5. Documentation/comments clearly state that the Atlas Vector Search index on `embedding` is created later.
