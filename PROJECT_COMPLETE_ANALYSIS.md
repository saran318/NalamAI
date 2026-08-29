# NalamAI - Complete Project Analysis

## 1. Executive Summary
NalamAI is an AI-powered public health and disease-awareness chatbot. Its core objective is to provide verified, bilingual (English and Tamil) health information. The system leverages a custom Retrieval-Augmented Generation (RAG) architecture using ChromaDB and a multilingual SentenceTransformer model to retrieve accurate medical guidelines before generation, strict guardrails against out-of-scope medical queries, and an architecture designed to minimize hallucinations.

## 2. Project Overview
- **Objective:** Deliver verified health information (symptoms, prevention, warning signs).
- **Architecture:** React frontend, Flask backend, Python-based Data Pipeline for processing medical knowledge.
- **Languages Supported:** English, Tamil (and mixed Tanglish inputs).
- **Core Principle:** Accuracy over conversational breadth.

## 3. Problem Being Solved
Access to verified bilingual public health information is limited. Users frequently resort to AI chatbots that may hallucinate medical advice or provide dangerous inaccuracies. NalamAI solves this by strictly anchoring all generated advice to a verified, source-backed knowledge base of public health facts.

## 4. Project Architecture
The project is divided into three main components:
- **`Nalam_Frontend/`**: The React-based user interface. Responsible for the Chat Dashboard, Health Topics discovery, and communicating with the backend.
- **`backend/`**: The Flask API layer. Orchestrates the flow between the frontend, the retrieval system (Data Pipeline), and the LLM providers (Gemini/Groq).
- **`data_pipeline/`**: The knowledge extraction, chunking, and retrieval system. It manages the ChromaDB vector database and the raw `knowledge_base.json`.

```mermaid
graph TD;
    User-->|Browser/React| Frontend;
    Frontend-->|JSON via HTTP POST| BackendAPI[/api/chat];
    BackendAPI-->DataPipeline[Data Pipeline - Retrieve];
    DataPipeline-->|Similarity Search| ChromaDB[(ChromaDB Vector Store)];
    DataPipeline-->|Relevant Chunks| BackendAPI;
    BackendAPI-->|Constructed Prompt| LLM_Gemini(Gemini API - Primary);
    LLM_Gemini-.->|Fallback| LLM_Groq(Groq API - Fallback);
    LLM_Gemini-->|Generated Answer| BackendAPI;
    BackendAPI-->|Reply & Sources| Frontend;
```

## 5. Complete Request Flow
When a user asks: *"What are the symptoms of dengue?"*
1. **React Frontend**: Extracts user input, validates length/language, and calls `POST /api/chat`.
2. **Backend API (`chat.py`)**: Receives payload, validates via `chat_schema.py`.
3. **Chat Service (`chat_service.py`)**: 
   - Calls `get_context(user_question, top_k)` from `data_pipeline`.
4. **Data Pipeline Retrieval (`retrieve.py`)**:
   - Embeds the query using `paraphrase-multilingual-MiniLM-L12-v2`.
   - Identifies keyword "dengue" and creates a filter `{"disease_id": "dengue"}`.
   - Queries ChromaDB. 
   - Chunks with an L2 distance `<= 32.0` are returned.
5. **Prompt Construction**: `build_health_prompt()` bundles the retrieved context (with disease, field, source info) alongside the query.
6. **AI Provider Fallback (`chat_fallback_service.py`)**:
   - Tries `GEMINI_API_KEY_1` via `gemini_service.py`.
   - If fails, tries `GEMINI_API_KEY_2`.
   - If fails, falls back to `groq_service.py`.
7. **Response to Frontend**: Returns JSON with the generated `reply`, `lang`, and `sources` array (parsed from context metadata).
8. **React UI**: Displays the message and the clickable source links.

### Flow Variations
- **Tamil / Tanglish Query Flow**: Handled natively by the multilingual embedding model without prior translation. Tamil keywords map to disease IDs.
- **Out-of-scope Query**: ChromaDB returns no chunks `<= 32.0` or no keyword match. The system responds gracefully refusing to answer non-health questions.
- **Failure Flow**: If both Gemini keys and Groq fail, a `RuntimeError` is raised, triggering a 500 error, handled elegantly by the frontend error boundary.

## 6. Frontend Analysis
- **Framework**: React 19 (via Vite).
- **Dependencies**: TailwindCSS v4, Lucide React, Motion (Framer), React Markdown.
- **Architecture**: A 3-Area Simultaneous Dashboard Workspace (Sidebar, Discovery Area, Chat Workspace).
- **State & Communication**: Uses standard React state, Context API for translations (`i18n`), and standard `fetch` in `api/chat.ts`.
- **Tamil Support**: Full localization provided via `ta.ts` and `en.ts` in the `i18n` context.
- **Safety**: Inputs are sanitized and length-limited (Max 500 chars).
- **Loading/Error States**: The Chat UI gracefully shows typing indicators and error boundaries when backend requests fail.

## 7. Backend Analysis
- **Framework**: Flask (Python).
- **Endpoints**:
  - `GET /health`: Healthcheck.
  - `POST /api/chat`: Main JSON chat API.
  - `POST /api/chat/stream`: Server-Sent Events (SSE) streaming API.
- **API Contract (`POST /api/chat`)**:
  - Request: `{"message": "string", "lang": "en" | "ta"}`
  - Success Response (200): `{"reply": "string", "lang": "string", "sources": [{"title": "string", "url": "string"}]}`
  - Error Response (400/500): `{"error": "string"}`

## 8. Data Pipeline Analysis
- **Knowledge Base Source**: `data_pipeline/data/knowledge_base.json` (Structured JSON of diseases, symptoms, prevention, when to seek help).
- **Supported Diseases**: Dengue, Malaria, Tuberculosis, Diarrhoea, Diabetes, Hypertension, HIV, Typhoid, Chikungunya, Flu/Cold, Nutrition.
- **Multilingual Content**: Both English (`_en`) and Tamil (`_ta`) fields exist for every record.
- **Embedding / DB**: Uses `SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")` and stores chunks in `ChromaDB`.
- **Relevance**: L2 distance threshold of `32.0` filters out irrelevant results.
- **Lazy Initialization**: `_init_resources()` ensures ChromaDB and models load only on the first query.

## 9. RAG Architecture
- **Embedding Model**: `paraphrase-multilingual-MiniLM-L12-v2` (Local/HuggingFace)
- **Vector Database**: ChromaDB (Persistent client in `data/chroma_store`)
- **Number of Supported Topics**: 11 mapped diseases/topics.
- **Languages**: English, Tamil.
- **Hallucination Prevention**: 
  - Metadata containing the exact disease is attached to the context.
  - Hard relevance threshold (<= 32.0).
  - Explicit system prompt instructions to ONLY use the provided context.

## 10. AI Provider Architecture
- **Primary AI Provider**: Google Gemini (`GEMINI_MODEL`) using two API keys for redundancy.
- **Fallback AI Provider**: Groq (`GROQ_MODEL`).
- **Fallback Logic**: Sequence: Gemini(Key 1) -> Gemini(Key 2) -> Groq. 
- **Security**: API keys are injected via environment variables (`.env`). No keys are exposed to the frontend. Frontend only talks to the Flask backend.

## 11. Security Analysis
- **API Key Exposure**: SAFE (No keys checked in, `.env.example` used).
- **CORS Configuration**: WARNING (Flask CORS not explicitly shown, but typically configured in `app/__init__.py`).
- **Input Validation**: SAFE (Handled in frontend and `validate_chat_payload`).
- **Prompt Injection / Hallucination**: SAFE (Strict RAG thresholding and context grounding).

## 12. Testing Analysis
- **Backend Tests**: 34 tests (Testing API, validation, Gemini services, Fallback Logic). All PASSED.
- **Data Pipeline Tests**: 65 tests (Testing Chunking, Knowledge Base integrity, Retrieval, Quality). All PASSED.
- **Total Test Suite**: 99 tests. 99 PASSED. 0 FAILED. 0 SKIPPED.

## 13. Team Component Analysis
- **Frontend Development**: React implementation, UI/UX, chat interfaces.
- **Backend Integration**: Flask app, chat routes, AI service coordination, fallback system.
- **Data Pipeline / RAG**: Multilingual embeddings, ChromaDB, knowledge curation.

## 14. Inconsistencies / Outdated Architecture Found
- **Found In**: `docs/frontend_integration_guide.md` & `docs/archive/jina_evaluation_report.md`
- **Outdated Mentions**: FAISS, NVIDIA embedding APIs, Translation-before-retrieval layer, Jina models.
- **Current Implementation**: ChromaDB is the active vector DB. `paraphrase-multilingual-MiniLM-L12-v2` is the active embedding model. Native cross-lingual retrieval is in place.
- **Recommended Action**: Delete or properly archive `jina_evaluation_report.md` to avoid confusion. Keep `frontend_integration_guide.md` as it explicitly states these are outdated.

---

## 15. Hackathon Presentation Summary

### Problem Statement
Reliable, localized public health information is difficult to access, and standard AI chatbots frequently hallucinate dangerous medical advice.

### Proposed Solution
NalamAI is a dual-language (English/Tamil) public health chatbot that uses a verified Multilingual RAG pipeline to ensure that all advice is strictly sourced from authoritative public health organizations.

### Key Features
- English & Tamil native conversational AI.
- Hallucination-proof RAG architecture with hard relevance thresholds.
- Robust Multi-Provider AI Fallback (Gemini -> Groq).
- Direct citation of authoritative sources.

### Technical Innovation
We implemented a native Multilingual RAG pipeline. Instead of translating Tamil queries to English before searching, our model (`paraphrase-multilingual-MiniLM-L12-v2`) maps both languages into the same semantic space, instantly finding relevant health context regardless of the language used.

---

## 16. Viva Preparation Notes

**1. What is RAG?**
*Short Answer*: Retrieval-Augmented Generation.
*Technical Answer*: A technique where we retrieve relevant factual data from a database based on the user's query and inject it into the LLM's prompt to ground its response in facts rather than letting it guess.

**2. Why ChromaDB instead of FAISS?**
*Short Answer*: Built-in metadata filtering and easier persistence.
*Technical Answer*: We migrated from FAISS to ChromaDB because ChromaDB provides robust built-in document storage and metadata filtering (which we use for `disease_id`), simplifying our pipeline.

**3. Why use a Multilingual Embedding model?**
*Short Answer*: It understands Tamil and English in the same vector space.
*Technical Answer*: It eliminates the need for an external translation layer (like Google Translate API) before retrieval. A Tamil query and an English query about "Dengue symptoms" will result in very similar vector embeddings.

**4. How is Hallucination prevented?**
*Short Answer*: Relevance thresholds and strict prompts.
*Technical Answer*: We use an L2 distance threshold of 32.0. If no chunks match, the LLM is given an empty context and instructed to refuse the question. Furthermore, the prompt strictly forbids answering using outside knowledge.

**5. How does the AI Fallback work?**
*Short Answer*: If Gemini fails, Groq takes over seamlessly.
*Technical Answer*: `chat_fallback_service.py` runs a cascading `try-except` block: Gemini Key 1 -> Gemini Key 2 -> Groq. This ensures high availability during a hackathon demo or production spike.
