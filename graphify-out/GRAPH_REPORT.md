# Graph Report - NalamAI  (2026-08-23)

## Corpus Check
- 37 files · ~7,137 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 131 nodes · 218 edges · 14 communities (12 shown, 2 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 15 edges (avg confidence: 0.8)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4121d4a1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- config.py
- faiss_service.py
- app/__init__.py
- patch
- generate_response_with_fallback
- chat.py
- chunker.py
- NalamAI
- generate_response
- git_push.md
- problem_solutions.md

## God Nodes (most connected - your core abstractions)
1. `generate_response()` - 12 edges
2. `generate_response_with_fallback()` - 11 edges
3. `create_app()` - 8 edges
4. `FaissService` - 8 edges
5. `process_message()` - 7 edges
6. `embed_texts()` - 6 edges
7. `embed_text()` - 6 edges
8. `retrieve_context()` - 6 edges
9. `load_and_chunk_file()` - 6 edges
10. `_configure_runtime()` - 6 edges

## Surprising Connections (you probably didn't know these)
- `test_create_app()` --calls--> `create_app()`  [EXTRACTED]
  backend/tests/test_health.py → backend/app/__init__.py
- `generate_response_with_fallback()` --calls--> `generate_response()`  [EXTRACTED]
  backend/app/services/chat_fallback_service.py → backend/app/services/gemini_service.py
- `generate_response_with_fallback()` --calls--> `generate_response()`  [EXTRACTED]
  backend/app/services/chat_fallback_service.py → backend/app/services/groq_service.py
- `process_message()` --calls--> `generate_response_with_fallback()`  [EXTRACTED]
  backend/app/services/chat_service.py → backend/app/services/chat_fallback_service.py
- `retrieve_context()` --calls--> `generate_response()`  [EXTRACTED]
  backend/app/services/rag_service.py → backend/app/services/gemini_service.py

## Import Cycles
- 3-file cycle: `backend/app/services/__init__.py -> backend/app/services/chat_service.py -> backend/app/services/chat_fallback_service.py -> backend/app/services/__init__.py`

## Communities (14 total, 2 thin omitted)

### Community 0 - "config.py"
Cohesion: 0.25
Nodes (7): Config, build_health_prompt(), Builds the prompt for the health assistant., process_message(), Orchestrates the chat process: RAG retrieval -> Prompt Building -> Fallback…, Retrieves context for a given query. If RAG_MODE is 'mock', returns hardcoded…, retrieve_context()

### Community 1 - "faiss_service.py"
Cohesion: 0.15
Nodes (13): embed_text(), embed_texts(), Generates an embedding for a single text., Generates embeddings for a batch of texts using NVIDIA NIM API. input_type can…, FaissService, Any, Builds a new index from a list of chunk dictionaries., Persists the FAISS index and metadata to disk. (+5 more)

### Community 2 - "app/__init__.py"
Cohesion: 0.26
Nodes (6): create_app(), Flask application factory and setup., Application entry point., client(), fixture, test_create_app()

### Community 3 - "patch"
Cohesion: 0.10
Nodes (10): test_service_error(), test_successful_response_structure(), test_valid_english_request(), test_valid_tamil_request(), test_default_language_when_omitted(), test_service_failure(), test_successful_response_structure(), test_valid_english_request() (+2 more)

### Community 4 - "generate_response_with_fallback"
Cohesion: 0.33
Nodes (8): generate_response_with_fallback(), Orchestrates the chat provider fallback logic. Sequence: 1. Gemini (Key 1) 2.…, fixture, setup_keys(), test_all_fail(), test_fallback_to_gemini_2(), test_fallback_to_groq(), test_primary_gemini_success()

### Community 5 - "chat.py"
Cohesion: 0.19
Nodes (10): chat(), ChatService, health_check(), normalize_language(), Reusable validation helpers for chat requests., Raised when a chat request payload is invalid., validate_chat_payload(), ValidationError (+2 more)

### Community 6 - "chunker.py"
Cohesion: 0.31
Nodes (7): chunk_text(), load_and_chunk_file(), process_documents(), Any, Convenience function to load a JSON file of documents and chunk them., Splits text into chunks of maximum `chunk_size` characters. Uses sentence…, Processes a list of documents and returns a list of chunks with metadata.

### Community 7 - "NalamAI"
Cohesion: 0.40
Nodes (4): API Endpoints, Architecture, NalamAI, Setup

### Community 8 - "generate_response"
Cohesion: 0.47
Nodes (8): generate_response(), Generates a response using the Gemini API. Supports MOCK_MODE for testing…, _configure_runtime(), test_generate_response_handles_empty_or_invalid_provider_response(), test_generate_response_handles_sdk_api_failure(), test_generate_response_in_mock_mode(), test_generate_response_in_real_mode_when_sdk_missing(), test_generate_response_in_real_mode_without_api_key()

## Knowledge Gaps
- **6 isolated node(s):** `Config`, `Git Push Rule`, `Problem Solutions Documentation Rule`, `Architecture`, `Setup` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `generate_response_with_fallback()` connect `generate_response_with_fallback` to `config.py`, `generate_response`, `faiss_service.py`?**
  _High betweenness centrality (0.196) - this node is a cross-community bridge._
- **Why does `generate_response()` connect `generate_response` to `config.py`, `faiss_service.py`, `generate_response_with_fallback`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Why does `process_message()` connect `config.py` to `generate_response_with_fallback`, `chat.py`?**
  _High betweenness centrality (0.088) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `patch` (e.g. with `test_service_error()` and `test_successful_response_structure()`) actually correct?**
  _`patch` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Config`, `Git Push Rule`, `Problem Solutions Documentation Rule` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `faiss_service.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1471861471861472 - nodes in this community are weakly interconnected._
- **Should `patch` be split into smaller, more focused modules?**
  _Cohesion score 0.09846153846153846 - nodes in this community are weakly interconnected._