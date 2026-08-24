# Graph Report - NalamAI  (2026-08-23)

## Corpus Check
- 31 files · ~6,231 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 114 nodes · 167 edges · 14 communities (11 shown, 3 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 5 edges (avg confidence: 0.8)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4121d4a1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- generate_response
- faiss_service.py
- app/__init__.py
- chat.py
- system_audit.py
- NalamAI
- build_health_prompt
- git_push.md
- problem_solutions.md

## God Nodes (most connected - your core abstractions)
1. `generate_response()` - 13 edges
2. `create_app()` - 7 edges
3. `process_message()` - 7 edges
4. `FaissService` - 7 edges
5. `embed_texts()` - 6 edges
6. `retrieve_context()` - 6 edges
7. `_configure_runtime()` - 6 edges
8. `build_health_prompt()` - 5 edges
9. `ValidationError` - 5 edges
10. `validate_chat_payload()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `test_create_app()` --calls--> `create_app()`  [EXTRACTED]
  backend/tests/test_health.py → backend/app/__init__.py
- `process_message()` --calls--> `build_health_prompt()`  [EXTRACTED]
  backend/app/services/chat_service.py → backend/app/prompts/health_prompt.py
- `client()` --calls--> `create_app()`  [EXTRACTED]
  backend/tests/conftest.py → backend/app/__init__.py
- `chat()` --calls--> `validate_chat_payload()`  [EXTRACTED]
  backend/app/routes/chat.py → backend/app/schemas/chat_schema.py
- `process_message()` --calls--> `generate_response()`  [EXTRACTED]
  backend/app/services/chat_service.py → backend/app/services/gemini_service.py

## Import Cycles
- None detected.

## Communities (14 total, 3 thin omitted)

### Community 0 - "generate_response"
Cohesion: 0.25
Nodes (13): Config, process_message(), Orchestrates the chat process: RAG retrieval -> Prompt Building -> Gemini…, generate_response(), Generates a response using the Gemini API. Supports MOCK_MODE for testing…, Retrieves context for a given query. If RAG_MODE is 'mock', returns hardcoded…, retrieve_context(), _configure_runtime() (+5 more)

### Community 1 - "faiss_service.py"
Cohesion: 0.16
Nodes (11): embed_text(), embed_texts(), Generates an embedding for a single text., Generates embeddings for a batch of texts using NVIDIA NIM API. input_type can…, FaissService, Any, Builds a new index from a list of chunk dictionaries., Persists the FAISS index and metadata to disk. (+3 more)

### Community 2 - "app/__init__.py"
Cohesion: 0.18
Nodes (8): create_app(), Flask application factory and setup., health_check(), Application entry point., client(), test_create_app(), fixture, get

### Community 5 - "chat.py"
Cohesion: 0.29
Nodes (8): chat(), ChatService, normalize_language(), Reusable validation helpers for chat requests., Raised when a chat request payload is invalid., validate_chat_payload(), ValidationError, post

### Community 6 - "system_audit.py"
Cohesion: 0.33
Nodes (7): chunk_text(), load_and_chunk_file(), process_documents(), Any, Convenience function to load a JSON file of documents and chunk them., Splits text into chunks of maximum `chunk_size` characters. Uses sentence…, Processes a list of documents and returns a list of chunks with metadata.

### Community 7 - "NalamAI"
Cohesion: 0.40
Nodes (4): API Endpoints, Architecture, NalamAI, Setup

## Knowledge Gaps
- **6 isolated node(s):** `Config`, `Git Push Rule`, `Problem Solutions Documentation Rule`, `Architecture`, `Setup` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **3 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `generate_response()` connect `generate_response` to `faiss_service.py`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Why does `process_message()` connect `generate_response` to `build_health_prompt`, `chat.py`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `ValueError` (e.g. with `embed_texts()` and `.build_index()`) actually correct?**
  _`ValueError` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Config`, `Git Push Rule`, `Problem Solutions Documentation Rule` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._