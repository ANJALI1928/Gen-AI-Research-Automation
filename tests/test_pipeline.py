import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from Backend.Article_deduplication import ArticleDeduplicator
from Backend.utils import html_to_clean_text, html_to_links, extract_json_from_output, chunk_text
from Backend.Data_Extraction_url import fetch_article_content


class PipelineTests(unittest.TestCase):
    def test_html(self):
        self.assertEqual(html_to_clean_text("<p>Hello</p><script>hidden</script>"), "Hello")
        self.assertIn("[Read](https://example.org)", html_to_links('<a href="https://example.org">Read</a>'))

    def test_json(self):
        self.assertEqual(extract_json_from_output('```json\n{"category":"research"}\n```'), {"category":"research"})
        self.assertIsNone(extract_json_from_output("invalid"))

    def test_chunk_validation(self):
        with self.assertRaises(ValueError):
            chunk_text("text", 10, overlap=10)

    def test_article_parsing(self):
        html = "<html><head><title>Research update</title></head><body><article><p>" + ("A research article discusses renewable energy technology. " * 15) + "</p></article></body></html>"
        result = fetch_article_content("https://example.org/article", html)
        self.assertIn("Research", result["title"])
        self.assertIn("renewable energy", result["text"])

    def test_dedup_and_expiry(self):
        def embed(text):
            return np.array([1., 0.] if "energy" in text else [0., 1.])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "index.faiss"
            engine = ArticleDeduplicator(path, embedder=embed, embedding_dim=2)
            a = {"title":"energy", "text":"energy", "summary":"energy"}
            b = {"title":"health", "text":"health", "summary":"health"}
            self.assertFalse(engine.check_deduplication(a)[0])
            self.assertTrue(engine.check_deduplication(a)[0])
            self.assertFalse(engine.check_deduplication(b)[0])
            engine.vector_store[0]["timestamp"] = datetime.now() - timedelta(days=31)
            engine._cleanup_old_vectors(datetime.now())
            self.assertTrue(engine.check_deduplication(b)[0])
            self.assertFalse(engine.check_deduplication(a)[0])
            engine.save_index()
            restored = ArticleDeduplicator(path, embedder=embed, embedding_dim=2)
            self.assertEqual(restored.get_all_vectors().shape, (2, 2))
            self.assertTrue(restored.check_deduplication(b)[0])
