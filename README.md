# Personal Knowledge Base (Local-First)

This repository implements a local-first personal knowledge base with:

- Frontend: OpenWebUI
- Backend: FastAPI
- Vector DB: Qdrant
- LLM: Claude
- Embeddings: OpenAI text-embedding-3-large

## Folder Architecture

- notes/inbox: quick captures not yet curated
- notes/permanent: stable evergreen notes
- notes/daily: day-linked work logs
- pdfs/inbox: upload and intake landing zone
- pdfs/processed: normalized accepted PDFs
- pdfs/quarantine: rejected/unsafe PDFs
- extracted/text: extracted full text artifacts
- extracted/metadata: per-PDF structured metadata JSON
- extracted/chunks: citation-safe chunk manifests
- metadata: schema and pipeline config
- scripts: ingestion and utility scripts
- backend: FastAPI app and services
- indexes: rebuildable index/cache storage

## Naming Conventions

- Note IDs: note-YYYYMMDD-slug
- PDF IDs: pdf-<12 hex from sha256>
- PDF filename pattern: YYYYMMDD_author_title_id.pdf
- Chunk ID pattern: {pdf_id}-p{page}-c{index}

## Metadata Standards

Canonical schema is in metadata/schema.yaml.

Required note fields:

- note_id
- title
- created_at
- updated_at
- tags
- source_refs[] with pdf_id/page/chunk_id

Required PDF record fields:

- pdf_id
- file_name
- file_hash_sha256
- mime_type
- ingest_status
- extracted_at
- ocr_audit

Relationship rules:

- note.source_refs[].pdf_id must exist in a PDF record
- citation payload must include pdf_id + page + chunk_id

## API Contracts (MVP)

Auth mode:

- Local-first, no user auth in v1 (single-user assumption)

Error shape:

- JSON detail object with code and message
- Example: { "detail": { "code": "pdf_not_found", "message": "..." } }

Routes:

- POST /upload/pdf: multipart PDF upload, validate policy, store in inbox, return job_id
- POST /ingest/pdf: trigger ingestion using path/metadata
- GET /ingest/status/{job_id}: get queued/processing/completed/failed status
- POST /retrieve: query + filters -> top-k chunks with page references
- POST /chat: retrieve context + call Claude -> answer with citations
- GET /source/{pdf_id}/page/{page}: source metadata lookup for citation inspection

## Environment Variables (MVP)

- OPENAI_API_KEY
- EMBEDDING_MODEL (default text-embedding-3-large)
- EMBEDDING_DIM (default 3072)
- ANTHROPIC_API_KEY
- CLAUDE_MODEL
- QDRANT_URL
- QDRANT_API_KEY
- KB_ROOT_PATH
- PDF_INBOX_PATH
- MAX_UPLOAD_MB
- ALLOWED_MIME_TYPES
- OCR_ENABLED
- OCR_LANGS
- OCR_MIN_CHARS_PER_PAGE
- OCR_FALLBACK_PAGE_RATIO
- INGESTION_QUEUE_BACKEND

See .env.example for defaults.

## Local Run (Docker Compose)

1. Copy .env.example to .env and fill keys.
2. Start stack:
   docker compose up -d
3. Check backend:
   <http://localhost:8000/health>
4. Qdrant:
   <http://localhost:6333/healthz>
5. OpenWebUI:
   <http://localhost:3000>

## Local Run (No Docker, Single venv)

Use one shared uv environment for backend and OpenWebUI.

1. Create and install one shared environment:
   uv python install 3.12
   uv venv --python 3.12 .venv
   .venv\Scripts\activate
   uv pip install -r requirements.txt
2. Start backend:
   uv run uvicorn backend.app.main:app --reload --port 8000
3. Start frontend in another terminal:
   uv run open-webui serve --host 127.0.0.1 --port 3000
4. Open UI:
   <http://127.0.0.1:3000>

## End-to-End Test (No Docker)

1. Terminal A: run backend on port 8000.
2. Terminal B: run OpenWebUI on port 3000.
3. Quick API checks from Terminal C:
   curl <http://127.0.0.1:8000/health>
   curl -X POST <http://127.0.0.1:8000/retrieve> -H "Content-Type: application/json" -d "{\"query\":\"test\",\"top_k\":1}"
4. Upload one PDF to verify intake path and async job creation:
   curl -X POST <http://127.0.0.1:8000/upload/pdf> -F "file=@C:/path/to/sample.pdf;type=application/pdf"
5. Open OpenWebUI and test chat flow against backend routes.

### Frontend Integration Notes

- Backend API base URL: <http://127.0.0.1:8000>
- Use these backend routes for integration tests:
  - POST /retrieve
  - POST /chat
  - GET /source/{pdf_id}/page/{page}
- If OpenWebUI is not yet wired to custom routes in your local setup, use direct API calls first, then connect OpenWebUI request hooks to the same endpoints.

## Troubleshooting: pydantic-core Build Error on Windows

If you see a failure like linker link.exe not found while installing pydantic-core, your environment is likely using Python 3.14 without a prebuilt wheel and is trying to compile from source.

Use the project pinned runtime instead:

1. Remove the old environment:
   Remove-Item -Recurse -Force .venv
2. Install and select Python 3.12:
   uv python install 3.12
   uv venv --python 3.12
3. Activate and install:
   .venv\Scripts\activate
   uv pip install -r requirements.txt

Optional fallback if you must stay on Python 3.14:

- Install Visual Studio Build Tools with Desktop development with C++ and retry, but this is not recommended for this KB baseline.

## Day 1-2 Delivered Baseline

- Folder scaffold for notes, PDFs, extraction, metadata, scripts, and indexes
- FastAPI skeleton with health and MVP route contracts
- Deterministic ingestion primitives (normalize filename, hash, job tracking)
- Metadata schema and config knobs
- OpenWebUI + FastAPI + Qdrant compose baseline
- OpenAI embedding model set to text-embedding-3-large
