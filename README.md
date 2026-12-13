# GenAI Research Automation

A research pipeline for extracting article content, identifying duplicates, summarising and classifying articles, and reviewing results. Developed originally as a newsletter research platform; this public portfolio adaptation uses generic categories and local storage.

## Run locally

Python 3.11:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python app.py
```

Open http://127.0.0.1:5000. Set OPENAI_API_KEY in a local .env file before submitting articles. API requests may incur charges. Submit only authorised content.

## Implementation

- Backend/Data_Extraction_url.py: HTML parsing with Newspaper3k and a text fallback.
- Backend/Article_deduplication.py: weighted embeddings, FAISS similarity search and retention; available as a standalone module.
- Backend/utils.py: HTML cleaning, JSON parsing and token windows.
- Backend/classification.py and prompts.py: generic structured LLM classification.
- Backend/database.py: local SQLite review queue.
- app.py and templates/dashboard.html: Flask interface for article submission and approval or rejection.

Optional embeddings: install requirements-embeddings.txt. The review interface currently does not invoke deduplication automatically. Tests use synthetic content and mocked LLM calls.

## Publication scope

This is a public adaptation, not the full original enterprise application. Original email ingestion, proprietary prompts, reviewer identities, credentials, databases, indexes and schedules are excluded. The local interface is not authenticated and must not be exposed to the public internet. No live external-service integration or production deployment is claimed.
