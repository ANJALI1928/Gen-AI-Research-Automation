import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from app import create_app
from Backend.classification import classify


class AppTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.app = create_app(Path(self.temp.name) / "test.db",
                              classifier=lambda text: {"summary": text, "category": "other"})
        self.client = self.app.test_client()
        self.client.get("/")
        with self.client.session_transaction() as session:
            self.token = session["csrf_token"]

    def test_review(self):
        result = self.client.post("/articles", data={"title": "Example", "text": "Research text",
                                                     "csrf_token": self.token})
        self.assertEqual(result.status_code, 302)
        self.assertIn(b"Example", self.client.get("/").data)
        result = self.client.post("/articles/1/review", data={"status": "approved",
                                                             "csrf_token": self.token})
        self.assertEqual(result.status_code, 302)
        self.assertIn(b"approved", self.client.get("/").data)

    def test_csrf(self):
        self.assertEqual(self.client.post("/articles", data={}).status_code, 400)

    def test_classifier(self):
        client = Mock()
        client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(
                content='{"summary":"Example","category":"technology"}'))])
        self.assertEqual(classify("Example", client)["category"], "technology")
        client.chat.completions.create.return_value.choices[0].message.content = '{"category":"invalid"}'
        with self.assertRaises(ValueError):
            classify("Example", client)
