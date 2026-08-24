from app.config import config
import logging
from app.services.faiss_service import faiss_service
from app.services.gemini_service import generate_response

logger = logging.getLogger(__name__)

# Configurable threshold for cosine similarity
# Based on phase 8.4 observed scores (approx 0.45-0.55 for relevant matches)
RELEVANCE_THRESHOLD = 0.40

def retrieve_context(query: str, language: str = "en", top_k: int = 5) -> dict:
    """
    Retrieves context for a given query.
    If RAG_MODE is 'mock', returns hardcoded mock context.
    If RAG_MODE is 'real', uses FAISS semantic search.
    Translates non-English queries to English for better embedding matches.
    """
    if config.RAG_MODE == "mock":
        return {
            "context": "This is mock relevant health information retrieved from the system. It highlights the importance of consulting a doctor for severe symptoms and maintaining a healthy lifestyle.",
            "sources": [{"title": "Mock Health Guide", "url": "#"}]
        }

    # Real RAG Mode
    try:
        search_query = query
        if language != "en":
            # Translate query to English for FAISS retrieval
            translation_prompt = f"Translate the following text to English for search retrieval. Return ONLY the English translation, no extra words:\n\n{query}"
            search_query = generate_response(translation_prompt, language="en").strip()
            logger.info(f"Translated search query: {search_query}")

        results = faiss_service.search(search_query, top_k=top_k)
        
        relevant_chunks = []
        sources_dict = {} # Use dict to deduplicate sources by title

        for result in results:
            if result.get("score", 0.0) >= RELEVANCE_THRESHOLD:
                relevant_chunks.append(result["text"])
                
                meta = result["metadata"]
                source_title = meta.get("title", "Unknown Source")
                source_url = meta.get("source", "#")
                
                # Deduplicate by title
                sources_dict[source_title] = source_url

        if not relevant_chunks:
            return {
                "context": "",
                "sources": []
            }

        context_string = "\n\n".join(relevant_chunks)
        sources_list = [{"title": title, "url": url} for title, url in sources_dict.items()]

        return {
            "context": context_string,
            "sources": sources_list
        }

    except Exception as e:
        logger.error(f"Error during FAISS RAG retrieval: {e}")
        # Return empty context gracefully instead of crashing the chat flow
        return {
            "context": "",
            "sources": []
        }
