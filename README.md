# GenAI Research Automation

A research pipeline for extracting article content, identifying duplicates, summarising and classifying articles, and reviewing results. Developed originally as a newsletter research platform; this public portfolio adaptation uses generic categories and local storage.

## Architecture

```mermaid
flowchart LR
    A[Article text or HTML] --> B[Extraction and cleaning]
    B --> C[Structured LLM classification]
    C --> D[SQLite review queue]
    D --> E[Flask editorial review]
    B -. standalone module .-> F[Weighted embeddings]
    F --> G[FAISS similarity search]
```

## Validation

The [recorded CI run](https://github.com/ANJALI1928/Gen-AI-Research-Automation/actions/runs/49102324727) passed offline regression tests covering article parsing, HTML cleaning, structured JSON, token-window validation, deduplication and expiry, classification, review and CSRF protection.

Deduplication is presently a standalone component. End-to-end classification accuracy, retrieval quality, token consumption and latency have not been measured against a labelled corpus.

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
