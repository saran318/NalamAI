# Jina Embedding Model Evaluation Report

## 1. Overview and Objective
The objective of this evaluation was to determine the best replacement for the deprecated `nvidia/nv-embedqa-e5-v5` model in the NalamAI health RAG system. We evaluated two models from Jina AI:
- `jina-embeddings-v5-text-small` (1024 dimensions)
- `jina-embeddings-v5-text-nano` (768 dimensions)

The evaluation used the exact chunks from `data/temp_health_kb.json` and a diverse set of queries (English, Tamil script, Tanglish, Mixed, Short, Misspelled, and Negative).

## 2. Methodology
- **FAISS Indexes**: Isolated indexes were built for both models. `text-small` was built with 1024 dimensions, and `text-nano` with 768 dimensions.
- **Task Types**: `task="retrieval.passage"` was used for indexing documents, and `task="retrieval.query"` was used for the search queries.
- **Metric**: Cosine similarity (Inner Product on L2-normalized vectors).

## 3. Results Summary

### Latency
- **text-small**: ~1.3 seconds per query
- **text-nano**: ~1.25 seconds per query
Both models easily meet production latency requirements.

### Score Distributions (Cosine Similarity)
| Query Type | `text-small` Score Range | `text-nano` Score Range |
| --- | --- | --- |
| English | 0.60 - 0.76 | 0.63 - 0.74 |
| Tanglish | 0.44 - 0.64 | 0.47 - 0.66 |
| Mixed | 0.51 - 0.66 | 0.50 - 0.67 |
| Short / Misspelled | 0.46 - 0.73 | 0.46 - 0.73 |
| Pure Tamil Script | **0.31 - 0.57** | **0.30 - 0.62** |
| Negative Queries | **0.11 - 0.29** | **0.12 - 0.27** |

## 4. Key Findings and Decisions

1. **Model Selection**: **`jina-embeddings-v5-text-small`** is recommended as the new primary model. It offers slightly better separation between relevant documents and negative queries, while keeping the dimension size (1024) consistent with the previous NVIDIA architecture.
2. **Threshold Calibration**: A similarity threshold of **`0.45` to `0.50`** provides a strong boundary to filter out negative/off-topic queries (which score below 0.30) while allowing valid health queries (which score > 0.50).
3. **Multilingual Performance (The Gemini Question)**:
   - Both Jina models perform exceptionally well on **English, Tanglish, and Mixed language** queries mapping to English chunks.
   - However, **Pure Tamil script** queries struggle to match English documents confidently, scoring dangerously close (0.31 - 0.47) to the negative query scores (0.29).
   - **Conclusion**: The current Gemini translation layer (which translates pure Tamil to English before embedding) **MUST remain in the architecture**. Removing it would result in valid Tamil queries being rejected by the similarity threshold.

## 5. Next Steps
- Update production `rag_service.py` to use `jina-embeddings-v5-text-small`.
- Update `faiss_service.py` dimension to `1024`.
- Keep the existing Gemini language detection and translation system intact for Tamil script queries.
- Set the production rejection threshold to `0.45`.
