# Medical RAG Assistant — AI-Powered Medical Document Assistant

An end-to-end, privacy-preserving **Retrieval-Augmented Generation (RAG)** graduation project that answers medical education questions **strictly grounded in curated, publicly available medical documents** from authoritative health institutions (NIH/NHLBI, NIH/NIDDK, NIH/NIGMS, CDC, FDA, and public-health first-aid guides) — running **100% locally** using **ChromaDB**, **SentenceTransformers**, **Ollama**, **FastAPI**, and **Streamlit**.

> **Medical Disclaimer:** This application is an **educational medical information assistant**, not a licensed clinician. It does **not** diagnose medical conditions, prescribe medications, or recommend personalized dosages. Always consult a qualified healthcare professional for personal medical advice, and call local emergency services (e.g., `911`) immediately for urgent symptoms.

---

## Features

- **Authoritative Public-Health Corpus:** 15 verified official PDFs (**432 total pages**, **407 extractable text pages**) spanning cardiovascular health, blood pressure (DASH), diabetes & A1C, asthma, COPD, cellular anatomy, kidney nutrition, physical activity, and choking/emergency first aid.
- **Reproducible Offline Pipeline (`notebooks/rag_pipeline.ipynb`):** End-to-end extraction (`pypdf`), medical text cleaning (preserving clinical units such as `HbA1c`, `mmHg`, `COPD`, `ATP`), sentence/paragraph-aware chunking (`750` chars, `150` overlap), embedding generation, ChromaDB persistence (**1,258 indexed chunks**), and 12-question evaluation.
- **Safety-First Grounded Generation:**
  - Enforces strict context-only prompting over pretrained LLM knowledge.
  - Filters low-relevance chunks (`cosine similarity >= 0.25`) and refuses safely when documents lack sufficient evidence.
  - Detects emergency symptoms (e.g., chest pain, difficulty breathing, choking, severe bleeding) and surfaces an immediate emergency-care warning banner.
- **Page-Level Citations:** Every answer returns structured citations (`document_title`, `document_name`, `page_number`, `source`, `source_url`, `similarity_score`, and text excerpt).
- **Decoupled Architecture:** FastAPI backend loads the embedding model and persisted ChromaDB once at startup (`lifespan`); Streamlit frontend communicates solely with FastAPI via REST.

---

## System Architecture

![System Architecture](docs/architecture.png)

*(Mermaid source diagram available at [`docs/architecture.mmd`](docs/architecture.mmd).)*

### Data Flow
1. **Offline Indexing (`notebooks/rag_pipeline.ipynb`):** `data/raw/*.pdf` → `pypdf` extraction & quality audit → normalized text (`data/processed/cleaned_pages.json`) → overlapping chunks with page metadata (`data/processed/chunks.json`) → `sentence-transformers/all-MiniLM-L6-v2` embeddings → persisted ChromaDB (`backend/data/vector_store/`) + `rag_config.json`.
2. **Online Inference:** User asks a question in **Streamlit** (`frontend/app.py`) → `api_client.py` calls **FastAPI** (`POST /query`) → `RetrievalService` queries persisted **ChromaDB** → `GenerationService` runs safety checks and sends the grounded prompt to local **Ollama** (`qwen2.5:1.5b`) → response + verified page citations + medical disclaimer returned to the UI.

---

## Technology Stack

| Layer | Technology |
|---|---|
| **Vector Database** | ChromaDB (`1.5.9`, cosine similarity, persistent local storage) |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` (384-dim, CPU-efficient) |
| **Local LLM** | Ollama (`qwen2.5:1.5b` via `/api/chat`) |
| **Backend API** | FastAPI (`0.165.0`) + Uvicorn + Pydantic Settings |
| **Frontend UI** | Streamlit (`1.52.1`) + HTTPX |
| **PDF Extraction** | `pypdf` (`7.2.0`) |
| **Notebook & Evaluation** | Jupyter / `nbconvert` + Pandas |
| **Automated Testing** | `pytest` (`9.1.1`) + Starlette `TestClient` |

---

## Dataset Description & Sources

All 15 PDFs are stored/reproducible via [`data/collect_dataset.py`](data/collect_dataset.py) and fully cataloged with URLs, publication dates, page counts, licenses, and extraction status in [`data/dataset_sources.md`](data/dataset_sources.md) and [`data/metadata/dataset_metadata.json`](data/metadata/dataset_metadata.json).

| Category | Representative Documents |
|---|---|
| **Cardiovascular Health & Hypertension** | *Your Guide to Lowering Your Blood Pressure With DASH* (NHLBI, 64 pp.), *Your Guide to a Healthy Heart* (NHLBI, 95 pp.), *Your Heart, Your Life* (NHLBI, 1 p.), *Pulse and Blood Pressure Procedures Manual* (CDC NCHS, 50 pp.) |
| **Diabetes & Nutrition** | *4 Steps to Manage Your Diabetes for Life* (NIDDK, 20 pp.), *What I Need to Know About Eating and Diabetes* (NIDDK, 52 pp.), *Living With Type 2 Diabetes* (FDA, 1 p.) |
| **Respiratory Diseases** | *A Quick Guide on COPD* (NHLBI, 6 pp.), *Asthma Care Quick Reference* (NHLBI, 12 pp.), *Asthma Self-Management Interventions* (CDC Stacks, 38 pp.) |
| **Human Cellular Anatomy & Physiology** | *Inside the Cell* (NIH/NIGMS, 84 pp.) |
| **Chronic Kidney Disease & Prevention** | *Protein Tips for People with CKD* (NIDDK, 2 pp.), *Move More: Making Physical Activity Routine* (NHLBI, 2 pp.) |
| **First Aid & Emergencies** | *Choking First Aid Guide* (Oregon Health Authority, 3 pp.), *Emergency Procedures: Medical and First Aid* (Univ. of Arizona Safety, 2 pp.) |

---

## Project Structure

```text
medical-rag-assistant/
├── backend/
│   ├── app/
│   │   ├── api/routes/query.py      # GET /health and POST /query endpoints
│   │   ├── core/config.py           # Pydantic settings & CORS config
│   │   ├── schemas/query.py         # Request/response schemas & validation
│   │   ├── services/
│   │   │   ├── retrieval.py         # Startup ChromaDB & MiniLM loader
│   │   │   └── generation.py        # Safety prompting, emergency check, Ollama client
│   │   ├── utils/logging_config.py
│   │   └── main.py                  # FastAPI lifespan & app factory
│   ├── data/vector_store/           # Persisted ChromaDB & rag_config.json
│   ├── tests/test_query.py          # API tests (200 OK, 422 validation, emergency)
│   ├── .env.example
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── app.py                       # Streamlit chat UI with citations & disclaimers
│   ├── api_client.py                # HTTP client communicating with FastAPI
│   ├── .env.example
│   └── requirements.txt
├── data/
│   ├── collect_dataset.py           # Reproducible dataset downloader & inspector
│   ├── dataset_sources.md           # Full source report & licensing table
│   ├── metadata/dataset_metadata.json
│   ├── raw/                         # Downloaded official PDFs (gitignored)
│   └── processed/                   # cleaned_pages.json, chunks.json, evaluation_results.csv
├── notebooks/
│   ├── build_notebook.py            # Reproducible notebook generator
│   └── rag_pipeline.ipynb           # Executed end-to-end RAG pipeline & evaluation
├── docs/
│   ├── architecture.mmd
│   ├── architecture.png
│   └── screenshots/streamlit_chat_citations.png
├── tests/test_end_to_end.py        # Full pipeline & client integration tests
├── .gitignore
└── README.md
```

---

## Installation & Setup

### 1. Prerequisites
- **Python 3.11+** (tested on Python 3.14.0)
- **Ollama** installed and running locally (`http://127.0.0.1:11434`)
- **Ollama Model:** Pull the lightweight local LLM used by this project (~986 MB):
  ```bash
  ollama pull qwen2.5:1.5b
  ```

### 2. Clone & Create Virtual Environment
```bash
git clone https://github.com/alyabdelhalim5-sketch/medical-rag-assistant.git
cd medical-rag-assistant

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install -r backend/requirements.txt -r frontend/requirements.txt
```

### 3. Environment Variables
Copy the example environment files and adjust if needed:
```bash
# Windows PowerShell
Copy-Item backend\.env.example backend\.env
Copy-Item frontend\.env.example frontend\.env
```

### 4. Collect Dataset & Build the Vector Store (First-Time Setup)
Because raw PDFs and binary ChromaDB index files are excluded from Git tracking, rebuild the local dataset and vector store once before starting the backend:
```bash
python data/collect_dataset.py
python -m nbconvert --to notebook --execute --inplace notebooks/rag_pipeline.ipynb
```

---

## Running the Application

### Start FastAPI Backend (Terminal 1)
```bash
cd backend
uvicorn app.main:app --host 127.0.0.1 --port 8000
```
- Swagger UI docs: `http://127.0.0.1:8000/docs`
- Health endpoint: `http://127.0.0.1:8000/health`

### Start Streamlit Frontend (Terminal 2)
```bash
cd frontend
streamlit run app.py --server.port 8501
```
- Open `http://localhost:8501` in your browser.
- *(If port `8000` is occupied on your machine, start uvicorn on another port such as `8010` and set `BACKEND_API_URL=http://127.0.0.1:8010` in `frontend/.env`.)*

---

## API Documentation & `curl` Examples

### `GET /health`
Returns vector store readiness, indexed chunk count, embedding model name, and Ollama connectivity.
```bash
curl http://127.0.0.1:8000/health
```

### `POST /query`
Retrieves Top-K chunks and generates a grounded answer with page-level citations.
```bash
curl -X POST http://127.0.0.1:8000/query \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"What is the DASH eating plan and how does it help blood pressure?\", \"top_k\": 5}"
```

### Invalid Request (`HTTP 422`)
Blank, overly short (`< 3` chars), or out-of-range `top_k` requests are rejected by Pydantic validation:
```bash
curl -X POST http://127.0.0.1:8000/query \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"   \"}"
```

---

## Evaluation & Test Results

### Automated `pytest` Suite
Run all 13 automated tests covering `/health`, `/query` (200 OK, emergency warnings, 422 validation), dataset loading, PDF extraction, chunking, ChromaDB persistence, Ollama generation, and the frontend `MedicalRAGClient`:
```bash
pytest -v backend/tests/test_query.py tests/test_end_to_end.py
```

### 12-Question Notebook Evaluation (`data/processed/evaluation_results.csv`)
Evaluated inside `notebooks/rag_pipeline.ipynb` across cardiovascular health, COPD, diabetes/A1C, asthma, physical activity, choking first aid, cellular anatomy, kidney protein management, emergency triage, and out-of-scope dosage refusal:
- **10 / 12** strict automated keyword-check passes on the full-notebook batch run.
- **Observed Edge Cases & Mitigations:**
  1. **Out-of-scope refusal phrasing (Q12):** Asked for an exact amoxicillin milligram dosage; the model safely refused (`"The context does not provide the specific milligram dosage..."`), though the strict string-match check flagged `"does not provide"` before our refusal-marker expansion.
  2. **Small-LLM early stopping (Q3):** `qwen2.5:1.5b` occasionally stopped immediately after printing a citation (`[4 Steps to Manage Your Diabetes for Life, p. 1]`) under tight prompting; mitigated in production by always surfacing structured `SourceCitation` excerpts from ChromaDB alongside the generated answer.
  3. **Partial-OCR PDFs:** `cdc_pulse_blood_pressure_manual.pdf` contained 17 diagram/form pages with `< 40` characters of extractable text out of 50 pages; excluded low-text pages during inspection (`407/432` pages indexed).

---

## Screenshots

### Streamlit Chat Interface with Grounded Answer & Page Citations
![Streamlit Chat UI with Citations](docs/screenshots/streamlit_chat_citations.png)

---

## Known Limitations

- **CPU Inference Latency:** Running `qwen2.5:1.5b` on CPU takes ~5–30 seconds per query depending on prompt length and available RAM.
- **No OCR Engine Enabled:** Scanned or diagram-only PDF pages (`< 40` chars) are detected and skipped rather than OCR-processed.
- **Corpus Scope:** Answers are limited strictly to the 15 indexed English public-health documents; topics outside this corpus trigger an insufficient-context refusal.
- **Small Model Nuance:** A 1.5B parameter local LLM prioritizes speed and low memory footprint (~1 GB) over complex multi-document synthesis; deploying a larger Ollama model (e.g., `qwen2.5:7b` or `llama3.1:8b`) on GPU hardware further improves prose richness.

---

## License & Medical Disclaimer

The source code in this repository is intended for academic and educational demonstration. All referenced medical documents belong to their respective public-health publishers (NIH, CDC, FDA, Oregon Health Authority, University of Arizona Safety) under public-domain or open educational terms listed in [`data/dataset_sources.md`](data/dataset_sources.md). **This software does not provide medical advice, diagnosis, or treatment.**
