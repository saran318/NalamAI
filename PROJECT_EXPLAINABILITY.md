# NalamAI - Project Explainability Document

## 1. What is NalamAI?
**NalamAI** is a dual-language (English and Tamil) AI-driven public health chatbot focused entirely on disease awareness. 

**The Problem:** Access to verified, bilingual public health information is scarce. When users ask general AI chatbots for health advice, they risk receiving hallucinated (made-up) or unverified medical information, which can be dangerous.
**The Users:** General public, particularly in Tamil Nadu and English-speaking regions, looking for reliable symptom checking, prevention tips, and guidance on when to seek emergency help for common diseases.
**The Difference:** Unlike a normal chatbot that guesses answers based on general internet training data, NalamAI uses a strictly controlled "Retrieval-Augmented Generation" (RAG) architecture. It *must* find a verified public health fact in its local database before it is allowed to answer. If it doesn't know, it refuses to answer, prioritizing medical safety over conversational ability.

## 2. Complete User Journey
Let's trace what happens when a user asks: *"What are the symptoms of dengue?"*

1. **User Input:** The user types the question into the React Frontend and hits send.
2. **Frontend Processing:** The React app validates the question (length, format, selected language) and sends a JSON request to the backend.
3. **API Request:** `POST /api/chat` receives `{"message": "What are the symptoms of dengue?", "lang": "en"}`.
4. **Flask Backend:** Validates the payload structure.
5. **Multilingual Retrieval:** The backend calls the Data Pipeline (`get_context`) to find relevant facts.
6. **Semantic Search (ChromaDB):** The pipeline converts the question into a mathematical vector (embedding) using `paraphrase-multilingual-MiniLM-L12-v2` and searches ChromaDB for the closest matching medical facts with an L2 distance <= 32.0.
7. **Relevant Health Knowledge:** ChromaDB returns chunks of text about Dengue symptoms.
8. **Context Enrichment:** The chunks are appended with metadata (e.g., `[Dengue - Symptoms]`).
9. **AI Prompt Construction:** A strict prompt is built, instructing the AI to answer the question *only* using the retrieved context.
10. **Gemini API:** The prompt is sent to the primary AI, Google Gemini.
11. **Groq Fallback:** If Gemini fails (e.g., rate limit), the request is automatically routed to a secondary Gemini key, and then to Groq (Llama).
12. **Final Response:** The AI generates a safe, factual response.
13. **Source Rendering:** The Flask backend returns the response along with extracted source URLs (e.g., WHO links), which the React Frontend renders as clickable citations.

## 3. Current Architecture
- **React Frontend:** Built with Vite and TailwindCSS. Manages the chat interface, health topic buttons, language toggling, and markdown rendering.
- **Flask Backend:** The central API (`chat.py` and `chat_service.py`) that orchestrates the flow.
- **Data Pipeline:** Python scripts (`build_index.py`, `retrieve.py`) that manage the Vector DB.
- **Knowledge Base:** `knowledge_base.json`, containing verified English and Tamil records for 11 specific diseases.
- **Chunking:** `build_chunks.py` splits the knowledge base into context-enriched paragraphs.
- **Embedding Model:** `paraphrase-multilingual-MiniLM-L12-v2` converts text to vectors.
- **ChromaDB:** A local vector database that stores and queries embeddings using L2 distance.
- **Semantic Retrieval:** Filtering ChromaDB by disease keywords and language, retrieving top-K closest vectors.
- **Context Enrichment:** Prepending disease names and field types to raw text so the AI knows exactly what the text represents.
- **Health Prompt:** A strictly engineered prompt in `health_prompt.py` enforcing no-hallucination rules.
- **Gemini (Primary):** `gemini_service.py` handles generation using the Gemini API.
- **Groq (Fallback):** `groq_service.py` handles generation if Gemini is down.
- **Source Handling:** Source URLs are stored in ChromaDB metadata, extracted during retrieval, and passed explicitly to the frontend.

## 4. RAG Pipeline Explained
**What is RAG?**
Retrieval-Augmented Generation (RAG) is a technique that gives an AI an "open book" to read from before it answers a question. 

**How does NalamAI use RAG?**
Instead of asking Gemini, "What are dengue symptoms?", NalamAI searches its own database first, pulls out the official WHO guidelines for dengue, and tells Gemini: "Read this official WHO document. Now, based *only* on this document, answer the user's question."

**Step-by-Step for "What are the symptoms of dengue?":**
1. **Query:** The question is received.
2. **Embedding:** Converted into a 384-dimensional vector.
3. **Semantic Similarity Search:** Compared against all vectors in ChromaDB.
4. **Top Relevant Chunks:** The 3 closest matching paragraphs are retrieved.
5. **Metadata:** Source links and disease tags are attached.
6. **Context Preparation:** The prompt is assembled.
7. **AI Generation:** The LLM reads the context and summarizes it.
8. **Source-backed Response:** Delivered to the user.

**Why RAG reduces hallucination:** Because the AI is strictly instructed to answer *only* from the provided context. If ChromaDB finds no relevant chunks, the context is empty, and the AI is programmed to say, "I do not have verified information on this topic."

## 5. Multilingual System
NalamAI natively supports **English, Tamil, and Tanglish (mixed-language)** queries.

**The Role of `paraphrase-multilingual-MiniLM-L12-v2`:**
This embedding model is trained on over 50 languages. It places words with similar *meanings* close together in the vector space, regardless of the language. 
- A query for "Dengue fever" (English)
- A query for "டெங்கு காய்ச்சல்" (Tamil)
Both will convert into nearly identical mathematical vectors. 

Therefore, the system **does not need to translate** a Tamil query into English before searching (there is no translation-before-retrieval step). It performs **native semantic search**. The retrieval pipeline also applies a strict `{"lang": language}` filter to ensure Tamil queries only return Tamil chunks.

## 6. AI Fallback System
**Primary:** Google Gemini (using two distinct API keys for redundancy).
**Fallback:** Groq (Llama 3).

**The Flow:**
1. System attempts Gemini Key 1. If successful → Response.
2. If Key 1 hits a rate limit or fails, system attempts Gemini Key 2.
3. If Key 2 fails, system attempts Groq fallback.
4. If Groq fails, the backend triggers a safe 500 error, handled gracefully by the UI.

**Why this improves reliability:** Hackathons and public deployments often suffer from API rate limits. By cascading through multiple keys and entirely different AI providers, NalamAI guarantees near 100% uptime for the chat generation phase.

## 7. Data Pipeline
**Flow:**
`knowledge_base.json` → `build_chunks.py` → `chunks.json` → `build_index.py` (Embeddings) → `ChromaDB` → `retrieve.py` (`get_context()`).

**Metadata Stored in ChromaDB:**
- `disease_id`: (e.g., "dengue")
- `field`: (e.g., "symptoms")
- `lang`: (e.g., "ta" or "en")
- `source`: (e.g., "WHO - https://...")

**relevance_score:**
In ChromaDB, this is the raw L2 distance. **Lower distance indicates a closer match.** NalamAI enforces a hard cutoff (`<= 32.0`). Anything above this distance is discarded as irrelevant.

## 8. Source and Grounding System
**Why ground answers?** In healthcare, unsourced information is dangerous. Users need to know *where* the advice came from.

**Context Enrichment Example:**
`[Dengue - Symptoms]: Avoid mosquito bites by wearing long-sleeved clothing...`

**Why this exists:** It tells the LLM exactly what disease and topic the chunk belongs to. If a chunk just said "Avoid mosquito bites", the LLM might not realize it's related to Dengue. Enrichment guarantees context clarity.

## 9. Safety and Out-of-Scope Handling
- **No Relevant Context:** If ChromaDB returns no chunks under the 32.0 distance threshold, an empty context is passed to the LLM. The system prompt forces the LLM to decline answering.
- **Irrelevant Queries:** Non-health queries (e.g., "Who is the PM of India?") will fail the ChromaDB distance threshold and keyword checks, resulting in a refusal to answer.
- **Medical Uncertainty:** The UI features a persistent "Medical Disclaimer" stating the AI is for awareness only, not diagnosis.
- **Emergency Escalation:** The footer contains an emergency helpline link (108).
- **Limitations:** The system relies on static keyword mapping to identify the disease before filtering, meaning highly abstract symptom descriptions might fail to trigger the right disease filter.

## 10. Current Strengths
- **Native Multilingual Semantic Search:** True Tamil and English support without translation latency.
- **RAG-Grounded Answers:** Zero reliance on the LLM's internal (and potentially hallucinated) memory.
- **Highly Reliable AI Fallback:** Gemini -> Gemini -> Groq architecture.
- **Source Citations:** Every answer provides clickable URLs to official sources.
- **Modular Architecture:** Clean separation of Frontend, Backend, and Data Pipeline.

## 11. Current Limitations
- **Limited Disease Scope:** Currently only supports 11 diseases.
- **Static Knowledge Base:** JSON-based; requires running `build_index.py` manually to update.
- **Keyword Dependence:** While embeddings are used, the initial retrieval filter still relies on a hardcoded keyword map to identify the `disease_id`.
- **Not a Diagnosis System:** Cannot analyze user-specific medical histories.
- **No Image/Voice Support:** Text-only interface.

## 12. Future Scope
*These are recommended future improvements, NOT currently implemented features.*
- **Dynamic Topic Detection:** Replace keyword mapping with an LLM-based intent classifier.
- **More Diseases & Languages:** Expand to all tropical diseases and languages like Hindi, Telugu, etc.
- **Voice Input/Output:** Integrate Web Speech API for rural accessibility.
- **WhatsApp Integration:** Deploy the Flask backend as a WhatsApp bot webhook.
- **Live Health Alerts:** Integrate with Tamil Nadu Health Department APIs for live outbreak warnings.

## 13. Judge Explanation Scripts

**60-Second Explanation:**
"NalamAI is a bilingual public health chatbot designed to combat medical misinformation. Instead of letting an AI guess health advice, we built a Retrieval-Augmented Generation (RAG) pipeline. When a user asks a question in English or Tamil, our system searches a local vector database of verified WHO and government guidelines. It retrieves the exact paragraphs matching the query, attaches the source links, and forces the AI to answer *only* using that retrieved text. We also built a robust fallback system—if our primary Gemini API fails, it instantly falls back to Groq, ensuring 100% uptime during the demo."

**30-Second Explanation:**
"NalamAI is an English and Tamil disease-awareness chatbot that prioritizes medical accuracy over conversational chat. It uses a Multilingual RAG architecture with ChromaDB to fetch verified medical facts before generating an answer. Every response includes official source citations, and it strictly refuses to answer out-of-scope or non-medical questions."

**2-Minute Technical Explanation:**
"NalamAI's architecture separates the UI, API, and Data Pipeline. The frontend is React. The backend is Flask. When a query comes in, it hits our Data Pipeline. We use `paraphrase-multilingual-MiniLM-L12-v2` to create vector embeddings. Because it's multilingual, Tamil and English queries live in the same vector space, allowing native semantic search without a slow translation step. We query ChromaDB using an L2 distance threshold of 32.0 to ensure relevance. The retrieved chunks and source metadata are fed into a strict prompt. We use Gemini as our primary LLM, but we've implemented a cascading fallback to a secondary Gemini key and then to Groq, guaranteeing high availability. The result is a hallucination-resistant, fully cited response."

**5-Minute Deep Technical Explanation:**
*(Combine the 2-minute explanation with Sections 4, 7, and 8 above, emphasizing the context enrichment process, the exact metadata schema in ChromaDB, and the precise prompt engineering used to constrain the LLM).*
