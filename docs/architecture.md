# Architecture & Technology Stack — Citizen Rights Guide (Project 5B)

> **Project Status Note:** This repository is currently in the **pre-implementation / planning phase**.  
> Existing files in the workspace: `README.md`, `requirements.txt`, `.env` (empty secret placeholders), `.gitignore`, `docs/architecture.md`, `docs/epics/epics_and_stories.md`, and `.venv/` (Python `3.11.9`).  
> Application code (`src/`, `app/`, `notebooks/`, `data/`, `models/`) has **not** been written yet and will be implemented story by story. Sections 2–6 below describe the **approved target architecture** to be built.

---

## 1. Project Overview

**Citizen Rights Guide (Project 5B)** is a Retrieval-Augmented Generation (RAG) chatbot focused on **Right to Information (RTI)** and **Consumer Protection** laws in India.

- **Core Purpose:** Help citizens understand step-by-step procedures (what to write, where to send, fees, timelines, and appeals) using official legal Acts and public government guidance.
- **Languages:** English + one chosen Indian language (with a UI language toggle).
- **Responsible Use & Grounding:**
  - Every answer cites the exact legal section (e.g., `"Section 6"`) and the source document's date, and displays the retrieved source passage.
  - Every answer ends with: `"This is general information, not legal advice"` and the section cited.
  - Refuses out-of-scope questions (`"not found in the documents"`), enforces a pre-LLM similarity threshold, and declines predicting outcomes of specific disputes.
- **Design Principle:** Implement the RAG pipeline directly using PyMongo, Voyage AI, Google Gemini, `rank-bm25`, and Gradio without wrapper frameworks such as LangChain, LlamaIndex, or SQLAlchemy.

---

## 2. Planned Directory Structure

```text
RTI-CR-RAG-Chatbot/
│
├── README.md
├── requirements.txt
├── .env                        # Local secrets (gitignored)
├── .env.example                # Template for required environment variables
├── .gitignore
│
├── docs/
│   ├── architecture.md         # System architecture, models, and dependencies
│   └── epics/
│       └── epics_and_stories.md # Structured implementation roadmap (Epics/Stories/Tasks)
│
├── data/
│   ├── raw/
│   │   ├── rti/                # Original RTI Act & guidance files (with provenance log)
│   │   └── consumer/           # Original Consumer Protection Act & guidance files
│   └── processed/
│       ├── rti/                # Cleaned/extracted JSON preserving document & section structure
│       └── consumer/
│
├── notebooks/
│   ├── 01_document_exploration.ipynb
│   ├── 02_chunking_experiments.ipynb
│   ├── 03_embedding_retrieval.ipynb
│   └── 04_evaluation.ipynb
│
├── src/
│   ├── __init__.py
│   ├── config.py               # Environment & app configuration loader
│   ├── models/
│   │   ├── __init__.py
│   │   ├── legal_document.py
│   │   ├── legal_section.py
│   │   └── document_chunk.py
│   ├── database/
│   │   ├── __init__.py
│   │   └── mongodb_client.py   # PyMongo client, ping check, collection accessors
│   ├── ingestion/              # PDF & webpage extraction, cleaning, chunking
│   ├── embeddings/             # Voyage AI embedding client & batching
│   ├── retrieval/              # Atlas Vector Search, BM25, hybrid scoring, threshold guard
│   └── llm/                    # Google Gemini prompt builder & answer formatting
│
├── app/
│   └── app.py                  # Gradio chatbot UI (+ stretch RTI draft generator)
│
└── models/
    └── model_card.md           # Model choices, limits, evaluation metrics, disclaimers
```

---

## 3. Target System Architecture

```mermaid
flowchart LR
    subgraph Config["Configuration"]
        ENV[".env + python-dotenv + src/config.py"]
    end

    subgraph Ingestion["1. Document Collection & Extraction"]
        RAW["data/raw/{rti,consumer}<br/>(India Code PDFs & Gov Pages)"]
        EXT["pypdf + requests + beautifulsoup4"]
        PROC["data/processed/{rti,consumer}<br/>(Structured JSON)"]
        RAW --> EXT --> PROC
    end

    subgraph Chunking["2. Chunking Strategies"]
        SEC["Primary: Section-Based Chunking<br/>(1 section or subsection/paragraph splits)"]
        FIX["Baseline: Fixed-Size Chunking<br/>(500 tokens, 100 overlap)"]
        PROC --> SEC
        PROC --> FIX
    end

    subgraph Storage["3. MongoDB Atlas (citizen_rights_guide)"]
        EMB["Voyage AI Embeddings (voyageai)"]
        COL_DOC[("legal_documents")]
        COL_SEC[("legal_sections")]
        COL_CHK[("document_chunks<br/>(field: embedding)")]
        BM25["BM25 Lexical Index (rank-bm25)"]
        PROC --> COL_DOC
        PROC --> COL_SEC
        SEC --> EMB --> COL_CHK
        SEC --> BM25
    end

    subgraph Serving["4. Online RAG & Guardrails"]
        UI["Gradio App (app/app.py)<br/>English + Indian Language"]
        QEMB["Voyage AI Query Embedding"]
        RET["Hybrid Retrieval<br/>(Atlas Vector Search + BM25)"]
        THRESH{"Similarity >= Threshold?"}
        REFUSE["Pre-LLM Refusal:<br/>not found in the documents"]
        LLM["Google Gemini API (google-genai)<br/>Numbered steps + Section N + Date + Disclaimer"]
        UI -->|Question + Language| QEMB --> RET
        RET <--> COL_CHK
        RET <--> BM25
        RET --> THRESH
        THRESH -->|No| REFUSE --> UI
        THRESH -->|Yes| LLM --> UI
    end

    subgraph Eval["5. Evaluation"]
        NB["notebooks/01..04"]
        METRICS["pandas + numpy + scikit-learn + matplotlib<br/>(Hit Rate@3, MRR, Faithfulness, Refusals)"]
        NB --> METRICS
    end

    ENV -.->|GEMINI_API_KEY| LLM
    ENV -.->|VOYAGE_API_KEY| EMB
    ENV -.->|VOYAGE_API_KEY| QEMB
    ENV -.->|MONGODB_URI / DB| Storage
```

---

## 4. Core Python Data Models (Planned Design)

All three domain models will be implemented consistently using **one approach** (`dataclasses` or `Pydantic`, finalized in Story 1.3), containing validation and `to_dict()` / `from_dict()` serialization methods for MongoDB compatibility, with **zero database calls inside the models**.

### A. `LegalDocument`
Represents an original government Act or guidance document.
- `document_id: str`
- `title: str` (e.g., `"Right to Information Act, 2005"`)
- `document_type: str`
- `act_year: Optional[int]`
- `source_url: str`
- `source_name: str`
- `download_date: datetime`
- `document_date: Optional[datetime]`
- `reuse_permission: Optional[str]`
- `language: str`

### B. `LegalSection`
Represents an individual statutory section extracted from a legal Act.
- `section_id: str`
- `document_id: str` (references `LegalDocument.document_id`)
- `section_number: str` (e.g., `"Section 6"`)
- `section_title: Optional[str]` (e.g., `"Request for obtaining information"`)
- `content: str`
- `page_number: Optional[int]`
- `language: str`

### C. `DocumentChunk`
Represents a passage indexed for RAG retrieval.
- `chunk_id: str`
- `document_id: str` (references `LegalDocument.document_id`)
- `section_id: Optional[str]` (references `LegalSection.section_id` when applicable)
- `content: str`
- `chunk_index: int`
- `page_number: Optional[int]`
- `language: str`
- `chunking_strategy: str` (e.g., `"section_based"` or `"fixed_500_100"`)
- `embedding: Optional[list[float]]` (absent until populated by Voyage AI)

---

## 5. MongoDB Atlas Architecture

- **Database:** `citizen_rights_guide` (configured via `MONGODB_URI` and `MONGODB_DATABASE` in `.env`)
- **Database Client:** `src/database/mongodb_client.py` using a reusable `pymongo.MongoClient`, environment-based credentials, connection `ping` verification, and clear error handling.
- **Collections:**
  1. `legal_documents` — stores `LegalDocument` records.
  2. `legal_sections` — stores `LegalSection` records (linked via `document_id`).
  3. `document_chunks` — stores `DocumentChunk` records (linked via `document_id` and `section_id`), with vector embeddings stored in the `embedding` field.
- **Data Storage Boundary:**
  - Original downloaded PDFs and HTML files stay on disk in `data/raw/` (not stored inside MongoDB).
  - Extracted and cleaned structured data is saved as JSON in `data/processed/` for reproducibility.
- **Atlas Vector Search Index:**
  - Not pre-configured; must be created on `document_chunks.embedding` in MongoDB Atlas **after** selecting the exact Voyage AI embedding model and confirming its output vector dimensions and similarity metric (cosine).

---

## 6. Chunking & Evaluation Design

### Chunking Strategies (Implemented Later)
1. **Section-Based Chunking (Primary)**
   - Keeps each legal section isolated (`"Section N"` citations); never combines two different legal sections in one chunk.
   - Short sections stay a single chunk; long sections split at paragraph or subsection boundaries while retaining document, section, page, and date metadata.
2. **Fixed-Size Chunking (Experimental Comparison)**
   - `500` tokens chunk size with `100` tokens overlap.
   - Preserves source document, page number, and identifiable section metadata.

### Evaluation Protocol
- **Benchmark Set:** 30 answerable questions (with ground-truth sources), 10 unanswerable questions, and 5 adversarial/prompt-injection attempts (plus checks on fees, deadlines, and appeals where every number must appear in the cited passage).
- **Metrics:** Hit Rate@3, Mean Reciprocal Rank (MRR), Faithfulness (claim-to-passage audit), Correct Refusals (out of 10), and native-speaker rating of Indian-language answers.

---

## 7. Technology Stack & Dependencies

> **Stack Change Note:** `chromadb` and its exclusive dependencies were removed from `requirements.txt` and uninstalled from `.venv`. MongoDB Atlas via `pymongo` is now the single database. LangChain, LlamaIndex, and SQLAlchemy are intentionally excluded.

### Runtime
- **Python:** `3.11.9` (`.venv` at project root, `include-system-site-packages = false`)

### Direct Dependencies (`requirements.txt` & Observed `.venv` Versions)

| Category | Package | Version in `.venv` | Role |
| :--- | :--- | :--- | :--- |
| **LLM API** | `google-genai` | `3.11.1` | Google Gemini API SDK for grounded answer generation |
| **Embedding API** | `voyageai` | `0.6.1` | Voyage AI SDK for multilingual/text embeddings |
| **Database** | `pymongo` | `4.20.3` | Official MongoDB Python driver for MongoDB Atlas |
| **Document processing** | `pypdf` | `7.4.0` | PDF text and page extraction |
| **Document processing** | `requests` | `2.34.2` | HTTP client for fetching government web pages |
| **Document processing** | `beautifulsoup4` | `4.15.0` | HTML parsing and text extraction |
| **Retrieval** | `rank-bm25` | `0.2.2` | BM25 lexical/keyword retrieval for hybrid search experiments |
| **Frontend** | `gradio` | `6.33.1` | Web UI for the bilingual chatbot |
| **Data & evaluation** | `pandas` | `3.1.2` | Tabular data handling and evaluation datasets |
| **Data & evaluation** | `numpy` | `2.4.6` | Array and vector/score math |
| **Data & evaluation** | `scikit-learn` | `1.9.1` | Similarity and evaluation utilities |
| **Data & evaluation** | `matplotlib` | `3.11.2` | Experiment and benchmark plotting |
| **Configuration** | `python-dotenv` | `1.2.4` | Loads `.env` variables (`GEMINI_API_KEY`, `VOYAGE_API_KEY`, `MONGODB_URI`, `MONGODB_DATABASE`) |
| **Experimentation** | `jupyter` | `1.1.1` | Jupyter Notebook / JupyterLab environment |
| **Experimentation** | `ipykernel` | `7.4.0` | Python 3.11 IPython kernel for `.venv` |

### Key Supporting Packages Installed in `.venv` (Transitive)
- `dnspython` (`2.9.2`) — required by `pymongo` for MongoDB Atlas `mongodb+srv://` DNS resolution.
- `fastapi` (`0.168.1`), `starlette` (`1.10.0`), `uvicorn` (`0.58.0`) — ASGI stack underlying `gradio`.
- `pydantic` (`2.14.4`), `httpx` (`0.29.0`), `httpx2` (`2.18.1`), `aiohttp` (`3.14.5`), `tenacity` (`9.1.4`), `aiolimiter` (`1.3.0`) — validation, HTTP transport, retries, and rate limiting used by the SDKs.
- *(Note: `voyageai` pulls `langchain-text-splitters` as an internal package dependency in `.venv`, though we do not use LangChain as an application framework.)*
