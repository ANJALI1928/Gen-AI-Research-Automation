"""Local-only public portfolio application; no employer data or authentication."""
import hmac
import os
import secrets
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, session, url_for

from Backend.classification import classify
from Backend.database import ArticleStore
from Backend.Data_Extraction_url import fetch_article_content


def create_app(database_path=None, classifier=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32),
        MAX_CONTENT_LENGTH=1024 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
    )
    store = ArticleStore(database_path or Path(app.instance_path) / "articles.sqlite3")
    classify_article = classifier or classify

    @app.before_request
    def csrf():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(32)
        if request.method == "POST":
            if not hmac.compare_digest(request.form.get("csrf_token", ""), session["csrf_token"]):
                abort(400)

    @app.get("/")
    def index():
        return render_template("dashboard.html", articles=store.list())

    @app.post("/articles")
    def add_article():
        title = request.form.get("title", "").strip()
        body = request.form.get("text", "").strip()
        html = request.form.get("html", "").strip()
        try:
            if html:
                parsed = fetch_article_content("https://example.org/article", html)
                title, body = parsed["title"], parsed["text"]
            if not title or not body:
                raise ValueError("Title and article text are required")
            result = classify_article(body)
            store.add(title, result["summary"], result["category"])
        except ValueError:
            return render_template("dashboard.html", articles=store.list(),
                                   error="Invalid article or classification response."), 400
        except Exception:
            app.logger.warning("Article processing failed")
            return render_template("dashboard.html", articles=store.list(),
                                   error="Classification unavailable. Check local configuration."), 503
        return redirect(url_for("index"))

    @app.post("/articles/<int:article_id>/review")
    def review(article_id):
        try:
            updated = store.review(article_id, request.form.get("status"))
        except ValueError:
            abort(400)
        if not updated:
            abort(404)
        return redirect(url_for("index"))

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", debug=False)
