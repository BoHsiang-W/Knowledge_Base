## Plan: Personal Knowledge Base with PDF Pipeline

Build a local-first personal knowledge base in the empty `KB` workspace using Markdown as source-of-truth, with an app stack of OpenWebUI (frontend), FastAPI (backend), Qdrant (vector DB), and Claude (LLM). This keeps note ownership local while enabling semantic retrieval and chat over your notes and PDFs.

**Steps**
1. Phase 1 - Foundation (day 1, blocks later phases)
1. Define folder architecture for notes, PDFs, extraction artifacts, metadata, scripts, and indexes.
2. Establish naming conventions for notes and PDFs (stable IDs, date/author/title patterns).
3. Define metadata standards for markdown notes and PDF records (frontmatter/JSON fields, relationship rules).
4. Lock integration contracts between OpenWebUI and FastAPI (auth mode, API routes, response schema, error format).

2. Phase 2 - PDF Ingestion MVP (depends on Phase 1)
1. Design a deterministic intake flow: place files in `pdfs/inbox` -> normalize filename -> move to category folder -> compute file hash.
2. Define extraction logic with fallback: native text extraction first, OCR only if low text density or scan-only pages.
3. Store outputs in `extracted/` as raw text + structured metadata + chunk manifest.
4. Define chunking strategy with citation-safe fields (pdf_id, page, section, chunk_id) so every claim can trace back to source pages.
5. Upsert chunk embeddings and metadata into Qdrant collections with deterministic IDs.
6. Add direct upload flow: OpenWebUI uploads PDF via multipart/form-data to backend endpoint and receives job_id.
7. Add upload validation policy: allow only PDF MIME, enforce file size limits, reject unsafe filenames, and log upload audit fields.
8. Add async ingestion policy: queue upload jobs and process extraction, OCR fallback, chunking, and indexing in background workers.

3. Phase 3 - Search and Retrieval API (parallelizable substeps after Phase 2 schema is stable)
1. Implement FastAPI endpoints for ingestion, indexing status, retrieval, and citation lookup.
2. Implement hybrid retrieval: metadata filters + vector similarity from Qdrant.
3. Add re-ranking and context assembly for Claude prompts with strict citation payloads.
4. Define response contract for OpenWebUI chat rendering: answer text, source list, page anchors, confidence fields.

4. Phase 4 - Workflows and Governance (parallel with Phase 3)
1. Define daily workflow: capture note -> link source -> review inbox -> process PDFs in batch.
2. Define quality checks: duplicate PDF detection by hash, broken-link checks between notes and sources, missing metadata checks.
3. Define backup and versioning split: Git for notes/config/scripts, cloud backup for PDFs, rebuildable indexes excluded from Git.
4. Define API key and secret management for Claude and Qdrant (env vars, local secret store, rotation policy).

5. Phase 5 - Validation and Rollout (depends on Phases 2-4)
1. Run pilot with 10-20 representative PDFs (mix of born-digital and scanned).
2. Validate ingestion success rate, OCR fallback rate, search relevance, and citation traceability.
3. Tune chunk size and indexing fields, then freeze v1 conventions and write operator docs.
4. Validate end-to-end UX in OpenWebUI: upload -> ask -> retrieve -> cite -> inspect source pages.

6. Phase 6 - Deployment Baseline
1. Run FastAPI and Qdrant in local containers for reproducible startup.
2. Connect OpenWebUI to FastAPI retrieval routes and Claude-powered generation route.
3. Define health checks for API, vector store connectivity, and model provider latency.

**Relevant files**
- c:/Users/Test/Desktop/code/KB/README.md — project operating guide, conventions, and workflow.
- c:/Users/Test/Desktop/code/KB/metadata/schema.yaml — canonical metadata schema for notes and PDFs.
- c:/Users/Test/Desktop/code/KB/metadata/config.yaml — extraction/chunking/indexing knobs.
- c:/Users/Test/Desktop/code/KB/scripts/ingest_pdf.py — PDF normalization, extraction, OCR fallback, artifact generation.
- c:/Users/Test/Desktop/code/KB/backend/app/main.py — FastAPI entrypoint and route registration.
- c:/Users/Test/Desktop/code/KB/backend/app/routers/retrieval.py — retrieval and citation endpoints.
- c:/Users/Test/Desktop/code/KB/backend/app/services/qdrant_service.py — Qdrant collection and query logic.
- c:/Users/Test/Desktop/code/KB/backend/app/services/claude_service.py — Claude request shaping and response parsing.
- c:/Users/Test/Desktop/code/KB/backend/app/services/ingestion_service.py — extraction pipeline orchestration.
- c:/Users/Test/Desktop/code/KB/docker-compose.yml — local OpenWebUI + FastAPI + Qdrant stack.
- c:/Users/Test/Desktop/code/KB/.gitignore — ignores generated indexes/artifacts.

**Verification**
1. Structure check: confirm all required directories exist and inbox->processed move rules are followed.
2. Metadata check: validate sample note and sample PDF record against schema.
3. Ingestion test: ingest at least one born-digital PDF and one scanned PDF; confirm raw text + structured JSON + chunks are produced.
4. Retrieval test: run semantic queries via FastAPI and verify Qdrant returns relevant chunks with page references.
5. Traceability test: open a note citation and verify it resolves to a specific PDF and page.
6. LLM test: validate Claude responses are grounded in retrieved chunks and include citation payloads.
7. Frontend integration test: validate OpenWebUI can call backend routes and render citations.
8. Upload test: upload small and large PDFs and verify file type/size validation, job creation, and queue status transitions.
9. OCR policy test: verify OCR fallback triggers only when per-page and document-level thresholds are crossed.
10. Backup test: restore from Git + PDF backup and rebuild vector indexes without data loss.

**Decisions**
- Include scope: local-first personal KB, markdown notes, robust PDF ingestion, Qdrant vector retrieval, Claude grounded answers, reproducible metadata.
- Exclude scope (v1): collaborative editing, multi-tenant auth, public website publishing.
- Assumptions: Windows environment, single-user ownership, offline-first preference.

**Stack Lock**
1. Frontend: OpenWebUI.
2. Backend: FastAPI.
3. Vector DB: Qdrant.
4. LLM: Claude.

**Core API Surface (MVP)**
1. POST /upload/pdf: accept multipart PDF upload, validate file policy, store in inbox, and return job_id.
2. POST /ingest/pdf: accept PDF metadata or path and trigger extraction/chunking/indexing.
3. GET /ingest/status/{job_id}: return processing status and errors.
4. POST /retrieve: accept user query + filters and return top-k chunks.
5. POST /chat: retrieve context, call Claude, and return answer + citations.
6. GET /source/{pdf_id}/page/{page}: return source metadata for citation inspection.

**Environment Variables (MVP)**
1. ANTHROPIC_API_KEY
2. CLAUDE_MODEL
3. QDRANT_URL
4. QDRANT_API_KEY
5. KB_ROOT_PATH
6. PDF_INBOX_PATH
7. MAX_UPLOAD_MB
8. ALLOWED_MIME_TYPES
9. OCR_ENABLED
10. OCR_LANGS
11. OCR_MIN_CHARS_PER_PAGE
12. OCR_FALLBACK_PAGE_RATIO
13. INGESTION_QUEUE_BACKEND

**Further Considerations**
1. PDF language mix: if many Chinese scans exist, OCR language packs should be configured early to avoid poor extraction quality.
2. Taxonomy depth: start with shallow topic folders and rely on tags/links; avoid deep hierarchies in v1.
3. Semantic search timing: add embeddings only after FTS quality is acceptable and metadata discipline is stable.

**OUR PLAN - PDF Text Extraction and OCR Fallback**
1. Extract native text first for every PDF and only run OCR when quality thresholds indicate scan-dominant pages.
2. Measure per-page text density and document-level low-text ratio before OCR decision.
3. Trigger OCR fallback when page chars are below threshold or low-text page ratio exceeds policy.
4. Run OCR only on flagged pages and preserve native extraction for readable pages.
5. Output normalized artifacts: full text, structured metadata with OCR audit fields, and citation-safe chunks.
6. Perform pre-embedding cleanup to remove repeated headers/footers and normalize whitespace without losing page boundaries.
7. Enforce page-traceable chunk payloads so every answer citation maps to pdf_id plus page.

**Execution Plan (Day 1-7)**
1. Day 1 - Project Bootstrap
1. Create project folders for backend, scripts, metadata, notes, pdfs, extracted, and indexes.
2. Initialize FastAPI app skeleton, basic router structure, and environment loading.
3. Add docker compose baseline for Qdrant and OpenWebUI.
4. Define initial readme setup commands and local run sequence.
5. Deliverables: bootable backend app, docker compose file, folder skeleton, readme start section.
6. Done criteria: FastAPI health endpoint returns success and Qdrant container is reachable.

2. Day 2 - Schema and Ingestion Contracts
1. Finalize note schema and PDF metadata schema.
2. Implement deterministic PDF naming and hash generation rules.
3. Implement intake manifest model and job status model for ingestion tracking.
4. Add API contract docs for ingest and status routes.
5. Deliverables: schema files, ingestion contract models, route stubs for ingest and status.
6. Done criteria: sample metadata validates and ingest request payload passes schema checks.

3. Day 3 - PDF Extraction Pipeline
1. Implement extraction flow: detect text PDF first, OCR fallback for scan dominant pages.
2. Persist extraction outputs into raw text and structured JSON.
3. Implement chunking with stable chunk ids and page level references.
4. Add failure classification for common extraction errors.
5. Deliverables: working ingestion service, extracted artifacts, chunk manifest output.
6. Done criteria: one born digital PDF and one scanned PDF both produce complete extraction outputs.

4. Day 4 - Embeddings and Qdrant Indexing
1. Create Qdrant collection design including vector dimension, payload fields, and indexes.
2. Implement embedding generation and deterministic upsert logic.
3. Add reindex support for selected documents and full rebuild mode.
4. Add query filters by tags, date range, and source type.
5. Deliverables: Qdrant service, indexing task flow, collection bootstrap script.
6. Done criteria: chunks are queryable in Qdrant with metadata filters and source page payload.

5. Day 5 - Retrieval and Claude Answering
1. Implement retrieve endpoint to return top k chunks with score and source fields.
2. Implement chat endpoint that assembles context and calls Claude.
3. Enforce grounded response policy: answer only from retrieved context with citations.
4. Add response schema containing answer, citations, and confidence indicators.
5. Deliverables: retrieve route, chat route, Claude service integration.
6. Done criteria: semantic queries return relevant chunks and Claude output includes valid citations.

6. Day 6 - OpenWebUI Integration and UX
1. Wire OpenWebUI to backend retrieval and chat routes.
2. Render citation cards with pdf id, page, and snippet preview.
3. Add simple conversation presets for common knowledge tasks.
4. Validate latency and error handling for API and model timeouts.
5. Deliverables: end to end chat flow in OpenWebUI with citation rendering.
6. Done criteria: user can ask a question and inspect source references from the same UI flow.

7. Day 7 - Hardening, QA, and Release Cut
1. Add automated smoke tests for ingest, retrieve, and chat endpoints.
2. Run pilot corpus and collect precision notes for top queries.
3. Tune chunk size, top k, and prompt format for better grounded responses.
4. Finalize backup, restore, and operational runbook.
5. Deliverables: test checklist, tuned config, release ready v1 runbook.
6. Done criteria: all critical flows pass, restore test succeeds, and v1 is ready for daily use.

**Weekly Output Checklist**
1. Backend API online with documented routes.
2. PDF ingestion stable for both digital and scanned files.
3. Qdrant retrieval with metadata filtering and page traceability.
4. Claude grounded answers with explicit citations.
5. OpenWebUI integrated end to end.
6. Backup and restore process verified.
