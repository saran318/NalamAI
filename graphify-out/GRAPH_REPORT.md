# Graph Report - NalamAI  (2026-08-24)

## Corpus Check
- 50 files · ~13,944 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 266 nodes · 326 edges · 25 communities (17 shown, 8 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 12 edges (avg confidence: 0.8)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c94441f6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- chat_service.py
- NalamAI Data Pipeline — Workspace Rules
- app/__init__.py
- patch
- TestBuildIndex
- chat.py
- process_documents
- NalamAI
- generate_response
- git_push.md
- problem_solutions.md
- TestRetrievalContract
- TestChunksContract
- TestKnowledgeBase
- NalamAI Frontend Integration Guide
- TestKnowledgeBaseQuality
- Jina Embedding Model Evaluation Report
- quick_checks.py
- data_pipeline/README.md

## God Nodes (most connected - your core abstractions)
1. `NalamAI Data Pipeline — Workspace Rules` - 20 edges
2. `TestBuildIndex` - 18 edges
3. `TestRetrievalContract` - 18 edges
4. `TestChunksContract` - 16 edges
5. `TestKnowledgeBase` - 14 edges
6. `generate_response_with_fallback()` - 11 edges
7. `generate_response()` - 10 edges
8. `create_app()` - 9 edges
9. `process_message()` - 9 edges
10. `TestKnowledgeBaseQuality` - 9 edges

## Surprising Connections (you probably didn't know these)
- `process_message()` --calls--> `get_context()`  [EXTRACTED]
  backend/app/services/chat_service.py → data_pipeline/pipeline/retrieve.py
- `test_create_app()` --calls--> `create_app()`  [EXTRACTED]
  backend/tests/test_health.py → backend/app/__init__.py
- `generate_response_with_fallback()` --calls--> `generate_response()`  [EXTRACTED]
  backend/app/services/chat_fallback_service.py → backend/app/services/gemini_service.py
- `generate_response_with_fallback()` --calls--> `generate_response()`  [EXTRACTED]
  backend/app/services/chat_fallback_service.py → backend/app/services/groq_service.py
- `process_message()` --calls--> `generate_response_with_fallback()`  [EXTRACTED]
  backend/app/services/chat_service.py → backend/app/services/chat_fallback_service.py

## Import Cycles
- 3-file cycle: `backend/app/services/__init__.py -> backend/app/services/chat_service.py -> backend/app/services/chat_fallback_service.py -> backend/app/services/__init__.py`

## Communities (25 total, 8 thin omitted)

### Community 0 - "chat_service.py"
Cohesion: 0.21
Nodes (7): build_health_prompt(), Builds the prompt for the health assistant., process_message(), Orchestrates the chat process: RAG retrieval -> Prompt Building -> Fallback…, get_context(), _init_resources(), Embeds the user question and returns the top_k most relevant chunks from…

### Community 1 - "NalamAI Data Pipeline — Workspace Rules"
Cohesion: 0.06
Nodes (31): 10. Secrets and Sensitive Data, 11. Data Pipeline Architecture, 12. Integration Contract, 13. Parallel AI Development, 14. Safe File Operations, 15. Testing and Verification, 16. Communication Style, 17. Current Development Priority (+23 more)

### Community 2 - "app/__init__.py"
Cohesion: 0.16
Nodes (9): Config, create_app(), Flask application factory and setup., health_check(), Application entry point., client(), fixture, test_create_app() (+1 more)

### Community 3 - "patch"
Cohesion: 0.08
Nodes (18): generate_response_with_fallback(), Orchestrates the chat provider fallback logic. Sequence: 1. Gemini (Key 1) 2.…, test_service_error(), test_successful_response_structure(), test_valid_english_request(), test_valid_tamil_request(), test_default_language_when_omitted(), test_service_failure() (+10 more)

### Community 5 - "chat.py"
Cohesion: 0.16
Nodes (12): chat(), ChatService, normalize_language(), Reusable validation helpers for chat requests., Raised when a chat request payload is invalid., validate_chat_payload(), ValidationError, generate_response() (+4 more)

### Community 6 - "process_documents"
Cohesion: 0.36
Nodes (7): Any, chunk_text(), load_and_chunk_file(), process_documents(), Convenience function to load a JSON file of documents and chunk them., Splits text into chunks of maximum `chunk_size` characters. Uses sentence…, Processes a list of documents and returns a list of chunks with metadata.

### Community 7 - "NalamAI"
Cohesion: 0.40
Nodes (4): API Endpoints, Architecture, NalamAI, Setup

### Community 8 - "generate_response"
Cohesion: 0.42
Nodes (8): generate_response(), Generates a response using the Gemini API. Supports MOCK_MODE for testing…, _configure_runtime(), test_generate_response_handles_empty_or_invalid_provider_response(), test_generate_response_handles_sdk_api_failure(), test_generate_response_in_mock_mode(), test_generate_response_in_real_mode_when_sdk_missing(), test_generate_response_in_real_mode_without_api_key()

### Community 17 - "NalamAI Frontend Integration Guide"
Cohesion: 0.18
Nodes (10): 1. Chat Endpoint, 2. Health Check Endpoint, 400 Bad Request, 500 Internal Server Error, Errors, Important Architectural Changes, Integration Tips for Frontend Developer, NalamAI Frontend Integration Guide (+2 more)

### Community 19 - "Jina Embedding Model Evaluation Report"
Cohesion: 0.22
Nodes (8): 1. Overview and Objective, 2. Methodology, 3. Results Summary, 4. Key Findings and Decisions, 5. Next Steps, Jina Embedding Model Evaluation Report, Latency, Score Distributions (Cosine Similarity)

### Community 20 - "quick_checks.py"
Cohesion: 0.70
Nodes (4): as_pass(), check_all(), load_records(), main()

## Knowledge Gaps
- **47 isolated node(s):** `Config`, `Git Push Rule`, `1. Project Identity`, `Allowed area`, `Do not modify` (+42 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `generate_response_with_fallback()` connect `patch` to `chat_service.py`, `generate_response`, `chat.py`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Why does `process_message()` connect `chat_service.py` to `patch`, `chat.py`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Why does `generate_response()` connect `generate_response` to `chat_service.py`, `patch`, `chat.py`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **What connects `Config`, `Git Push Rule`, `1. Project Identity` to the rest of the system?**
  _47 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `NalamAI Data Pipeline — Workspace Rules` be split into smaller, more focused modules?**
  _Cohesion score 0.0625 - nodes in this community are weakly interconnected._
- **Should `patch` be split into smaller, more focused modules?**
  _Cohesion score 0.08067226890756303 - nodes in this community are weakly interconnected._
- **Should `TestBuildIndex` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._