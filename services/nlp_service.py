from typing import Dict, Any

class NLPService:
    def __init__(self):
        # We import here to avoid slow startup if not using NLP immediately
        from sentence_transformers import SentenceTransformer, util
        # Using a tiny, fast model for CPU evaluation
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.util = util
        
        # Synthetic "tutorial dataset" summaries.
        # If a repo's README is too similar to these, it's flagged as a tutorial.
        self.tutorial_corpus = [
            "This project demonstrates how to build a basic flask application.",
            "A simple machine learning project to predict house prices using linear regression.",
            "This is a clone of netflix built using react and firebase.",
            "Titanic survival prediction using random forest.",
            "A basic to-do list app built with python."
        ]
        self.tutorial_embeddings = self.model.encode(self.tutorial_corpus, convert_to_tensor=True)

    def analyze_readme_similarity(self, readme_text: str) -> float:
        """
        Phase 3: README NLP Analysis using Hugging Face Transformers
        Returns a similarity score between 0 and 1.
        """
        if not readme_text or len(readme_text.strip()) < 20:
            return 0.0

        # Truncate text to avoid massive processing time
        readme_text = readme_text[:2000]
        
        readme_embedding = self.model.encode(readme_text, convert_to_tensor=True)
        
        # Compute cosine similarities
        cosine_scores = self.util.cos_sim(readme_embedding, self.tutorial_embeddings)[0]
        max_similarity = float(max(cosine_scores))
        
        # Ensure it's bounded 0-1
        return max(0.0, min(1.0, max_similarity))
