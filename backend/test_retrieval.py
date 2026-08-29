import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from data_pipeline.pipeline.retrieve import get_context
import json

print('--- English ---')
res_en = get_context('What are the symptoms of dengue?', top_k=3)
print(json.dumps(res_en, indent=2, ensure_ascii=False))

print('\n--- Tamil ---')
res_ta = get_context('டெங்கு காய்ச்சலின் அறிகுறிகள் என்ன?', top_k=3)
print(json.dumps(res_ta, indent=2, ensure_ascii=False))

print('\n--- Out of Scope ---')
res_out = get_context('How do I repair a car engine?', top_k=3)
print(json.dumps(res_out, indent=2, ensure_ascii=False))
