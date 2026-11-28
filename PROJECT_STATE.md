# NalamAI — Project State

**Last Audited:** 2026-11-28  
**Git Branch:** `main...origin/main`  
**Untracked Files at Audit:** `PROJECT_OVERVIEW.md` (plus newly added `PROJECT_STATE.md`, `AGENT_RULES.md`, `ARCHITECTURE.md`)  
**Current Phase:** Northflank (Flask Backend) + Firebase Hosting (React Frontend) Deployment Ready (Local Config Verified; Ready for Cloud Deploy)

---

## 1. Verified Baseline

### 1.1 Knowledge Base & Vector Store
- **Knowledge Base:** `data_pipeline/data/knowledge_base.json` — **31** disease/topic records (11 original + 20 India-relevant expansion topics).
- **Chunks:** `data_pipeline/data/chunks.json` — **186** chunks (`symptoms`, `prevention`, `when_to_seek_help` in `en` and `ta`; 93 English, 93 Tamil).
- **Vector Store:** ChromaDB persistent store at `data_pipeline/data/chroma_store` (`chroma.sqlite3` + HNSW index).
- **Collection:** `health_knowledge` — **186** records verified via `chromadb.PersistentClient`.
- **Embedding Model:** `paraphrase-multilingual-MiniLM-L12-v2` (`SentenceTransformer`).
- **Retrieval Entry Point:** `data_pipeline.pipeline.retrieve.get_context(user_question: str, top_k: int = 3, language: str = None) -> dict`.

### 1.2 Baseline Test & Lint Results

| Suite | Command | Result | Notes |
|---|---|---|---|
| **Data Pipeline** | `Push-Location data_pipeline; python -m pytest -v` | **70 passed** (86.21s) | Dynamic 31-disease / 186-chunk tests + `test_retrieval.py` re-verified (`16/16` in 46.41s) after Tamil boundary fix. |
| **KB Quick Checks** | `python data_pipeline/validation/quick_checks.py` | **8/8 PASS** | Records, required fields, unique IDs, EN/TA content, Tamil Unicode, WHO/NHS sources, schema consistency. |
| **Bilingual RAG Check** | `scratch/bilingual_rag_check.py` | **62/62 PASS** (`EN=31/31, TA=31/31`) | All 31 diseases retrieve matching `disease_id` and `language` in both EN and TA. |
| **WHO Ingestion CLI (Live)** | `python -m data_pipeline.pipeline.ingest_who` | **31/31 committed** | `updated=31, failed=0, committed=True`; 186 records in `health_knowledge`. |
| **Backend (root)** | `Push-Location backend; python -m pytest -v` | **2 collection errors** | `pytest` tries to collect `backend/test_out.txt` (`UnicodeDecodeError` on `0xff`) and `backend/test_tanglish.py` (executes `process_message()` at import time without `if __name__ == '__main__'`). |
| **Backend (`tests/`)** | `Push-Location backend; python -m pytest tests/ -v; Pop-Location` | **45 passed** (37.23s) | 34 existing + 11 Telegram tests (`test_prescription.py` removed). |
| **Frontend (Lint + Build)** | `Push-Location Nalam_Frontend; npm run lint; npm run build; Pop-Location` | **0 TS errors / Built** (13.04s) | Floating Telegram Icon, 31-disease cards, and mobile responsiveness (`320px–1280px`) intact; Prescription UI removed. |
| **Playwright Responsive Check** | `http://localhost:3000/` across `320, 375, 390, 430, 768, 1024, 1280` | **7/7 PASS** | `overflowX: false`, `tgVisible: true`, `rxVisible: true`, `topicCards: 31`, `modalVisible: true`. |

---

## 2. Identified Bugs & Incomplete Implementations

### 2.1 Frontend (`Nalam_Frontend/`)
1. **TypeScript `tsc --noEmit` fails with 5 errors:**
   - `src/api/chat.ts` lines 42 & 77: `Property 'env' does not exist on type 'ImportMeta'` (missing `vite/client` type reference / `vite-env.d.ts`).
   - `src/components/Hero/Hero.tsx` lines 44, 55, 64: `ease: number[]` is not assignable to `Easing | Easing[]` in `motion` `Variants`.
2. **No frontend test runner:** `Nalam_Frontend/package.json` has `lint` (`tsc --noEmit`), `build`, `dev`, `preview`, `clean`, but no unit/component test script.
3. **Mid-stream error leaves `isStreaming: true`:** In `src/components/Chat/ChatWorkspace.tsx` (lines 156–171), if `sendChatMessageStream` throws after partial text has already been streamed, `catch` returns `prev` unchanged, leaving `isStreaming: true` on that message.
4. **Unused import:** `sendChatMessage` is imported in `src/components/Chat/ChatWorkspace.tsx` (line 25) but unused (`ChatWorkspace` only calls `sendChatMessageStream`).
5. **Unused `onSubmitMessage` prop:** `App.tsx` line 126 passes `onSubmitMessage={() => {}}` as a no-op.

### 2.2 Backend (`backend/`)
1. **Pytest collection failures from root scripts:**
   - `backend/test_tanglish.py` runs `process_message(...)` at module top level on import, causing `pytest` collection at `backend/` root to hit live Gemini/Groq APIs and fail.
   - `backend/test_out.txt` triggers `UnicodeDecodeError` (`0xff` UTF-16 BOM) during `pytest` collection.
2. **Missing `sys.path` setup in `backend/tests/conftest.py`:** `backend/run.py` adds `..` (repo root) to `sys.path`, but `backend/tests/conftest.py` does not, so `python -m pytest tests/` fails with `ModuleNotFoundError: No module named 'data_pipeline'` unless `PYTHONPATH` is set manually.
3. **Default model config mismatches:**
   - `backend/app/config.py` defaults `GEMINI_MODEL` to `"gemini-3.6-flash"` and `GROQ_MODEL` to `"groq/compound"`.
   - `backend/.env.example` sets `GROQ_MODEL=llama3-70b-8192` and labels Gemini as "Fallback" in comments even though Gemini is primary and Groq is fallback.
4. **Duplicate RAG/source-extraction logic:** `backend/app/services/chat_service.py` duplicates the `get_context()` call, `RELEVANCE_THRESHOLD = 32.0` filtering, and regex URL extraction between `process_message` and `process_message_stream`.
5. **Dead/legacy chunker:** `backend/app/utils/chunker.py` is not used by `ChatService` or `data_pipeline` (chunking is handled by `data_pipeline/pipeline/build_chunks.py`).
6. **No tests for `/api/chat/stream`:** `backend/tests/test_api.py` and `test_chat.py` test `POST /api/chat`, but there are no tests for `POST /api/chat/stream` or `process_message_stream`.
7. **Loose CORS & Flask dev server:** `backend/app/__init__.py` calls `CORS(app)` with open origins; `backend/run.py` uses Flask's built-in server (production WSGI server needed for VM deployment).

### 2.3 Data Pipeline (`data_pipeline/`)
1. **Substring keyword matching in `retrieve.py`:** `DISEASE_KEYWORD_MAP` checks `if kw in user_question_lower:`, which can cause false-positive disease ID filters for short keywords like `"tb"`, `"flu"`, `"cold"`, or `"hiv"` inside unrelated words (e.g., `"football"`, `"fluent"`, `"scold"`).
2. **Hardcoded `RELEVANCE_THRESHOLD = 32.0` in `chat_service.py`:** Tightly coupled to L2 distance distributions from `paraphrase-multilingual-MiniLM-L12-v2` in ChromaDB.

---

## 3. Planned Features Status (Not Yet Implemented)
- [x] **WHO Ingestion Pipeline** (`data_pipeline/pipeline/who_ingest/`, `data_pipeline/pipeline/ingest_who.py`, `data_pipeline/data/who_sources.json`, `data_pipeline/tests/test_who_ingestion.py`) — Phase 3 complete (70/70 tests, dry-run verified; live ChromaDB commit not yet run)
- [x] **Telegram Bot** (`backend/app/routes/telegram.py`, `backend/tests/test_telegram.py`, `backend/app/__init__.py`) — Integrated & reviewed (8/8 tests)
- [ ] **Voice Input — Tamil & English** (Phase 3)
- [ ] **Doctor-Prescription Upload & OCR** — **Temporarily removed** (deferred to a future phase). Removed `backend/app/routes/prescription.py`, `backend/app/services/{file_validator,ocr_service,prescription_parser}.py`, `backend/tests/test_prescription.py`, `Nalam_Frontend/src/api/prescription.ts`, `Nalam_Frontend/src/components/Prescription/`, and `pytesseract`/`Pillow`/`OCR_LANGUAGES`. Current application does not provide prescription upload or OCR.
- [x] **Analytics Foundation** (`Nalam_Frontend/src/analytics/analytics.ts`) — Privacy-safe foundation complete (`ANALYTICS_TRANSMISSION_ENABLED = false`)
- [x] **Mobile Responsiveness & Floating Telegram Icon** (`Nalam_Frontend/src/App.tsx`, `ChatWorkspace.tsx`, `FloatingTelegramButton.tsx`, `HealthTopics.tsx`, etc.) — Complete & verified across `320px–1280px`
- [x] **Integration & Regression Testing** (Phase 6) — Backend (`57/57`), Data Pipeline (`70/70`), Frontend (`tsc --noEmit` + `vite build`), and `docker compose config` verified
- [x] **Northflank + Firebase Hosting Deployment Prep** (Phase 7) — `backend/Dockerfile` (dynamic `$PORT`, `HF_HOME`, non-root `nalamai`), `Nalam_Frontend/firebase.json`, public/legal/error pages (`/about`, `/disclaimer`, `/privacy`, `/terms`, `/credits`, `/limits`, `/contact`, `/500`, `/503`, `404`), backend security middleware (`FRONTEND_ORIGINS` exact CORS, rate limiter, 64 KB limit), and `DEPLOYMENT.md` complete (`railway.toml` removed; live cloud deploy not executed)

---

## 4. Next Action
- Review this Phase 0 audit and confirm priorities/open decisions before starting Phase 1 implementation.
