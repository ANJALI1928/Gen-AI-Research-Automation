# GenAI Research Automation

An article research pipeline for collecting, deduplicating, summarising and classifying content for industry research and trend analysis. The original project included newsletter ingestion and a Flask-based scoring and review interface.

## Public source

This repository publishes reusable components adapted from the supplied original implementation. It does not include the original employer-specific application, review rules, prompts, Gmail credentials, databases or historical indexes.

| Module | Purpose |
| --- | --- |
| [Backend/Data_Extraction_url.py](Backend/Data_Extraction_url.py) | Extract article text from supplied HTML with Newspaper3k |
| [Backend/utils.py](Backend/utils.py) | HTML cleaning, structured JSON parsing and token-window helpers |
| [Backend/Article_deduplication.py](Backend/Article_deduplication.py) | Weighted article embeddings, FAISS similarity search and 30-day retention |

The deduplication module preserves the original weighted combination of title, body and summary embeddings and the 0.8 similarity threshold. The public adaptation fixes index IDs after expiry and replaces pickle persistence with JSON metadata.

## Run the offline tests

Python 3.11:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Tests use synthetic article text and deterministic injected embeddings. No API keys are required.

For optional model-based embeddings, install `requirements-embeddings.txt` and configure a local `.env` using `.env.example`. Do not commit actual credentials.

## Scope

The original Flask application, email ingestion, classification prompts and internal review workflow are not included in this public subset. Full end-to-end application execution has not been validated. The public code is not a deployed service.
