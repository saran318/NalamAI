import json
import os

def build_chunks():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    kb_path = os.path.join(base_dir, 'data', 'knowledge_base.json')
    chunks_path = os.path.join(base_dir, 'data', 'chunks.json')
    
    with open(kb_path, 'r', encoding='utf-8') as f:
        kb_data = json.load(f)
        
    chunks = []
    
    for record in kb_data:
        disease_id = record['id']
        source = record['source']
        
        if not source:
            raise ValueError(f"Missing source in record '{disease_id}'")
        
        fields = ['symptoms', 'prevention', 'when_to_seek_help']
        langs = ['en', 'ta']
        
        for lang in langs:
            for field in fields:
                key = f"{field}_{lang}"
                if key not in record or not record[key]:
                    raise ValueError(f"Missing or empty required field '{key}' in record '{disease_id}'")
                
                base_text = record[key]
                disease_name = record.get(f'name_{lang}', disease_id)
                if lang == 'ta':
                    field_ta = {
                        'symptoms': 'அறிகுறிகள்',
                        'prevention': 'தடுப்பு முறைகள்',
                        'when_to_seek_help': 'எப்போது மருத்துவ உதவி பெற வேண்டும்'
                    }.get(field, field)
                    context_prefix = f"[நோய்: {disease_name}, தலைப்பு: {field_ta}]"
                else:
                    field_en = field.replace('_', ' ').capitalize()
                    context_prefix = f"[Disease: {disease_name}, Topic: {field_en}]"
                
                enhanced_text = f"{context_prefix} {base_text}"

                chunk = {
                    "disease_id": disease_id,
                    "lang": lang,
                    "field": field,
                    "text": enhanced_text,
                    "source": source
                }
                chunks.append(chunk)
                
    with open(chunks_path, 'w', encoding='utf-8') as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)
        
    print(f"Built {len(chunks)} chunks from {len(kb_data)} disease records.")

if __name__ == '__main__':
    build_chunks()
