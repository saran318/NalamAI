import json
import re
from typing import List, Dict, Any

def chunk_text(text: str, chunk_size: int = 500, chunk_overlap: int = 100) -> List[str]:
    """
    Splits text into chunks of maximum `chunk_size` characters.
    Uses sentence boundaries where possible, with a rough `chunk_overlap`.
    """
    # Split into sentences roughly
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    
    chunks = []
    current_chunk = []
    current_length = 0
    
    for sentence in sentences:
        if not sentence:
            continue
            
        sentence_len = len(sentence)
        
        # If a single sentence is larger than chunk_size, split it by words
        if sentence_len > chunk_size:
            if current_chunk:
                chunks.append(" ".join(current_chunk))
                current_chunk = []
                current_length = 0
                
            words = sentence.split(' ')
            sub_chunk = []
            sub_length = 0
            for word in words:
                if sub_length + len(word) + 1 > chunk_size and sub_chunk:
                    chunks.append(" ".join(sub_chunk))
                    sub_chunk = [word]
                    sub_length = len(word)
                else:
                    sub_chunk.append(word)
                    sub_length += len(word) + 1
            if sub_chunk:
                current_chunk = sub_chunk
                current_length = sub_length
            continue
            
        # If adding this sentence exceeds chunk size, commit the current chunk
        if current_length + sentence_len + 1 > chunk_size and current_chunk:
            chunks.append(" ".join(current_chunk))
            
            # Start new chunk with overlap by backtracking sentences
            overlap_chunk = []
            overlap_length = 0
            for s in reversed(current_chunk):
                if overlap_length + len(s) + 1 <= chunk_overlap:
                    overlap_chunk.insert(0, s)
                    overlap_length += len(s) + 1
                else:
                    break
                    
            current_chunk = overlap_chunk
            current_length = overlap_length
            
        current_chunk.append(sentence)
        current_length += sentence_len + 1 # +1 for space separator
        
    if current_chunk:
        chunks.append(" ".join(current_chunk))
        
    return chunks

def process_documents(documents: List[Dict[str, Any]], chunk_size: int = 250, chunk_overlap: int = 50) -> List[Dict[str, Any]]:
    """
    Processes a list of documents and returns a list of chunks with metadata.
    """
    all_chunks = []
    
    for doc in documents:
        doc_id = doc.get("id", "unknown")
        content = doc.get("content", "")
        
        # Extract metadata
        metadata = {
            "document_id": doc_id,
            "title": doc.get("title", ""),
            "category": doc.get("category", ""),
            "source": doc.get("source", "")
        }
        
        text_chunks = chunk_text(content, chunk_size, chunk_overlap)
        
        for i, text in enumerate(text_chunks):
            chunk_id = f"{doc_id}_chunk_{i+1:03d}"
            all_chunks.append({
                "chunk_id": chunk_id,
                "text": text,
                "metadata": metadata
            })
            
    return all_chunks

def load_and_chunk_file(filepath: str, chunk_size: int = 250, chunk_overlap: int = 50) -> List[Dict[str, Any]]:
    """
    Convenience function to load a JSON file of documents and chunk them.
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        documents = json.load(f)
        
    return process_documents(documents, chunk_size, chunk_overlap)
