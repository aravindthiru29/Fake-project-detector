import os
import math
import requests
from typing import List


class NLPService:
    """Lightweight NLP service that uses the Hugging Face Inference API for embeddings.

    To use in Vercel without bundling large ML packages, set the environment
    variable `HUGGINGFACE_API_TOKEN` in your project settings. The default
    model used is `sentence-transformers/all-MiniLM-L6-v2` but can be overridden
    with `HUGGINGFACE_EMBEDDING_MODEL`.
    """

    def __init__(self):
        self.hf_token = os.getenv("HUGGINGFACE_API_TOKEN")
        if not self.hf_token:
            raise RuntimeError(
                "HUGGINGFACE_API_TOKEN is not set. Set it in Vercel project env vars "
                "or install sentence-transformers and torch locally."
            )

        self.model = os.getenv("HUGGINGFACE_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

        self.tutorial_corpus = [
            "This project demonstrates how to build a basic flask application.",
            "A simple machine learning project to predict house prices using linear regression.",
            "This is a clone of netflix built using react and firebase.",
            "Titanic survival prediction using random forest.",
            "A basic to-do list app built with python.",
        ]

        # Precompute tutorial embeddings via HF Inference API
        self.tutorial_embeddings = [self._embed_text(t) for t in self.tutorial_corpus]

    def _embed_text(self, text: str) -> List[float]:
        url = f"https://api-inference.huggingface.co/models/{self.model}"
        headers = {"Authorization": f"Bearer {self.hf_token}"}
        payload = {"inputs": text}
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()

        # HF inference may return a dict with 'embedding' or a list of floats directly.
        if isinstance(data, dict):
            if "error" in data:
                raise RuntimeError(f"HF inference error: {data['error']}")
            # some endpoints return {"embedding": [...]} or {"vector": [...]}
            for key in ("embedding", "vector", "embeddings"):
                if key in data and isinstance(data[key], list):
                    return data[key]
            # other models may return a list inside a key like 'result'
            for v in data.values():
                if isinstance(v, list) and all(isinstance(x, (int, float)) for x in v):
                    return v

        if isinstance(data, list) and all(isinstance(x, (int, float)) for x in data):
            return data

        # If we reach here, try to extract the first numeric list we find
        if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
            for item in data:
                if "embedding" in item and isinstance(item["embedding"], list):
                    return item["embedding"]

        raise RuntimeError("Could not parse embedding from HF inference response")

    @staticmethod
    def _cosine_similarity(a: List[float], b: List[float]) -> float:
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(y * y for y in b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    def analyze_readme_similarity(self, readme_text: str) -> float:
        """Return a max similarity score (0-1) between `readme_text` and the
        `tutorial_corpus` using HF Inference embeddings.
        """
        if not readme_text or len(readme_text.strip()) < 20:
            return 0.0

        readme_text = readme_text[:2000]
        readme_embedding = self._embed_text(readme_text)

        similarities = [self._cosine_similarity(readme_embedding, t) for t in self.tutorial_embeddings]
        max_sim = max(similarities) if similarities else 0.0
        return max(0.0, min(1.0, float(max_sim)))
