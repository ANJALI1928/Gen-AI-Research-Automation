# GenAI Research Automation

A research workflow that turns newsletters and online articles into structured material for industry research and trend analysis.

## Project objective

Reduce the manual effort involved in collecting articles, identifying duplicate content, summarising relevant information and organising it for review.

## Workflow

```mermaid
flowchart TD
    A[Newsletters and web articles] --> B[Content extraction]
    B --> C[Content processing and duplicate detection]
    C --> D[LLM summarisation and classification]
    D --> E[Content review and scoring]
    E --> F[Research outputs]
```

## Implementation

- Article collection from email and web sources using Selenium and Newspaper3k.
- LLM-assisted summarisation and content classification.
- Similarity-based duplicate detection using vector representations.
- Flask-based review interface for content scoring and analysis.

## Technology

Python · Flask · Selenium · Newspaper3k · LLMs · FAISS · SQLAlchemy

## Contribution

Project lead responsible for developing the extraction and classification pipeline and the web-based content review workflow.

## Repository status

This repository currently documents the project. The original implementation was developed in a professional setting and is not included pending clearance for publication. Credentials, email data, internal prompts, databases, logs and generated indexes are not distributed here.
