"""Public article parsing helper adapted from the original Newspaper3k workflow.

The caller supplies authorised HTML. This module does not contact internal
systems or scrape a predefined employer-specific source list.
"""
from bs4 import BeautifulSoup
from langdetect import detect, LangDetectException
from newspaper import Article


def fetch_article_content(url, html):
    if not html:
        raise ValueError("Provide article HTML")
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text() if soup.title else ""
    body = soup.find("body")
    text = title + " " + (body.get_text()[:500] if body else html[:500])
    language = "en"
    if text.strip():
        try:
            language = detect(text)
        except LangDetectException:
            pass
    valid = {"ar", "ru", "nl", "de", "en", "es", "fr", "he", "it", "ko",
             "no", "fa", "pl", "sv", "hu", "id", "vi", "zh", "tr", "hi", "ja"}
    article = Article(url, language=language if language in valid else "en")
    article.set_html(html)
    article.parse()
    body_text = article.text.strip()
    if not body_text:
        for tag in soup(["script", "style", "nav", "footer", "noscript"]):
            tag.decompose()
        root = soup.find("article") or soup.find("main") or soup.body
        body_text = root.get_text(" ", strip=True) if root else ""
    if not body_text:
        raise ValueError("No article text found")
    return {"title": article.title or title, "text": body_text}
