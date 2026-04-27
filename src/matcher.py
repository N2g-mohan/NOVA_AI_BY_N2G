from sklearn.feature_extraction.text import TfidfVectorizer  # type: ignore
from sklearn.metrics.pairwise import cosine_similarity  # type: ignore

try:
    from fuzzywuzzy import fuzz # type: ignore
    FUZZY_AVAILABLE = True
except ImportError:
    FUZZY_AVAILABLE = False


class TfidfMatcher:
    def __init__(self, questions: list[str]):
        # ✅ vectorizer converts text to vectors
        self.vectorizer = TfidfVectorizer(lowercase=True)
        self.questions = questions
        self.question_vectors = self.vectorizer.fit_transform(questions)

    def best_match(self, user_input: str):
        user_input = user_input.lower()

        # First, try TF-IDF
        user_vec = self.vectorizer.transform([user_input])
        sims = cosine_similarity(user_vec, self.question_vectors)[0]

        tfidf_best_idx = sims.argmax()
        tfidf_best_score = sims[tfidf_best_idx]

        if not FUZZY_AVAILABLE:
            return tfidf_best_idx, float(tfidf_best_score)

        # Then, try fuzzy WRatio
        fuzzy_best_score = 0
        fuzzy_best_idx = 0
        for i, q in enumerate(self.questions):
            score = fuzz.WRatio(user_input, q.lower()) / 100.0
            if score > fuzzy_best_score:
                fuzzy_best_score = score
                fuzzy_best_idx = i

        # Use the higher score
        if fuzzy_best_score > tfidf_best_score:
            return fuzzy_best_idx, fuzzy_best_score
        else:
            return tfidf_best_idx, float(tfidf_best_score)
