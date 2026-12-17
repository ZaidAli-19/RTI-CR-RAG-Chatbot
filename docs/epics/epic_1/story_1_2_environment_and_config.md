# Story 1.2: Environment & Central Configuration (`src/config.py`)

**Epic:** Epic 1 — Project Foundation, Environment & Database Setup  
**Status:** Completed

---

## User Story
As a developer, I want a single central configuration module (`src/config.py`) that loads settings from `.env` so no credentials are hardcoded and every module accesses configuration consistently.

---

## Scope & Boundaries
- **In Scope:** Creating `src/config.py` using `python-dotenv` to load and expose configuration values cleanly with clear error messages for missing required variables.
- **Out of Scope:** Adding `pydantic-settings` or external config frameworks; instantiating API clients (`MongoClient`, Gemini, Voyage) inside `config.py`.

---

## Prerequisites
- Story 1.1 completed (`src/` package exists).
- `.env` file present at project root (empty placeholders allowed at import time; required keys validated when accessed/used).
- *(User Action before live API tests)*: Fill `GEMINI_API_KEY`, `VOYAGE_API_KEY`, and `MONGODB_URI` in `.env`.

---

## Detailed Tasks

### T1.2.1 — Implement Environment Loading in `src/config.py`
- Load `.env` from the repository root using `dotenv.load_dotenv()`.
- Define clean configuration constants / dataclass or helper functions for:
  - `GEMINI_API_KEY`
  - `VOYAGE_API_KEY`
  - `MONGODB_URI`
  - `MONGODB_DATABASE` (defaulting to `"citizen_rights_guide"` if unset/empty)
- Define project path constants (`BASE_DIR`, `DATA_RAW_DIR`, `DATA_PROCESSED_DIR`) using `pathlib.Path`.

### T1.2.2 — Add Explicit Validation Helpers
- Provide a helper (e.g., `get_required_env(name: str) -> str` or `validate_mongodb_config()`) that raises a clear, beginner-friendly `ValueError` (naming the missing variable and pointing to `.env`) when a required secret is empty or missing.
- Ensure importing `src/config.py` does **not** crash when `.env` still has empty placeholders (so data model tests and offline scripts can still import `src.config` safely).

---

## Acceptance Criteria
1. `import src.config` succeeds even if secret keys in `.env` are currently blank.
2. `MONGODB_DATABASE` defaults cleanly to `"citizen_rights_guide"`.
3. Requesting a missing required variable via the validation helper raises a clear error naming the missing key.
4. No credentials or secrets are hardcoded anywhere in `src/config.py`.

---

## Verification
- Run Python import test in `.venv` verifying default `MONGODB_DATABASE` and path constants.
- Test validation helper with an unset/empty variable and verify the raised `ValueError` message is clear and does not expose secrets.
