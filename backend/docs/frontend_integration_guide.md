# NalamAI Frontend Integration Guide

This document provides the latest API contract and integration guidelines for the frontend application to communicate with the NalamAI Backend.

## Important Architectural Changes

Please note the following changes from the previous architecture:
- **Vector Database**: We are now using **ChromaDB**, not FAISS.
- **Embeddings**: We are using the **Multilingual SentenceTransformer (`paraphrase-multilingual-MiniLM-L12-v2`)**, not NVIDIA embedding APIs.
- **RAG Implementation**: We are using actual Retrieval-Augmented Generation (RAG) with ChromaDB. The Mock RAG has been removed.
- **Bilingual Processing**: We process natively in both English and Tamil. The "Translation-before-retrieval" step is no longer used, as the multilingual model handles cross-lingual retrieval.
- **AI Providers**: The primary LLM is **Gemini**, with a fallback to **Groq** if Gemini is unavailable.

---

## 1. Chat Endpoint

**URL**: `/api/chat`  
**Method**: `POST`  
**Content-Type**: `application/json`

This endpoint processes user messages and returns a generated health-related response alongside relevant sources.

### Request Body

| Field     | Type   | Required | Description                                                                                          |
|-----------|--------|----------|------------------------------------------------------------------------------------------------------|
| `message` | string | **Yes**  | The user's question or message. Must be non-empty, whitespace-trimmed, and max 2000 characters long. |
| `lang`    | string | No       | The language of the conversation. Allowed values: `"en"` (English), `"ta"` (Tamil). Defaults to `"en"`. |

**Example Request**:
```json
{
  "message": "What are the symptoms of dengue?",
  "lang": "en"
}
```

### Response (200 OK)

The successful response returns the AI's reply, the language used, and any retrieved sources.

| Field     | Type   | Description                                                                                           |
|-----------|--------|-------------------------------------------------------------------------------------------------------|
| `reply`   | string | The generated text response from the AI model (Gemini or Groq fallback).                              |
| `lang`    | string | The language of the response.                                                                         |
| `sources` | array  | A list of source objects (containing `title` and `url`) that were used to build the response context. |

**Example Response**:
```json
{
  "reply": "The symptoms of dengue include high fever, severe headache, severe pain behind the eyes, joint pain, muscle and bone pain, rash, and mild bleeding (e.g., nose or gums bleed, or easy bruising).",
  "lang": "en",
  "sources": [
    {
      "title": "WHO - Dengue and severe dengue",
      "url": "WHO - Dengue and severe dengue"
    }
  ]
}
```

### Errors

#### 400 Bad Request
Occurs when the request payload is malformed or invalid.

**Example**:
```json
{
  "error": "Field 'message' cannot exceed 2000 characters."
}
```

#### 500 Internal Server Error
Occurs when the backend fails to process the request due to an internal issue.

**Example**:
```json
{
  "error": "Unable to process the chat request."
}
```

---

## 2. Health Check Endpoint

**URL**: `/health` (or `/api/health` if mounted under prefix, note: currently the test suite checks `/health`)  
**Method**: `GET`

Used to check if the backend service is running.

**Example Response**:
```json
{
  "status": "healthy"
}
```

## Integration Tips for Frontend Developer

1. **Error Handling**: Always wrap your API calls in `try/catch` and gracefully handle `400` and `500` status codes. Display user-friendly error messages if the backend responds with a 500 error.
2. **Loading States**: Since RAG retrieval and LLM generation take time, ensure you show a clear loading indicator (e.g., typing indicator) while waiting for the `/api/chat` response.
3. **Markdown Rendering**: The `reply` text may contain Markdown (e.g., bolding, bullet points). Ensure the frontend can render standard Markdown.
4. **Citations**: You can display the `sources` as chips or clickable links (if the URL is an actual hyperlink) below the chat response. Currently, `title` and `url` may hold the same string value based on the pipeline's structure.
