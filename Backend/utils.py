"""Reusable public utilities extracted from the original article pipeline."""
import json
import re

from bs4 import BeautifulSoup
import tiktoken
import config


def html_to_links(html):
    """Convert HTML to text while preserving links in Markdown format."""
    if not html:
        return ""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    for a in soup.find_all("a", href=True):
        text = a.get_text(strip=True)
        if text:
            a.replace_with(f" [{text}]({a['href']}) ")
    return re.sub(r"\s+", " ", soup.get_text(separator=" ")).strip()


def html_to_clean_text(html):
    soup = BeautifulSoup(html or "", "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()
    return re.sub(r"\s+", " ", soup.get_text(separator=" ")).strip()


def extract_json_from_output(text):
    """Parse an object or array, including a fenced JSON response."""
    try:
        result = json.loads(text)
    except (TypeError, json.JSONDecodeError):
        if not isinstance(text, str):
            return None
        match = re.search(r"```(?:json)?\s*(.*?)```", text, re.DOTALL | re.IGNORECASE)
        if not match:
            return None
        try:
            result = json.loads(match.group(1))
        except json.JSONDecodeError:
            return None
    return result if isinstance(result, (dict, list)) else None


def num_tokens_from_string(string, encoding_name=config.encoding_name):
    return len(tiktoken.get_encoding(encoding_name).encode(string))


def is_within_gpt41_token_limit(article_content, max_input_tokens=config.max_input_token):
    return num_tokens_from_string(article_content) <= max_input_tokens


def truncate_to_tokens(text, max_tokens, encoding_name=config.encoding_name):
    if max_tokens < 0:
        raise ValueError("max_tokens must be nonnegative")
    encoding = tiktoken.get_encoding(encoding_name)
    return encoding.decode(encoding.encode(text)[:max_tokens])


def chunk_text(text, max_tokens, encoding_name=config.encoding_name, overlap=200):
    """Split text into token windows with overlap; always advance."""
    if max_tokens <= 0 or not 0 <= overlap < max_tokens:
        raise ValueError("Require 0 <= overlap < max_tokens")
    encoding = tiktoken.get_encoding(encoding_name)
    tokens = encoding.encode(text)
    chunks = []
    start = 0
    while start < len(tokens):
        end = start + max_tokens
        chunks.append(encoding.decode(tokens[start:end]))
        if end >= len(tokens):
            break
        start = end - overlap
    return chunks
