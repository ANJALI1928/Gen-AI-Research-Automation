"""Optional LLM-backed classification with explicit output validation."""
import json
import os

from Backend.prompts import SYSTEM_PROMPT

CATEGORIES = {"technology", "health", "environment", "business", "other"}


def classify(text, client=None):
    if not text.strip():
        raise ValueError("Article text is required")
    if client is None:
        from openai import OpenAI
        client = OpenAI()
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text[:24000]},
        ],
        response_format={"type": "json_object"},
    )
    result = json.loads(response.choices[0].message.content)
    if not isinstance(result, dict):
        raise ValueError("Expected an object")
    summary = result.get("summary")
    category = result.get("category")
    if not isinstance(summary, str) or not summary.strip() or category not in CATEGORIES:
        raise ValueError("Invalid model output")
    return {"summary": summary.strip(), "category": category}
