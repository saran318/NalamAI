# NalamAI — Agent Rules & Coordination

This document consolidates the engineering, safety, and ownership rules for all AI coding agents working on NalamAI.

---

## 1. Core Workflow Rules
1. **Inspect before editing:** Always read `PROJECT_OVERVIEW.md`, `PROJECT_STATE.md`, `ARCHITECTURE.md`, and the target source files before making changes. Never assume file paths, counts, or contracts.
2. **Preserve existing working systems:**
   - Do not replace the Flask backend, `ChatService`, or existing `POST /api/chat` / `POST /api/chat/stream` contracts.
   - Do not replace the RAG pipeline (`data_pipeline.pipeline.retrieve.get_context`), embedding model (`paraphrase-multilingual-MiniLM-L12-v2`), or ChromaDB collection (`health_knowledge` at `data_pipeline/data/chroma_store`).
   - Do not introduce a second embedding model, a second vector database, FAISS, or mock RAG.
   - Do not delete or weaken existing tests to make a build pass.
3. **Phase & scope discipline:** Implement only the requested phase/workstream. Do not silently expand scope or refactor unrelated files.
4. **Verification:** Run the relevant test/lint commands after changes and report exact commands and observed results. Update `PROJECT_STATE.md` with completed work, changed files, test outcomes, and remaining issues.

---

## 2. Workstream & File Ownership

| Agent | Workstream | Owned Scope |
|---|---|---|
| **Antigravity** | Voice input (end-to-end) & Data Pipeline rules | Voice input UI (`Nalam_Frontend/`), backend voice endpoint/module, Tamil/English STT integration, and `data_pipeline/` (per `.agents/rules/nalam-ai-data-pipeline.md`) |
| **OpenCode** | Telegram bot (end-to-end) | Telegram webhook/bot handler, token/webhook config, message normalization, `ChatService` reuse, tests |
| **Kilo Code** | WHO ingestion pipeline (end-to-end) | WHO fetcher, HTML extraction/cleaning, chunking, content hashing, safe upsert into `health_knowledge`, CLI & tests |
| **Cline** | Prescription OCR backend (end-to-end) | Upload endpoint, file validation/preprocessing, OCR integration, structured extraction, uncertainty flags, cleanup & tests |
| **Kiro** | Prescription upload & results UI | React upload/capture UI, progress/error states, extracted-field & uncertainty display, verification flow, frontend tests |
| **GitHub Copilot** | Dockerization & VM deployment | Production Dockerfiles, `docker-compose.yml`, reverse proxy/frontend serving, persistent mounts, health checks, deployment/rollback docs, and `data_pipeline/tests/` + `data_pipeline/validation/quick_checks.py` |

### Protected Shared Components
Do not modify these without explicit coordination and approval:
- `backend/run.py`, `backend/app/__init__.py`, `backend/app/config.py`
- `backend/app/routes/chat.py`, `backend/app/services/chat_service.py`, `backend/app/services/chat_fallback_service.py`
- `data_pipeline/pipeline/retrieve.py`, `data_pipeline/data/chroma_store/`
- Shared root docs (`PROJECT_OVERVIEW.md`, `PROJECT_STATE.md`, `ARCHITECTURE.md`, `AGENT_RULES.md`)

---

## 3. Medical Safety & Public Health Accuracy
- **Education only:** Never diagnose, prescribe medication, or recommend starting/stopping/changing dosages.
- **No fabrication:** Never invent medical facts, sources, or citations. Every health record must trace to an approved source (e.g., WHO).
- **Prescription OCR:** Transcription and organization only — never guess unreadable medicine names, strengths, or instructions; mark uncertain fields clearly and instruct users to verify with a qualified healthcare professional or pharmacist.
- **Bilingual parity:** Tamil (UTF-8 Unicode) and English content must preserve the same medical meaning without placeholders or contradictions.

---

## 4. Security & Privacy
- **Never commit secrets:** Keep API keys (`GEMINI_API_KEY_1`, `GEMINI_API_KEY_2`, `GROQ_API_KEY`), bot tokens, and `.env` files out of source control.
- **Validate all inputs & uploads:** Enforce file type, magic-byte/content checks, and size/duration limits; never expose uploaded files via public static URLs.
- **Protect webhooks & logs:** Validate Telegram webhook secret tokens and avoid logging private health queries or prescription data.
- **CORS & HTTPS:** Restrict CORS to intended origins in production and serve public traffic over HTTPS.

---

## 5. Git Rules
- Use separate feature branches/worktrees for parallel work; never force-push, rewrite history, or push directly to `main` without review/approval.
- Do not commit or push unless explicitly requested.
