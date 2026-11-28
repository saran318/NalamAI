import os
import re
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

DISEASE_KEYWORD_MAP = {
    "dengue": "dengue",
    "டெங்கு": "dengue",
    "malaria": "malaria",
    "மலேரியா": "malaria",
    "tuberculosis": "tuberculosis",
    "காசநோய்": "tuberculosis",
    "tb": "tuberculosis",
    "diarrhoea": "diarrhoeal_disease",
    "diarrhea": "diarrhoeal_disease",
    "வயிற்றுப்போக்கு": "diarrhoeal_disease",
    "diabetes": "diabetes",
    "நீரிழிவு": "diabetes",
    "hypertension": "hypertension",
    "blood pressure": "hypertension",
    "உயர் இரத்த அழுத்தம்": "hypertension",
    "hiv": "hiv",
    "எச்.ஐ.வி": "hiv",
    "typhoid": "typhoid",
    "டைபாய்டு": "typhoid",
    "chikungunya": "chikungunya",
    "சிக்குன்குனியா": "chikungunya",
    "flu": "flu_and_cold",
    "cold": "flu_and_cold",
    "சளி": "flu_and_cold",
    "காய்ச்சல்": "flu_and_cold",
    "nutrition": "nutrition",
    "ஊட்டச்சத்து": "nutrition",
    "covid-19": "covid_19",
    "covid": "covid_19",
    "coronavirus": "covid_19",
    "கொரோனா": "covid_19",
    "asthma": "asthma",
    "ஆஸ்துமா": "asthma",
    "stroke": "stroke",
    "பக்கவாதம்": "stroke",
    "chickenpox": "chickenpox",
    "varicella": "chickenpox",
    "சின்னம்மை": "chickenpox",
    "rabies": "rabies",
    "வெறிநாய்க்கடி": "rabies",
    "copd": "copd",
    "நாள்பட்ட நுரையீரல் அடைப்பு": "copd",
    "coronary artery": "coronary_artery_disease",
    "heart disease": "coronary_artery_disease",
    "angina": "coronary_artery_disease",
    "இதயத் தமனி": "coronary_artery_disease",
    "cancer": "cancer",
    "புற்றுநோய்": "cancer",
    "chronic kidney": "chronic_kidney_disease",
    "kidney disease": "chronic_kidney_disease",
    "சிறுநீரக நோய்": "chronic_kidney_disease",
    "anaemia": "anaemia",
    "anemia": "anaemia",
    "இரத்த சோகை": "anaemia",
    "influenza": "influenza",
    "இன்ஃப்ளூயன்சா": "influenza",
    "urinary tract infection": "urinary_tract_infection",
    "uti": "urinary_tract_infection",
    "சிறுநீர்ப் பாதைத் தொற்று": "urinary_tract_infection",
    "fungal skin": "fungal_skin_infections",
    "ringworm": "fungal_skin_infections",
    "பூஞ்சைத் தோல் தொற்று": "fungal_skin_infections",
    "scabies": "scabies",
    "சொறி சிரங்கு": "scabies",
    "conjunctivitis": "conjunctivitis",
    "pink eye": "conjunctivitis",
    "கண் இமைப்படல அழற்சி": "conjunctivitis",
    "hepatitis a": "hepatitis_a",
    "கல்லீரல் அழற்சி வகை a": "hepatitis_a",
    "hepatitis b": "hepatitis_b",
    "கல்லீரல் அழற்சி வகை b": "hepatitis_b",
    "hepatitis c": "hepatitis_c",
    "கல்லீரல் அழற்சி வகை c": "hepatitis_c",
    "pneumonia": "pneumonia",
    "நுரையீரல் அழற்சி": "pneumonia",
    "leptospirosis": "leptospirosis",
    "எலிக்காய்ச்சல்": "leptospirosis",
}

def get_context(user_question: str, top_k: int = 3, language: str = None) -> dict:
    """
    Embeds the user question and returns the top_k most relevant chunks from ChromaDB.
    """
    if not user_question or not user_question.strip():
        return {"status": "error", "message": "Invalid question provided", "results": []}
        
    try:
        _init_resources()
        
        # Generate vector for the query
        query_vector = _model.encode([user_question], show_progress_bar=False).tolist()
        
        user_question_lower = user_question.lower()
        matched_ids = set()
        for kw, d_id in DISEASE_KEYWORD_MAP.items():
            if kw.isascii():
                if re.search(r"\b" + re.escape(kw) + r"\b", user_question_lower):
                    matched_ids.add(d_id)
            elif re.search(r"(?<![\u0B80-\u0BFF])" + re.escape(kw), user_question_lower):
                matched_ids.add(d_id)
        
        conditions = []
        if matched_ids:
            if len(matched_ids) == 1:
                conditions.append({"disease_id": list(matched_ids)[0]})
            else:
                conditions.append({"disease_id": {"$in": list(matched_ids)}})
                
        if language:
            conditions.append({"lang": language})

        where_filter = None
        if len(conditions) == 1:
            where_filter = conditions[0]
        elif len(conditions) > 1:
            where_filter = {"$and": conditions}

        # Query ChromaDB
        db_results = _collection.query(
            query_embeddings=query_vector,
            n_results=top_k,
            where=where_filter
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
