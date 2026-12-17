
# Story 1.1: Repository Scaffolding, Environment Template & Initial README

**Epic:** Epic 1 — Project Foundation, Environment & Database Setup  
**Status:** Completed

---

## User Story
As a developer, I want the standardized project directory layout, `.env.example`, `.gitignore`, and initial `README.md` in place so the project is cleanly structured, reproducible, and safe against leaking credentials.

---

## Scope & Boundaries
- **In Scope:** Creating the planned folder hierarchy, `__init__.py` package markers, `.gitkeep` placeholders for empty directories, `.env.example`, verifying `.gitignore`, and writing the initial `README.md`.
- **Out of Scope:** Downloading government documents, writing data models, connecting to MongoDB, or implementing ingestion/RAG/Gradio logic.

---

## Prerequisites
- Python `3.11.9` virtual environment (`.venv/`) already exists with dependencies from `requirements.txt` installed.
- `.env` and `.gitignore` already exist at project root (verify they stay aligned).

---

## Detailed Tasks

### T1.1.1 — Create Directory Structure & Package Markers
Create the following folders and starter files:
- `data/raw/rti/.gitkeep`
- `data/raw/consumer/.gitkeep`
- `data/processed/rti/.gitkeep`
- `data/processed/consumer/.gitkeep`
- `notebooks/01_document_exploration.ipynb` (minimal empty/starter notebook shell)
- `notebooks/02_chunking_experiments.ipynb`
- `notebooks/03_embedding_retrieval.ipynb`
- `notebooks/04_evaluation.ipynb`
- `src/__init__.py`
- `src/models/__init__.py`
- `src/database/__init__.py`
- `src/ingestion/__init__.py` (or `.gitkeep` if keeping uninitialized until Epic 2)
- `src/embeddings/__init__.py`
- `src/retrieval/__init__.py`
- `src/llm/__init__.py`
- `app/app.py` (minimal placeholder note or defer implementation until Epic 6)
- `models/model_card.md` (initial placeholder header)

### T1.1.2 — Create `.env.example`
Create `.env.example` at the project root with empty secret placeholders:
```env
GEMINI_API_KEY=
VOYAGE_API_KEY=
MONGODB_URI=
MONGODB_DATABASE=citizen_rights_guide
```

### T1.1.3 — Verify `.gitignore`
Confirm `.gitignore` excludes:
- `.env`
- `.venv/`
- `__pycache__/`, `*.py[cod]`
- `.ipynb_checkpoints/`
- Optional local temporary/cache outputs

### T1.1.4 — Write Initial `README.md`
Update `README.md` to clearly explain:
1. Project overview & problem statement (Project 5B: Citizen-rights guide on RTI & consumer law)
2. Objectives
3. Technology stack (Python 3.11, MongoDB Atlas, PyMongo, Voyage AI, Google Gemini API, Gradio, PyPDF, Requests, BeautifulSoup, Rank-BM25, Pandas, NumPy, Matplotlib, Scikit-learn, Jupyter, Python-dotenv)
4. Planned architecture & data storage design (`data/raw/` vs. `data/processed/` vs. MongoDB Atlas)
5. Three core data models (`LegalDocument`, `LegalSection`, `DocumentChunk`)
6. MongoDB collections (`legal_documents`, `legal_sections`, `document_chunks`)
7. Data sources (India Code & public government guidance) & planned ingestion pipeline
8. Chunking strategies (Section-based primary vs. Fixed-size 500/100 experimental)
9. Installation & environment setup (`.venv`, `requirements.txt`, `.env`)
10. Planned evaluation methodology (Hit Rate@3, MRR, Faithfulness, Refusals, Native-Speaker Rating)
11. Limitations & disclaimer (`"This is general information, not legal advice"`)

> **Important:** Clearly distinguish **Implemented** items from **Planned** items—do not claim that the chatbot, ingestion, or vector search is working yet.

---

## Acceptance Criteria
1. All folders in the planned project tree exist with clean `__init__.py` / `.gitkeep` files.
2. `.env.example` exists at root with no real credentials.
3. `git status` confirms `.env` and `.venv/` are ignored.
4. `README.md` accurately describes the project without claiming unimplemented features are live.

---

## Verification
- Run directory tree listing to verify all folders and files match the specification.
- Run `git status` to verify `.env` is ignored.
