# NalamAI — Verified Architecture

**Status:** Verified against repository source code on 2026-11-28.

---

## 1. High-Level System Overview

```text
React Frontend (Nalam_Frontend, Vite + React 19 + TS)
   │  POST /api/chat/stream (SSE)  [or POST /api/chat]
   ▼
Flask Backend (backend/run.py -> backend/app/)
   ├── routes/health.py       (GET /health)
   ├── routes/chat.py         (POST /api/chat, POST /api/chat/stream)
   ├── schemas/chat_schema.py (validate_chat_payload)
   ├── services/chat_service.py
   │      ├── 1. RAG Retrieval -> data_pipeline.pipeline.retrieve.get_context()
   │      │         └── ChromaDB (data_pipeline/data/chroma_store, "health_knowledge")
   │      │         └── SentenceTransformer ("paraphrase-multilingual-MiniLM-L12-v2")
   │      ├── 2. Prompt Builder -> prompts/health_prompt.py (build_health_prompt)
   │      └── 3. LLM Generation -> services/chat_fallback_service.py
   │                ├── 1st: Gemini Key 1 (gemini_service.py)
   │                ├── 2nd: Gemini Key 2 (gemini_service.py)
   │                └── 3rd: Groq REST API (groq_service.py)
```

---

## 2. Frontend-to-Backend Chat Flow

1. **User Input (`Nalam_Frontend/src/App.tsx` -> `ChatWorkspace.tsx`):**
   - User selects a quick question, health topic, saved question, or types directly into `ChatWorkspace`.
   - Active UI language (`"en"` or `"ta"`) is provided by `LanguageContext` (`src/i18n/LanguageContext.tsx`).
2. **Client Validation & Request (`src/api/chat.ts`):**
   - `ChatWorkspace.triggerAiResponse` calls `sendChatMessageStream(payload, onChunk, onSources, onDone)`. *(Note: `sendChatMessage` for non-streaming `POST /api/chat` also exists in `src/api/chat.ts` but is not currently called by `ChatWorkspace`.)*
   - `validateChatPayload` checks non-empty message, `<= 2000` chars, and `lang` in `["en", "ta"]`.
   - Sends `POST ${VITE_API_BASE_URL || 'http://localhost:5000'}/api/chat/stream` with JSON `{ message, lang }`.
3. **SSE Stream Parsing (`src/api/chat.ts`):**
   - Reads `response.body.getReader()` line-by-line for `data: <json>` events:
     - `type: "sources"` -> updates message `sources`
     - `type: "chunk"` -> appends `content` to the streaming AI message
     - `type: "error"` -> throws Error to show retryable error state
     - `type: "done"` -> sets `isStreaming: false`

---

## 3. Backend Request & `ChatService` -> RAG Flow

1. **App Startup (`backend/run.py` & `backend/app/__init__.py`):**
   - `run.py` loads `.env` via `dotenv`, inserts `backend/..` (repo root) into `sys.path` so `data_pipeline` is importable, and calls `create_app()`.
   - `create_app()` enables `CORS(app)`, preloads the embedding model/ChromaDB via `get_context("warmup", top_k=1)`, and registers `health_bp` and `chat_bp`.
2. **Route Handling (`backend/app/routes/chat.py`):**
   - `POST /api/chat`: validates JSON via `validate_chat_payload(payload)`, calls `ChatService.process_message(validated["message"], validated["lang"])`, returns `200` JSON `{ reply, lang, sources }`.
   - `POST /api/chat/stream`: validates JSON, streams SSE events from `process_message_stream(validated["message"], validated["lang"])`.
3. **RAG Retrieval (`backend/app/services/chat_service.py` -> `data_pipeline/pipeline/retrieve.py`):**
   - `chat_service.py` calls `get_context(user_question=message, top_k=config.RAG_TOP_K, language=language)` (default `RAG_TOP_K = 5`).
   - `retrieve.py` lazily initializes (`_init_resources()`):
     - **ChromaDB Path:** `data_pipeline/data/chroma_store` (`chromadb.PersistentClient`)
     - **Collection:** `health_knowledge` (currently **66** records)
     - **Embedding Model:** `SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")`
   - `retrieve.py` encodes the query, applies optional metadata `where` filters (`lang` and `disease_id` matched via `DISEASE_KEYWORD_MAP`), queries `_collection.query(...)`, and returns `relevance_score` (L2 distance; lower is better).
   - `chat_service.py` filters results with `relevance_score <= RELEVANCE_THRESHOLD` (`32.0`), formats `[Disease - Field]: text` context chunks, and extracts source titles/URLs via regex.
4. **Prompting & LLM Fallback (`prompts/health_prompt.py` & `services/chat_fallback_service.py`):**
   - `build_health_prompt(question, context, language)` builds the English or Tamil grounded system/user prompt.
   - `generate_response_with_fallback` / `generate_response_stream_with_fallback` tries:
     1. `gemini_service` with `GEMINI_API_KEY_1` (`config.GEMINI_MODEL`, default `gemini-3.6-flash`, using `google-genai`)
     2. `gemini_service` with `GEMINI_API_KEY_2` (if configured)
     3. `groq_service` with `GROQ_API_KEY` (`config.GROQ_MODEL`, default `groq/compound`, via `https://api.groq.com/openai/v1/chat/completions`)
   - Supports `MOCK_MODE=true` in both `gemini_service.py` and `groq_service.py`.

---

## 4. Data Pipeline Architecture (`data_pipeline/`)

- **Source Data:** `data_pipeline/data/knowledge_base.json` (11 curated WHO-derived disease/topic records, bilingual `en` + `ta`).
- **Chunking:** `data_pipeline/pipeline/build_chunks.py` transforms each record into 6 chunks (`symptoms`, `prevention`, `when_to_seek_help` × `en`, `ta`) with a localized context prefix, outputting `data_pipeline/data/chunks.json` (66 chunks).
- **Indexing:** `data_pipeline/pipeline/build_index.py` encodes `chunks.json` with `paraphrase-multilingual-MiniLM-L12-v2` and upserts deterministic IDs (`{disease_id}_{lang}_{field}`) into `health_knowledge` at `data_pipeline/data/chroma_store`.
- **Validation:** `data_pipeline/validation/quick_checks.py` + 65 `pytest` tests in `data_pipeline/tests/`.
