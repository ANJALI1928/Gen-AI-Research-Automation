"""Public adaptation of the original article deduplication module.

Retains the original title/text/summary weighting and FAISS similarity search.
Uses stable contiguous IDs after pruning, validated embeddings, and JSON rather
than pickle for metadata. Only load indexes created locally by this module.
"""
import json
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import config


class ArticleDeduplicator:
    def __init__(self, index_path=None,
                 model_name="paraphrase-multilingual-MiniLM-L12-v2",
                 *, embedder=None, embedding_dim=None):
        import faiss
        self._faiss_lib = faiss
        self.index_path = Path(index_path or config.DEDUPLICATION_INDEX_PATH)
        self.vector_store_path = self.index_path.with_suffix(".json")
        self.use_api = False
        self.openai_client = None
        self.enabled = True
        self.SIMILARITY_THRESHOLD = 0.8
        self.vector_store = []
        self._embedder = embedder
        if embedder is not None:
            if not isinstance(embedding_dim, int) or embedding_dim < 1:
                raise ValueError("A positive embedding_dim is required")
            self.embedding_dim = embedding_dim
        elif config.USE_OPENAI:
            if not config.OPENAI_API_KEY:
                raise ValueError("Set OPENAI_API_KEY before enabling OpenAI")
            from openai import OpenAI
            self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)
            self.use_api = True
            self.model_name = "text-embedding-3-small"
            self.embedding_dim = 1536
        else:
            from sentence_transformers import SentenceTransformer
            self.model_name = SentenceTransformer(model_name)
            self.embedding_dim = self.model_name.get_sentence_embedding_dimension()
        self._rebuild_index()
        if self.vector_store_path.is_file():
            self.load_index()

    def get_embedding(self, text):
        if self._embedder is not None:
            result = self._embedder(text)
        elif self.use_api:
            result = self.openai_client.embeddings.create(
                input=[text.replace("\n", " ")], model=self.model_name
            ).data[0].embedding
        else:
            result = self.model_name.encode(text, normalize_embeddings=True)
        result = np.asarray(result, dtype="float32")
        if result.shape != (self.embedding_dim,) or not np.isfinite(result).all():
            raise ValueError("Invalid embedding")
        return result

    def compute_embedding(self, article):
        title_emb = self.get_embedding(article["title"])
        summary_emb = self.get_embedding(article["summary"])
        text_emb = self.get_embedding(article["text"][:8191])
        combined_emb = title_emb + 0.5 * text_emb + 0.3 * summary_emb
        norm = np.linalg.norm(combined_emb)
        if not np.isfinite(norm) or norm <= 0:
            raise ValueError("Embedding has zero or invalid norm")
        return (combined_emb / norm).astype("float32")

    def check_deduplication(self, article):
        current_time = datetime.now()
        embed = self.compute_embedding(article)
        self._cleanup_old_vectors(current_time)
        if self.id_map.ntotal:
            distances, indices = self.id_map.search(
                embed.reshape(1, -1), min(5, self.id_map.ntotal)
            )
            for i, score in zip(indices[0], distances[0]):
                if i >= 0 and score > self.SIMILARITY_THRESHOLD:
                    duplicate_title = self.vector_store[int(i)]["title"]
                    return True, f"Duplicate of article '{duplicate_title}' with similarity {score:.4f}"
        self._add_to_index(embed, current_time, article)
        return False, None

    def _add_to_index(self, embed, timestamp, article):
        vector_id = len(self.vector_store)
        self.id_map.add_with_ids(
            embed.reshape(1, -1), np.array([vector_id], dtype="int64")
        )
        self.vector_store.append({
            "embedding": embed, "timestamp": timestamp, "title": article["title"]
        })

    def _rebuild_index(self):
        self.index = self._faiss_lib.IndexFlatIP(self.embedding_dim)
        self.id_map = self._faiss_lib.IndexIDMap(self.index)
        if self.vector_store:
            embeddings = np.vstack([x["embedding"] for x in self.vector_store])
            self.id_map.add_with_ids(
                embeddings.astype("float32"),
                np.arange(len(self.vector_store), dtype="int64")
            )

    def _cleanup_old_vectors(self, current_time):
        cutoff = current_time - timedelta(days=30)
        retained = [x for x in self.vector_store if x["timestamp"] > cutoff]
        if len(retained) != len(self.vector_store):
            self.vector_store = retained
            self._rebuild_index()

    def save_index(self):
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        data = [{
            "embedding": x["embedding"].tolist(),
            "timestamp": x["timestamp"].isoformat(),
            "title": x["title"]
        } for x in self.vector_store]
        temporary = self.vector_store_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(data), encoding="utf-8")
        temporary.replace(self.vector_store_path)

    def load_index(self):
        entries = json.loads(self.vector_store_path.read_text(encoding="utf-8"))
        restored = []
        for entry in entries:
            vector = np.asarray(entry["embedding"], dtype="float32")
            if vector.shape != (self.embedding_dim,) or not np.isfinite(vector).all():
                raise ValueError("Stored embedding is incompatible with current model")
            restored.append({
                "embedding": vector,
                "timestamp": datetime.fromisoformat(entry["timestamp"]),
                "title": str(entry["title"])
            })
        self.vector_store = restored
        self._rebuild_index()

    def get_all_vectors(self):
        if self.vector_store:
            return np.vstack([entry["embedding"] for entry in self.vector_store])
        return np.empty((0, self.embedding_dim), dtype="float32")
