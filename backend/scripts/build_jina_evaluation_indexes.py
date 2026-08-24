import os
import json
import faiss
import numpy as np
from app.utils.chunker import load_and_chunk_file
from app.services.evaluation.jina_embedding_evaluation import get_jina_embeddings
from dotenv import load_dotenv

load_dotenv()

MODEL_SMALL = os.getenv("JINA_EMBEDDING_MODEL_SMALL", "jina-embeddings-v5-text-small")
MODEL_NANO = os.getenv("JINA_EMBEDDING_MODEL_NANO", "jina-embeddings-v5-text-nano")

DATA_FILE = "data/temp_health_kb.json"

def build_index_for_model(model_name: str, dim: int):
    print(f"\nBuilding FAISS index for {model_name}...")
    
    # 1. Chunk documents exactly as production does
    chunks = load_and_chunk_file(DATA_FILE)
    print(f"Extracted {len(chunks)} chunks.")
    
    texts = [chunk["text"] for chunk in chunks]
    
    # 2. Get Jina Embeddings
    # Use retrieval.passage for documents!
    print("Generating embeddings...")
    res = get_jina_embeddings(texts, model_name, task="retrieval.passage")
    embeddings = res["embeddings"]
    print(f"Latency: {res['latency']:.2f}s, Tokens: {res['tokens']}")
    
    # 3. Create isolated directory
    dir_name = model_name.replace("-", "_")
    output_dir = f"data/evaluation/{dir_name}"
    os.makedirs(output_dir, exist_ok=True)
    
    # 4. Build FAISS index using exact dimensions
    np_embeddings = np.array(embeddings).astype('float32')
    # Normalizing vectors to use inner product (cosine similarity)
    faiss.normalize_L2(np_embeddings)
    index = faiss.IndexFlatIP(dim)
    index.add(np_embeddings)
    
    faiss.write_index(index, os.path.join(output_dir, "vector.index"))
    
    # 5. Save metadata
    with open(os.path.join(output_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=4)
        
    print(f"Successfully saved {model_name} index to {output_dir}/")


if __name__ == "__main__":
    # Small is 1024, Nano is 768 based on live test
    build_index_for_model(MODEL_SMALL, dim=1024)
    build_index_for_model(MODEL_NANO, dim=768)
