from app.services.rag_service import retrieve_context
from app.services.chat_fallback_service import generate_response_with_fallback
from app.prompts.health_prompt import build_health_prompt
from app.config import config
import logging

logger = logging.getLogger(__name__)

def process_message(message: str, language: str = "en") -> dict:
    """
    Orchestrates the chat process: RAG retrieval -> Prompt Building -> Fallback Chat Generation
    """
    try:
        # 1. Retrieve context
        rag_result = retrieve_context(query=message, language=language, top_k=config.RAG_TOP_K)
        context = rag_result.get("context", "")
        sources = rag_result.get("sources", [])

        # 2. Build health prompt
        prompt = build_health_prompt(question=message, context=context, language=language)

        # 3. Call Chat Generation (with fallback logic)
        fallback_result = generate_response_with_fallback(prompt=prompt, language=language)
        reply = fallback_result["response"]

        return {
            "reply": reply,
            "lang": language,
            "sources": sources,
            # We can optionally expose provider metadata in the response if needed later
            # "provider": fallback_result["provider"],
            # "is_fallback": fallback_result["is_fallback"]
        }
    except Exception as e:
        logger.error(f"Error processing message: {e}")
        raise RuntimeError(f"Service error during message processing: {str(e)}") from e
