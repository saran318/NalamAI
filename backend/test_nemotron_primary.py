import os
from dotenv import load_dotenv

load_dotenv()
os.environ["NVIDIA_EMBEDDING_MODEL"] = "nvidia/llama-nemotron-embed-1b-v2"

from app.config import config
config.NVIDIA_EMBEDDING_MODEL = "nvidia/llama-nemotron-embed-1b-v2"

from app.utils.chunker import load_and_chunk_file
from app.services.faiss_service import FaissService
from app.services.embedding_service import embed_text
import numpy as np
import faiss

TEST_INDEX_DIR = "data/index_nemotron_primary_test"

print("1. Chunking knowledge base...")
chunks = load_and_chunk_file("data/temp_health_kb.json")

print(f"2. Building test index at {TEST_INDEX_DIR} using {config.NVIDIA_EMBEDDING_MODEL}...")
test_faiss = FaissService(index_dir=TEST_INDEX_DIR)
test_faiss.dimension = 2048 # Nemotron dimension
test_faiss.build_index(chunks)

print(f"Index built with dimension: {test_faiss.dimension}")
print(f"Total vectors: {test_faiss.index.ntotal}")

# These are the exact English queries that Gemini translates Tamil/Tanglish queries into.
queries = [
    ("English Dengue", "What are the common symptoms of dengue?"),
    ("Translated Tamil Dengue", "What are the symptoms of dengue fever?"),
    ("English Mosquito", "How can I prevent mosquito bites?"),
    ("Translated Tamil Mosquito", "How to prevent mosquito bites?"),
]

print("\n--- E2E RETRIEVAL TESTING (NEMOTRON WITH TRANSLATION BRIDGE) ---")
for label, query in queries:
    print(f"\n[{label}] Translated Query: '{query}'")
    query_vector = embed_text(query, input_type="query")
    vec_np = np.array([query_vector], dtype=np.float32)
    faiss.normalize_L2(vec_np)
    distances, indices = test_faiss.index.search(vec_np, 5)
    
    for rank, (dist, idx) in enumerate(zip(distances[0], indices[0])):
        if idx == -1: continue
        chunk = test_faiss.metadata[idx]
        title = chunk["metadata"]["title"]
        print(f"  {rank+1}. Score: {float(dist):.4f} | Title: {title} | Preview: {chunk['text'][:50]}...")
