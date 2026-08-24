import os
import json
import faiss
import numpy as np
from typing import List, Dict, Any
from app.services.embedding_service import embed_texts, embed_text
import logging

logger = logging.getLogger(__name__)

class FaissService:
    def __init__(self, index_dir: str = "data/index"):
        self.index_dir = index_dir
        self.index_path = os.path.join(index_dir, "vector.index")
        self.meta_path = os.path.join(index_dir, "metadata.json")
        self.index = None
        self.metadata = []
        self.dimension = 2048 # based on nvidia/llama-nemotron-embed-1b-v2

    def _ensure_dir(self):
        os.makedirs(self.index_dir, exist_ok=True)

    def build_index(self, chunks: List[Dict[str, Any]]):
        """Builds a new index from a list of chunk dictionaries."""
        if not chunks:
            raise ValueError("No chunks provided to build index.")
            
        logger.info(f"Building index for {len(chunks)} chunks...")
        texts = [chunk["text"] for chunk in chunks]
        
        # Generate embeddings (input_type='passage' is the default)
        embeddings = embed_texts(texts, input_type="passage")
        
        # Convert to numpy array of type float32
        vectors = np.array(embeddings, dtype=np.float32)
        
        # Normalize vectors for Cosine Similarity
        faiss.normalize_L2(vectors)
        
        # Create Inner Product index (equivalent to Cosine Similarity for normalized vectors)
        self.index = faiss.IndexFlatIP(self.dimension)
        self.index.add(vectors)
        
        # Store metadata mapping exactly matching the vector indices
        self.metadata = chunks
        logger.info("Index successfully built.")

    def save_index(self):
        """Persists the FAISS index and metadata to disk."""
        if self.index is None:
            raise ValueError("No index to save.")
            
        self._ensure_dir()
        faiss.write_index(self.index, self.index_path)
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(self.metadata, f)
        logger.info(f"Index saved to {self.index_dir}")

    def load_index(self) -> bool:
        """Loads index and metadata from disk if they exist."""
        if os.path.exists(self.index_path) and os.path.exists(self.meta_path):
            self.index = faiss.read_index(self.index_path)
            with open(self.meta_path, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)
            logger.info("Successfully loaded existing FAISS index.")
            return True
        logger.warning("No existing FAISS index found.")
        return False

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Searches the index for the most similar chunks to the query."""
        if self.index is None:
            raise ValueError("Index is not loaded or built.")
            
        # Embed query text (must use input_type='query' for nvidia models)
        query_vector = embed_text(query, input_type="query")
        
        # Convert and normalize
        vec_np = np.array([query_vector], dtype=np.float32)
        faiss.normalize_L2(vec_np)
        
        # Perform search
        distances, indices = self.index.search(vec_np, top_k)
        
        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx != -1 and idx < len(self.metadata):
                chunk = self.metadata[idx].copy()
                chunk["score"] = float(dist)
                results.append(chunk)
                
        return results

# Singleton instance for the service layer
faiss_service = FaissService()
