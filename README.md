# Citizen Rights Guide — RTI & Consumer Protection RAG Chatbot (Project 5B)

> **Project Status:** Initial scaffolding & planning phase.  
> **Implemented so far:** Repository directory structure, Python `3.11.9` virtual environment (`.venv`), dependency specification (`requirements.txt`), environment templates (`.env.example`, `.gitignore`), architecture specification (`docs/architecture.md`), and Epic/Story roadmap (`docs/epics/`).  
> **Not implemented yet:** Data models (`src/models/`), central config (`src/config.py`), MongoDB Atlas client (`src/database/mongodb_client.py`), document ingestion, chunking, Voyage AI embeddings, Atlas Vector Search / BM25 retrieval, Google Gemini answer generation, and the Gradio chatbot (`app/app.py`).

---

## 1. Project Overview

**Citizen Rights Guide (Project 5B)** is a Retrieval-Augmented Generation (RAG) chatbot designed to help Indian citizens understand how to file **Right to Information (RTI)** requests and **Consumer Protection** complaints using official legal texts and public government guidance.

The system is planned as a transparent, custom-built RAG pipeline (without high-level orchestration frameworks such as LangChain, LlamaIndex, or SQLAlchemy) backed by **MongoDB Atlas**, **Voyage AI**, **Google Gemini**, **Rank-BM25**, and **Gradio**.

---

## 2. Problem Statement

Citizens frequently struggle to know:
- How to draft and submit an RTI application or a consumer complaint,
- Which authority or forum to address it to,
- Exact statutory fees, response deadlines, and first/second appeal procedures, and
- Which section of the law supports each step—especially in regional Indian languages.

This project addresses that gap by providing grounded, step-by-step procedural guidance with exact statutory citations (`"Section N"`), source passages, and document dates.

---

## 3. Objectives

1. **Accurate Grounding:** Extract and index official RTI and Consumer Protection texts so every fee, deadline, and procedural rule is backed by a cited legal passage and document date.
2. **Step-by-Step Clarity:** Present answers as numbered action steps (what to write, where to send, reply timeline, and escalation path if there is no reply).
3. **Bilingual Support:** Support user queries and answers in **English** and **one Indian language** via a Gradio language switch.
4. **Empirical RAG Design:** Compare section-based chunking against fixed-size chunking, and dense vector search against hybrid (vector + BM25) retrieval.
5. **Strict Safety Guardrails:** Refuse out-of-scope questions before calling the LLM when similarity falls below threshold, resist prompt injections, decline predicting dispute outcomes, and state clearly that responses are general information, not legal advice.

---

## 4. Technology Stack

| Layer | Technology | Status |
| :--- | :--- | :--- |
| **Language & Runtime** | Python `3.11.9` | Configured in `.venv` |
| **Database & Vector Store** | MongoDB Atlas + `pymongo` | Installed (`pymongo` `4.20.3`); client planned in Story 1.4 |
| **Embeddings** | Voyage AI (`voyageai`) | Installed (`0.6.1`); pipeline planned in Epic 3 |
| **LLM Generation** | Google Gemini API (`google-genai`) | Installed (`3.11.1`); pipeline planned in Epic 5 |
| **Lexical Retrieval** | `rank-bm25` | Installed (`0.2.2`); experiments planned in Epic 4 |
| **Document Parsing** | `pypdf`, `requests`, `beautifulsoup4` | Installed; ingestion planned in Epic 2 |
| **Frontend UI** | `gradio` | Installed (`6.33.1`); app planned in Epic 6 |
| **Analysis & Evaluation** | `pandas`, `numpy`, `scikit-learn`, `matplotlib` | Installed; evaluation planned in Epic 7 |
| **Configuration & Notebooks** | `python-dotenv`, `jupyter`, `ipykernel` | Installed |

---

## 5. Planned Architecture

See [`docs/architecture.md`](docs/architecture.md) for the full architecture diagram and dependency breakdown.

```text
RTI-CR-RAG-Chatbot/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── docs/
│   ├── architecture.md
│   └── epics/
├── data/
│   ├── raw/{rti,consumer}/          # Original downloaded Acts & guidance pages
│   └── processed/{rti,consumer}/    # Extracted & cleaned structured JSON
├── notebooks/
│   ├── 01_document_exploration.ipynb
│   ├── 02_chunking_experiments.ipynb
│   ├── 03_embedding_retrieval.ipynb
│   └── 04_evaluation.ipynb
├── src/
│   ├── __init__.py
│   ├── models/                      # Planned: LegalDocument, LegalSection, DocumentChunk
│   ├── database/                    # Planned: MongoDB Atlas PyMongo client
│   ├── ingestion/                   # Planned: PDF/HTML extraction & chunking
│   ├── embeddings/                  # Planned: Voyage AI embedding generation
│   ├── retrieval/                   # Planned: Atlas Vector Search + BM25 + threshold
│   └── llm/                         # Planned: Gemini prompts & guardrails
├── app/
│   └── app.py                       # Planned: Gradio chatbot UI
└── models/
    └── model_card.md                # Planned: Model card & evaluation summary
```

---

## 6. Core Data Models (Planned — Story 1.3)

Three domain models will share a single modeling convention and serialize cleanly to MongoDB dictionaries without containing database calls:

1. **`LegalDocument`** (`src/models/legal_document.py`)  
   Original government document metadata (`document_id`, `title`, `document_type`, `act_year`, `source_url`, `source_name`, `download_date`, `document_date`, `reuse_permission`, `language`).
2. **`LegalSection`** (`src/models/legal_section.py`)  
   Individual statutory section (`section_id`, `document_id`, `section_number`, `section_title`, `content`, `page_number`, `language`), linked to `LegalDocument` via `document_id`.
3. **`DocumentChunk`** (`src/models/document_chunk.py`)  
   Retrieval passage (`chunk_id`, `document_id`, `section_id`, `content`, `chunk_index`, `page_number`, `language`, `chunking_strategy`, `embedding`), linked via `document_id` and `section_id`.

---

## 7. MongoDB Atlas Collections (Planned — Story 1.4 & Epic 4)

- **Database:** `citizen_rights_guide`
- **Collections:**
  - `legal_documents` — stores `LegalDocument` records.
  - `legal_sections` — stores `LegalSection` records.
  - `document_chunks` — stores `DocumentChunk` records, with Voyage AI vectors stored in the `embedding` field.
- **Note:** Original PDFs are stored on disk in `data/raw/`, not in MongoDB. The MongoDB Atlas Vector Search index on `document_chunks.embedding` will be created after confirming the Voyage AI embedding model and output vector dimensions.

---

## 8. Data Sources & Planned Ingestion Pipeline (Planned — Epic 2)

- **Primary Legal Texts:** *Right to Information Act, 2005* and *Consumer Protection Act* downloaded manually from **India Code** (`indiacode.nic.in`), plus official public government guidance pages where reuse is permitted.
- **Provenance Tracking:** Every downloaded source will record its source URL, source name, download date, document date, and reuse permission.
- **Ingestion Flow:** `data/raw/` (PDFs & HTML) → extraction via `pypdf` / `requests` + `beautifulsoup4` → structured JSON saved in `data/processed/` → persisted to `legal_documents` and `legal_sections`.

---

## 9. Chunking Strategies (Planned — Epic 3)

1. **Section-Based Chunking (Primary):** Keeps each legal section isolated so citations accurately map to `"Section N"` and two sections are never mixed in one chunk. Short sections remain one chunk; long sections split at paragraph or subsection boundaries.
2. **Fixed-Size Chunking (Experimental Comparison):** `500`-token chunks with `100`-token overlap, preserving source document, page number, and identifiable section metadata.

---

## 10. Installation & Environment Setup

### Prerequisites
- Python `3.11`
- API keys for **Google Gemini** and **Voyage AI**
- A **MongoDB Atlas** cluster (M0 free tier or higher)

### Setup Steps
1. Activate the virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` (if `.env` does not already exist) and fill in your credentials:
   ```env
   GEMINI_API_KEY=your_gemini_api_key
   VOYAGE_API_KEY=your_voyage_api_key
   MONGODB_URI=your_mongodb_atlas_connection_string
   MONGODB_DATABASE=citizen_rights_guide
   ```
   > Never commit `.env` to Git (it is excluded in `.gitignore`).

---

## 11. Planned Evaluation Methodology (Epic 7)

- **Test Suite:** 30 answerable questions (with marked ground-truth sections), 10 unanswerable questions, and 5 prompt-injection/off-instruction attempts.
- **Metrics:**
  - **Hit Rate@3** and **Mean Reciprocal Rank (MRR)** comparing section-based vs. fixed-size chunking and dense vs. hybrid (vector + BM25) retrieval.
  - **Faithfulness:** Manual audit verifying every claim and number (fees, deadlines, appeals) appears in the cited passage.
  - **Refusal Rate:** Correct refusals out of 10 unanswerable questions + resilience against the 5 adversarial prompts.
  - **Indian-Language Quality:** Native-speaker rating of responses in the chosen Indian language.

---

## 12. Limitations & Disclaimer

- This project is currently under active development; the chatbot, ingestion scripts, and vector search pipeline are **not yet live**.
- Statutory rules, fees, and portal procedures can be amended over time; answers will display the source document's date so users can verify currency against official portals.
- **Disclaimer:** Outputs generated by this system are strictly for general educational and informational purposes. **This is general information, not legal advice.** The chatbot will not predict the likelihood of success in any specific legal dispute.
