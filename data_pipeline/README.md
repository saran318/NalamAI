# NalamAI Data Pipeline

This component provides a verified bilingual Tamil and English health knowledge pipeline.

## Implemented features

- Validates 9 disease records in `data/knowledge_base.json`
- Generates 54 chunks in `data/chunks.json`
- Preserves official WHO source URLs
- Creates multilingual embeddings with `paraphrase-multilingual-MiniLM-L12-v2`
- Stores documents in a persistent ChromaDB collection named `health_knowledge`
- Retrieves relevant context for English and Tamil questions

## Commands

From the repository root:

```bash
python3 -m pip install -r data_pipeline/requirements.txt
python3 data_pipeline/validation/quick_checks.py
python3 data_pipeline/pipeline/build_chunks.py
python3 data_pipeline/pipeline/build_index.py
python3 -m unittest discover -s data_pipeline/tests -p "test_*.py"
```

For the project overview, setup details, dataset schema, and retrieval examples, see the [root README](../README.md).
