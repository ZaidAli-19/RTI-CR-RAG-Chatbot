# Story 1.3: Core Python Domain Data Models

**Epic:** Epic 1 — Project Foundation, Environment & Database Setup  
**Status:** Completed (Implemented with Python `dataclasses`)

---

## User Story
As a developer, I want well-structured, validated Python data models for `LegalDocument`, `LegalSection`, and `DocumentChunk` so that ingestion, chunking, embedding, and MongoDB storage all share consistent schemas.

---

## Scope & Boundaries
- **In Scope:** Implementing the three domain classes using **one consistent approach** (`dataclasses` or `Pydantic` — decision confirmed before coding), with field validation and MongoDB-compatible dictionary serialization (`to_dict()` / `from_dict()`).
- **Out of Scope:** Any PyMongo calls, database connections, PDF extraction, chunking logic, or embedding API calls inside the model classes.

---

## Design Decision Required (Before Coding)
- Choose **one** modeling approach for all three models and document the choice:
  - **Option A — Python `dataclasses` (Recommended for simplicity & standard-library clarity):** Lightweight, zero extra dependency overhead, explicit `__post_init__` validation, simple `to_dict()` / `from_dict()`.
  - **Option B — `Pydantic` `BaseModel`:** Automatic type coercion and schema validation (already installed as a transitive dependency of `google-genai`, `voyageai`, and `gradio`, though adding `pydantic` directly should be explicit if chosen).

---

## Detailed Tasks

### T1.3.1 — Implement `LegalDocument` (`src/models/legal_document.py`)
Represents an original government Act or guidance document (e.g., *Right to Information Act, 2005*).
- **Fields:**
  - `document_id: str`
  - `title: str`
  - `document_type: str`
  - `act_year: Optional[int] = None`
  - `source_url: str`
  - `source_name: str`
  - `download_date: datetime`
  - `document_date: Optional[datetime] = None`
  - `reuse_permission: Optional[str] = None`
  - `language: str`
- **Validation & Serialization:**
  - Validate required non-empty strings (`document_id`, `title`, `document_type`, `source_url`, `source_name`, `language`) and sensible `act_year` if provided.
  - Ensure `download_date` (and `document_date` if provided) are `datetime` objects compatible with PyMongo BSON serialization.
  - Implement `to_dict()` and `from_dict(data)` (ignoring MongoDB's `_id` safely in `from_dict`).

### T1.3.2 — Implement `LegalSection` (`src/models/legal_section.py`)
Represents an individual statutory section extracted from a legal Act (e.g., *Section 6 – Request for obtaining information*).
- **Fields:**
  - `section_id: str`
  - `document_id: str` (foreign-key reference to `LegalDocument.document_id`)
  - `section_number: str`
  - `section_title: Optional[str] = None`
  - `content: str`
  - `page_number: Optional[int] = None`
  - `language: str`
- **Validation & Serialization:**
  - Validate required non-empty strings (`section_id`, `document_id`, `section_number`, `content`, `language`) and positive `page_number` when provided.
  - Implement `to_dict()` and `from_dict(data)`.

### T1.3.3 — Implement `DocumentChunk` (`src/models/document_chunk.py`)
Represents a passage generated for RAG retrieval.
- **Fields:**
  - `chunk_id: str`
  - `document_id: str` (references `LegalDocument.document_id`)
  - `section_id: Optional[str] = None` (references `LegalSection.section_id` when applicable)
  - `content: str`
  - `chunk_index: int`
  - `page_number: Optional[int] = None`
  - `language: str`
  - `chunking_strategy: str`
  - `embedding: Optional[list[float]] = None` (remains `None` until Voyage AI generates it)
- **Validation & Serialization:**
  - Validate required non-empty strings (`chunk_id`, `document_id`, `content`, `language`, `chunking_strategy`), `chunk_index >= 0`, positive `page_number` if set, and `list[float]` validation when `embedding` is provided.
  - Implement `to_dict()` and `from_dict(data)`.

### T1.3.4 — Export Models & Verify
- Export `LegalDocument`, `LegalSection`, and `DocumentChunk` in `src/models/__init__.py`.
- Run verification checks confirming:
  - Valid sample objects (`RTI Act 2005`, `Section 6`, sample `DocumentChunk` with `embedding=None` and with `embedding=[0.1, 0.2]`) serialize via `to_dict()` and reconstruct identically via `from_dict()`.
  - Invalid inputs (e.g., empty `content`, negative `chunk_index`) raise clear validation errors.

---

## Acceptance Criteria
1. All three models use the exact same modeling paradigm (`dataclasses` or `Pydantic`).
2. All required and optional fields match the Project 5B specification exactly.
3. ID-based relationships (`document_id`, `section_id`) are preserved cleanly.
4. `to_dict()` produces MongoDB-ready dictionaries; `from_dict()` handles MongoDB `_id` cleanly.
5. Zero PyMongo or database calls exist inside `src/models/`.
