from data_pipeline.pipeline.retrieve import get_context
from app.services.chat_fallback_service import generate_response_with_fallback
from app.prompts.health_prompt import build_health_prompt
from app.config import config
import logging

logger = logging.getLogger(__name__)

# Based on score distributions from ChromaDB (L2 distance):
# English relevant: ~24-25
# Tamil relevant: ~5-6
# Out of scope: > 35
RELEVANCE_THRESHOLD = 32.0  # Lower is better

def process_message(message: str, language: str = "en") -> dict:
    """
    Orchestrates the chat process: RAG retrieval -> Prompt Building -> Fallback Chat Generation
    """
    try:
        # 1. Retrieve context
        rag_result = get_context(user_question=message, top_k=config.RAG_TOP_K, language=language)
        
        relevant_chunks = []
        sources_dict = {}
        
        if rag_result.get("status") == "success":
            for result in rag_result.get("results", []):
                if result.get("relevance_score", 100.0) <= RELEVANCE_THRESHOLD:
                    disease = result.get("disease_id", "Unknown").capitalize()
                    field = result.get("field", "Unknown").capitalize()
                    chunk_text = f"[{disease} - {field}]: {result['text']}"
                    relevant_chunks.append(chunk_text)
                    source_title = result.get("source", "Unknown Source")
                    
                    import re
                    # The source string often contains " - https://..." at the end.
                    # We can use regex to extract the URL.
                    url_match = re.search(r'(https?://[^\s]+)', source_title)
                    if url_match:
                        extracted_url = url_match.group(1)
                        # Remove the URL and any trailing hyphens/spaces to get a clean title
                        clean_title = source_title.replace(extracted_url, '').strip(' -')
                        sources_dict[clean_title] = extracted_url
                    else:
                        sources_dict[source_title] = "#"
        
        context = "\n\n".join(relevant_chunks) if relevant_chunks else ""
        sources = [{"title": title, "url": url} for title, url in sources_dict.items()]

        # 2. Build health prompt
        prompt = build_health_prompt(question=message, context=context, language=language)

        # 3. Call Chat Generation (with fallback logic)
        fallback_result = generate_response_with_fallback(prompt=prompt, language=language)
        reply = fallback_result["response"]

        return {
            "reply": reply,
            "lang": language,
            "sources": sources,
        }
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        raise RuntimeError(f"Service error during message processing: {str(e)}") from e

def process_message_stream(message: str, language: str = "en"):
    """
    Orchestrates the chat process with streaming: RAG retrieval -> Prompt Building -> Fallback Chat Generation (Stream)
    Yields JSON strings ready for SSE.
    """
    import json
    try:
        # 1. Retrieve context
        rag_result = get_context(user_question=message, top_k=config.RAG_TOP_K, language=language)
        
        relevant_chunks = []
        sources_dict = {}
        
        if rag_result.get("status") == "success":
            for result in rag_result.get("results", []):
                if result.get("relevance_score", 100.0) <= RELEVANCE_THRESHOLD:
                    disease = result.get("disease_id", "Unknown").capitalize()
                    field = result.get("field", "Unknown").capitalize()
                    chunk_text = f"[{disease} - {field}]: {result['text']}"
                    relevant_chunks.append(chunk_text)
                    source_title = result.get("source", "Unknown Source")
                    
                    import re
                    url_match = re.search(r'(https?://[^\s]+)', source_title)
                    if url_match:
                        extracted_url = url_match.group(1)
                        clean_title = source_title.replace(extracted_url, '').strip(' -')
                        sources_dict[clean_title] = extracted_url
                    else:
                        sources_dict[source_title] = "#"
        
        context = "\n\n".join(relevant_chunks) if relevant_chunks else ""
        sources = [{"title": title, "url": url} for title, url in sources_dict.items()]

        # Yield sources first
        yield json.dumps({"type": "sources", "sources": sources}) + "\n"

        # 2. Build health prompt
        prompt = build_health_prompt(question=message, context=context, language=language)

        # 3. Call Streaming Chat Generation
        from app.services.chat_fallback_service import generate_response_stream_with_fallback
        stream = generate_response_stream_with_fallback(prompt=prompt, language=language)
        
        for chunk in stream:
            yield json.dumps({"type": "chunk", "content": chunk}) + "\n"

        # 4. Finish stream
        yield json.dumps({"type": "done"}) + "\n"

    except Exception as e:
        logger.error(f"Error processing message stream: {e}")
        yield json.dumps({"type": "error", "error": f"Service error: {str(e)}"}) + "\n"
