import os
import json
import faiss
import numpy as np
import time
from collections import defaultdict
from app.services.evaluation.jina_embedding_evaluation import get_jina_embeddings
from dotenv import load_dotenv

load_dotenv()

MODEL_SMALL = os.getenv("JINA_EMBEDDING_MODEL_SMALL", "jina-embeddings-v5-text-small")
MODEL_NANO = os.getenv("JINA_EMBEDDING_MODEL_NANO", "jina-embeddings-v5-text-nano")

QUERIES = {
    "English": [
        ("What are the symptoms of dengue?", "Dengue Fever Overview and Symptoms"),
        ("How can I prevent mosquito bites?", "Dengue Prevention and Mosquito Control"),
        ("What are the symptoms of dehydration?", "Recognizing Dehydration"),
        ("How should diarrhea be managed?", "Diarrhea Management and ORS"),
        ("Why is hand hygiene important?", "Handwashing and Hygiene"),
        ("What should I do for a fever?", "Basic Fever Management"),
    ],
    "Tamil": [
        ("டெங்கு காய்ச்சலின் அறிகுறிகள் என்ன?", "Dengue Fever Overview and Symptoms"),
        ("கொசு கடிப்பதை எப்படி தடுக்கலாம்?", "Dengue Prevention and Mosquito Control"),
        ("நீரிழப்பின் அறிகுறிகள் என்ன?", "Recognizing Dehydration"),
        ("வயிற்றுப்போக்கை எப்படி பராமரிக்க வேண்டும்?", "Diarrhea Management and ORS"),
        ("கைகளை சுத்தமாக வைத்திருப்பது ஏன் முக்கியம்?", "Handwashing and Hygiene"),
        ("காய்ச்சலுக்கு என்ன செய்ய வேண்டும்?", "Basic Fever Management"),
    ],
    "Tanglish": [
        ("dengue oda symptoms enna?", "Dengue Fever Overview and Symptoms"),
        ("mosquito bite avoid panna epdi?", "Dengue Prevention and Mosquito Control"),
        ("dehydration symptoms enna?", "Recognizing Dehydration"),
        ("diarrhea vandha enna pannalam?", "Diarrhea Management and ORS"),
        ("hand wash yen important?", "Handwashing and Hygiene"),
        ("fever irundha enna pannalam?", "Basic Fever Management"),
    ],
    "Mixed": [
        ("dengue fever oda symptoms enna?", "Dengue Fever Overview and Symptoms"),
        ("டெங்கு symptoms என்ன?", "Dengue Fever Overview and Symptoms"),
        ("mosquito கடிப்பதை எப்படி avoid panna?", "Dengue Prevention and Mosquito Control"),
        ("dehydration oda arigurigal enna?", "Recognizing Dehydration"),
    ],
    "Short": [
        ("dengue", "Dengue Fever Overview and Symptoms"),
        ("dehydration", "Recognizing Dehydration"),
        ("mosquito prevention", "Dengue Prevention and Mosquito Control"),
        ("டெங்கு", "Dengue Fever Overview and Symptoms"),
    ],
    "Misspelled": [
        ("mosqito kadicha epdi prevent panradhu", "Dengue Prevention and Mosquito Control"),
        ("dengu symptoms enna", "Dengue Fever Overview and Symptoms"),
        ("dehydration ku signs enna", "Recognizing Dehydration"),
    ],
    "Negative": [
        ("How do I repair a car engine?", None),
        ("What is the best programming language?", None),
        ("How can I increase my phone battery life?", None),
        ("Who won the cricket match?", None),
    ]
}

class EvaluationIndex:
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.dir_name = f"data/evaluation/{model_name.replace('-', '_')}"
        self.index = faiss.read_index(os.path.join(self.dir_name, "vector.index"))
        with open(os.path.join(self.dir_name, "metadata.json"), "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

    def search(self, query: str, top_k: int = 3):
        res = get_jina_embeddings([query], self.model_name, task="retrieval.query")
        embedding = np.array(res["embeddings"]).astype('float32')
        faiss.normalize_L2(embedding)
        
        start = time.time()
        scores, indices = self.index.search(embedding, top_k)
        search_time = time.time() - start
        
        results = []
        for i in range(top_k):
            idx = int(indices[0][i])
            score = float(scores[0][i])
            if idx != -1 and idx < len(self.metadata):
                meta = self.metadata[idx]
                results.append({
                    "score": score,
                    "title": meta["metadata"]["title"]
                })
        return results, res["latency"], search_time

def evaluate_model(model_name: str):
    print(f"\n==================================================")
    print(f"EVALUATING MODEL: {model_name}")
    print(f"==================================================")
    
    idx = EvaluationIndex(model_name)
    metrics = {
        "latency_total": 0,
        "query_count": 0,
        "scores": [],
        "negative_scores": []
    }
    
    cat_metrics = defaultdict(lambda: {"top1": 0, "top3": 0, "mrr": 0, "count": 0})
    
    for category, queries in QUERIES.items():
        print(f"\n--- {category.upper()} ---")
        for q_text, expected_title in queries:
            results, embed_lat, search_lat = idx.search(q_text, top_k=3)
            
            metrics["latency_total"] += embed_lat
            metrics["query_count"] += 1
            
            if not results:
                continue
                
            top_score = results[0]["score"]
            top_title = results[0]["title"]
            
            # Print the result
            print(f"Q: {q_text}")
            print(f"   Top 1: {top_title} (Score: {top_score:.4f})")
            
            if expected_title is None:
                metrics["negative_scores"].append(top_score)
                continue
                
            metrics["scores"].append(top_score)
            cat = cat_metrics[category]
            cat["count"] += 1
            
            rank = -1
            for r, res in enumerate(results):
                if res["title"] == expected_title:
                    rank = r + 1
                    break
                    
            if rank == 1:
                cat["top1"] += 1
                cat["top3"] += 1
                cat["mrr"] += 1.0
            elif rank > 0:
                cat["top3"] += 1
                cat["mrr"] += 1.0 / rank
                
    print(f"\nSUMMARY FOR {model_name}:")
    for category, stats in cat_metrics.items():
        if stats["count"] == 0: continue
        t1 = (stats["top1"] / stats["count"]) * 100
        t3 = (stats["top3"] / stats["count"]) * 100
        mrr = stats["mrr"] / stats["count"]
        print(f"{category:15} | Top-1: {t1:5.1f}% | Top-3: {t3:5.1f}% | MRR: {mrr:.3f}")
        
    avg_lat = metrics["latency_total"] / metrics["query_count"]
    print(f"Avg Embed Latency: {avg_lat:.3f}s")
    if metrics["scores"]:
        print(f"Min Correct Score: {min(metrics['scores']):.4f}")
        print(f"Max Correct Score: {max(metrics['scores']):.4f}")
    if metrics["negative_scores"]:
        print(f"Max Negative Score: {max(metrics['negative_scores']):.4f}")
        
    return cat_metrics, metrics

if __name__ == "__main__":
    evaluate_model(MODEL_SMALL)
    evaluate_model(MODEL_NANO)
