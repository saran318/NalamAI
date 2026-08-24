import json
import os
import chromadb
from sentence_transformers import SentenceTransformer

def build_index():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    chunks_path = os.path.join(base_dir, 'data', 'chunks.json')
    chroma_store_path = os.path.join(base_dir, 'data', 'chroma_store')
    
    # 1. Load chunks
    with open(chunks_path, 'r', encoding='utf-8') as f:
        chunks = json.load(f)
        
    print(f"Loaded {len(chunks)} chunks from {chunks_path}")
    
    # 2. Initialize ChromaDB
    print(f"Connecting to ChromaDB at {chroma_store_path}")
    client = chromadb.PersistentClient(path=chroma_store_path)
    collection = client.get_or_create_collection(name="health_knowledge")
    
    # 3. Load embedding model
    model_name = "paraphrase-multilingual-MiniLM-L12-v2"
    print(f"Loading embedding model {model_name}...")
    model = SentenceTransformer(model_name)
    
    # 4. Prepare data for upsert
    ids = []
    documents = []
    metadatas = []
    
    for chunk in chunks:
        # Deterministic vector ID: f"{disease_id}_{lang}_{field}"
        chunk_id = f"{chunk['disease_id']}_{chunk['lang']}_{chunk['field']}"
        text = chunk['text']
        metadata = {
            "disease_id": chunk['disease_id'],
            "lang": chunk['lang'],
            "field": chunk['field'],
            "source": chunk['source']
        }
        
        ids.append(chunk_id)
        documents.append(text)
        metadatas.append(metadata)
        
    # Generate embeddings in batch
    print(f"Generating embeddings for {len(chunks)} chunks...")
    embeddings = model.encode(documents, show_progress_bar=False).tolist()
    
    # Upsert to ChromaDB
    print(f"Upserting {len(chunks)} records to ChromaDB...")
    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings
    )
    
    print(f"Successfully built vector index. Collection contains {collection.count()} records.")

if __name__ == '__main__':
    build_index()
