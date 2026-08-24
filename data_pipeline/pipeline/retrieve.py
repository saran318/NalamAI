import os
import chromadb
from sentence_transformers import SentenceTransformer

# Module-level variables for lazy loading
_model = None
_collection = None

def _init_resources():
    global _model, _collection
    if _model is None or _collection is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        chroma_store_path = os.path.join(base_dir, 'data', 'chroma_store')
        
        # Initialize the persistent ChromaDB client
        client = chromadb.PersistentClient(path=chroma_store_path)
        _collection = client.get_or_create_collection(name="health_knowledge")
        
        # Load the paraphrase-multilingual-MiniLM-L12-v2 model
        _model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

def get_context(user_question: str, top_k: int = 3) -> dict:
    """
    Embeds the user question and returns the top_k most relevant chunks from ChromaDB.
    """
    if not user_question or not user_question.strip():
        return {"status": "error", "message": "Invalid question provided", "results": []}
        
    try:
        _init_resources()
        
        # Generate vector for the query
        query_vector = _model.encode([user_question], show_progress_bar=False).tolist()
        
        # Query ChromaDB
        db_results = _collection.query(
            query_embeddings=query_vector,
            n_results=top_k
        )
        
        formatted_results = []
        
        # Chroma returns lists of lists (one per query, we only have 1 query)
        if db_results and db_results.get("documents") and db_results["documents"][0]:
            documents = db_results["documents"][0]
            metadatas = db_results["metadatas"][0]
            distances = db_results["distances"][0]
            
            for i in range(len(documents)):
                # Convert distance (L2 by default in Chroma) to a distance score. 
                # Lower distance = better match.
                distance = distances[i]
                metadata = metadatas[i]
                
                formatted_results.append({
                    "text": documents[i],
                    "disease_id": metadata.get("disease_id", ""),
                    "field": metadata.get("field", ""),
                    "language": metadata.get("lang", ""),
                    "source": metadata.get("source", ""),
                    "relevance_score": distance
                })
                
        return {
            "status": "success",
            "results": formatted_results
        }
        
    except Exception as e:
        return {
            "status": "error",
            "message": f"Retrieval failed: {str(e)}",
            "results": []
        }
