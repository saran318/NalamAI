# NalamAI

NalamAI is a bilingual health information project built around a verified Tamil and English knowledge base. The repository currently includes a data pipeline that validates health records, splits them into searchable chunks, embeds those chunks, and stores them in a persistent Chroma vector index.

> This project provides general health information sourced from the World Health Organization. It does not provide medical diagnosis or replace advice from a qualified healthcare professional.

## Current status

- 9 disease records in English and Tamil
- 54 knowledge chunks: 9 diseases × 3 fields × 2 languages
- WHO source URLs preserved for every record and chunk
- Multilingual embeddings using `paraphrase-multilingual-MiniLM-L12-v2`
- Persistent ChromaDB collection named `health_knowledge`
- Python retrieval helper for English and Tamil questions

## Repository structure

```text
.
├── data_pipeline/
│   ├── data/
│   │   ├── knowledge_base.json  # Source health records
│   │   ├── chunks.json          # Generated bilingual chunks
│   │   └── chroma_store/        # Generated persistent vector index
│   ├── pipeline/
│   │   ├── build_chunks.py      # Converts records into chunks
│   │   ├── build_index.py       # Builds the Chroma vector index
│   │   └── retrieve.py          # Retrieves relevant health context
│   ├── tests/                   # Unit and integration tests
│   ├── validation/
│   │   └── quick_checks.py      # Knowledge-base validation report
│   └── requirements.txt
└── LICENSE
```

## Supported health topics

The knowledge base currently covers:

- Dengue
- Malaria
- Tuberculosis
- Diarrhoeal disease
- Diabetes
- Hypertension
- HIV
- Typhoid
- Chikungunya

Each record contains a disease name, symptoms, prevention guidance, and when-to-seek-help guidance in both English and Tamil.

## Setup

Use Python 3 and a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r data_pipeline/requirements.txt
```

The dependencies are:

- `sentence-transformers` for multilingual embeddings
- `chromadb` for the persistent vector store

Building the index downloads the configured Sentence Transformers model on first use.

## Build and run the pipeline

Generate the 54 chunks from the knowledge base:

```bash
python3 data_pipeline/pipeline/build_chunks.py
```

Build or update the Chroma vector index:

```bash
python3 data_pipeline/pipeline/build_index.py
```

The build script uses deterministic chunk IDs, so rerunning it updates existing records instead of creating duplicates.

Run the quick validation script:

```bash
python3 data_pipeline/validation/quick_checks.py
```

The dataset currently contains 9 disease records and 54 chunks. The quick validation script still expects 6 records, so it reports `Records: FAIL` and `Overall: FAIL` against the current dataset; the dataset and chunk tests contain the 9-record expectations.

Retrieve relevant context from Python:

```python
from data_pipeline.pipeline.retrieve import get_context

result = get_context("What are the symptoms of dengue?", top_k=3)
print(result)

result_tamil = get_context("டெங்கு காய்ச்சலின் அறிகுறிகள் என்ன?", top_k=3)
print(result_tamil)
```

The retrieval result includes `text`, `disease_id`, `field`, `language`, `source`, and `relevance_score`. Chroma returns a distance score: lower values indicate a closer match.

## Tests

Run the complete test suite from the repository root:

```bash
python3 -m unittest discover -s data_pipeline/tests -p "test_*.py"
```

The tests cover data schema and quality, bilingual content, chunk generation, vector index construction, retrieval behavior, error handling, and repeated index builds.

## Data format

`data_pipeline/data/knowledge_base.json` contains a JSON list of disease records. Each record has this schema:

```json
{
  "id": "dengue",
  "name_en": "Dengue",
  "name_ta": "டெங்கு",
  "symptoms_en": "English symptoms text",
  "symptoms_ta": "Tamil symptoms text",
  "prevention_en": "English prevention text",
  "prevention_ta": "Tamil prevention text",
  "when_to_seek_help_en": "English guidance",
  "when_to_seek_help_ta": "Tamil guidance",
  "source": "World Health Organization source URL"
}
```

Generated chunks use `disease_id`, `lang`, `field`, `text`, and `source` fields.

## License

This project is available under the license included in the repository.
