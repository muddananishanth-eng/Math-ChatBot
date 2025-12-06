import os
import json
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Try to import project's SimilarQuestion model; otherwise provide a lightweight fallback.
try:
    from app.models import SimilarQuestion
except Exception:
    from dataclasses import dataclass
    @dataclass
    class SimilarQuestion:
        id: Optional[str]
        question: str
        score: float

# Try to import sentence-transformers
try:
    from sentence_transformers import SentenceTransformer
    import numpy as np
    EMBEDDING_AVAILABLE = True
except Exception:
    EMBEDDING_AVAILABLE = False

# TF-IDF fallback
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except Exception:
    SKLEARN_AVAILABLE = False

class SimilarityChecker:
    def __init__(self, questions_file: str = "questions.json"):
        # Locate questions file relative to project root if possible
        base = os.getcwd()
        candidate_paths = [
            questions_file,
            os.path.join(base, questions_file),
            os.path.join(base, "data", questions_file),
            os.path.join(os.path.dirname(__file__), "..", questions_file)
        ]
        self.questions_file = None
        for p in candidate_paths:
            if p and os.path.exists(p):
                self.questions_file = p
                break

        self.questions = []
        if self.questions_file:
            try:
                with open(self.questions_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # Expecting a list of question dicts or strings
                    if isinstance(data, list):
                        for idx, item in enumerate(data):
                            if isinstance(item, dict):
                                q_text = item.get("question") or item.get("text") or item.get("q") or ""
                                q_id = item.get("id") or item.get("qid") or str(idx)
                            else:
                                q_text = str(item)
                                q_id = str(idx)
                            self.questions.append({"id": str(q_id), "question": q_text})
                    else:
                        logger.info("questions.json not in expected list format.")
            except Exception as e:
                logger.info(f"Failed to read questions file: {e}")

        # Prepare embedding or TF-IDF structures
        self.embedding_model = None
        self.embeddings = None
        self.vectorizer = None
        self.tfidf_matrix = None

        if EMBEDDING_AVAILABLE:
            try:
                self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
                if self.questions:
                    texts = [q["question"] for q in self.questions]
                    self.embeddings = self.embedding_model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
                logger.info("Using sentence-transformers for similarity.")
            except Exception as e:
                logger.info(f"Embedding model init failed: {e}")
                self.embedding_model = None

        if self.embedding_model is None and SKLEARN_AVAILABLE:
            try:
                self.vectorizer = TfidfVectorizer(stop_words="english")
                corpus = [q["question"] for q in self.questions] if self.questions else []
                if corpus:
                    self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
                logger.info("Using TF-IDF fallback for similarity.")
            except Exception as e:
                logger.info(f"TF-IDF init failed: {e}")
                self.vectorizer = None

    def _compute_similarity(self, q_text: str, top_k: int = 5) -> List[SimilarQuestion]:
        results: List[SimilarQuestion] = []
        if self.embedding_model is not None and self.embeddings is not None:
            try:
                q_emb = self.embedding_model.encode([q_text], convert_to_numpy=True, show_progress_bar=False)[0]
                # cosine similarity
                norms = (self.embeddings @ q_emb) / ( 
                    (np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(q_emb)) + 1e-12
                )
                sims = norms.tolist()
                idx_scores = sorted(enumerate(sims), key=lambda x: x[1], reverse=True)[:top_k]
                for idx, score in idx_scores:
                    item = self.questions[idx]
                    results.append(SimilarQuestion(id=item.get("id"), question=item.get("question"), score=float(score)))
                return results
            except Exception as e:
                logger.debug(f"Embedding similarity failed: {e}")

        if self.vectorizer is not None and self.tfidf_matrix is not None:
            try:
                q_vec = self.vectorizer.transform([q_text])
                sims = cosine_similarity(self.tfidf_matrix, q_vec).reshape(-1)
                idx_scores = sorted(enumerate(sims), key=lambda x: x[1], reverse=True)[:top_k]
                for idx, score in idx_scores:
                    item = self.questions[idx]
                    results.append(SimilarQuestion(id=item.get("id"), question=item.get("question"), score=float(score)))
                return results
            except Exception as e:
                logger.debug(f"TF-IDF similarity failed: {e}")

        return results

    def find_similar(self, question: str, top_k: int = 5) -> List[SimilarQuestion]:
        if not question or not isinstance(question, str):
            return []
        try:
            return self._compute_similarity(question, top_k=top_k)
        except Exception as e:
            logger.info(f"find_similar error: {e}")
            return []

    def add_question(self, question_text: str, qid: Optional[str] = None):
        qid = qid or str(len(self.questions))
        self.questions.append({"id": qid, "question": question_text})
        # Recompute embeddings or TF-IDF as appropriate
        try:
            if self.embedding_model is not None:
                import numpy as np
                new_emb = self.embedding_model.encode([question_text], convert_to_numpy=True, show_progress_bar=False)
                if self.embeddings is None:
                    self.embeddings = new_emb
                else:
                    self.embeddings = np.vstack([self.embeddings, new_emb])
            elif self.vectorizer is not None:
                corpus = [q["question"] for q in self.questions]
                self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
        except Exception as e:
            logger.info(f"Failed to update internal representations: {e}")
