import os
from dotenv import load_dotenv

load_dotenv()
from app.config import config
from app.utils.chunker import load_and_chunk_file
from app.services.faiss_service import faiss_service

print("Chunking knowledge base...")
chunks = load_and_chunk_file("data/temp_health_kb.json")

print(f"Building index at {faiss_service.index_dir} using {config.NVIDIA_EMBEDDING_MODEL} (dim={faiss_service.dimension})...")
faiss_service.build_index(chunks)
faiss_service.save_index()

print("Production index rebuilt successfully!")
