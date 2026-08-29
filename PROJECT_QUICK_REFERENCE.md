# NalamAI - Quick Reference

**Project Name**: NalamAI
**One-line Pitch**: An AI-driven public health chatbot focused on disease awareness and providing verified health information in English and Tamil.

## Problem & Solution
- **Problem**: Access to verified, bilingual (English and Tamil) public health information is limited, and users often receive hallucinated or unverified medical advice.
- **Solution**: NalamAI provides accurate, source-backed health information using a highly specialized Multilingual RAG pipeline that prioritizes medical accuracy over general conversation.

## Technical Architecture
- **Frontend**: React (Vite, TailwindCSS)
- **Backend**: Flask
- **Data Pipeline**: Python-based document processing, chunking, and embedding orchestration.
- **AI Generation Model**: Gemini (Primary) and Groq (Fallback)
- **Embedding Model**: `paraphrase-multilingual-MiniLM-L12-v2` (Multilingual SentenceTransformer)
- **Vector Database**: ChromaDB

## Key Capabilities
- **Supported Languages**: English, Tamil
- **Key Features**: Conversational interface, multilingual support without prior translation, source citations, strict medical hallucination prevention, robust provider fallback mechanism.

## RAG Flow & API
- **API Endpoint**: `POST /api/chat` and `POST /api/chat/stream`
- **RAG Flow**: 
  1. User asks a question.
  2. The query is embedded using `paraphrase-multilingual-MiniLM-L12-v2`.
  3. ChromaDB retrieves the top-K chunks based on L2 distance (relevance threshold <= 32.0).
  4. The relevant chunks and metadata (disease, field, source) are bundled into a prompt.
  5. The prompt is sent to the LLM (Gemini or Groq) to generate an answer.
- **Fallback Flow**: 
  1. Primary Gemini API Key 1 is attempted.
  2. If it fails, Secondary Gemini API Key 2 is attempted.
  3. If both fail, Groq is used as a final fallback.
  4. If Groq fails, a controlled runtime error is raised.

## Differentiators & Future Scope
- **Differentiators**: 
  - Dual-language native retrieval (no translation layer needed).
  - High-availability provider fallback (Gemini → Groq).
  - Built-in strict adherence to public health facts (relevance thresholds to reject out-of-scope queries).
- **Limitations**:
  - The disease list is manually hardcoded in a keyword map.
  - The vector database is file-based (ChromaDB persistent client) instead of a scalable distributed service.
- **Future Scope**: 
  - Dynamic disease identification rather than static keyword mapping.
  - Migration to a managed Vector DB (e.g., Pinecone or Milvus) for scale.
  - Expanded disease topics and additional language support.
