import duckdb
import numpy as np
from sentence_transformers import SentenceTransformer
from datetime import datetime
from core.db.queries import MemoryQueries


class MemoryStore:
    def __init__(self):
        """Initializes memory storage using DuckDB for persistence."""
        self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        self.conn = duckdb.connect("memory_store.db")
        self.queries = MemoryQueries(self.conn)
        self.queries.create_tables()

    def _get_embedding(self, text: str):
        """Generates an embedding for a given text."""
        return self.model.encode([text])[0]

    def store_interaction(self, user_input, response):
        """Stores user input and AI response in DuckDB."""
        embedding = self._get_embedding(user_input).tobytes()
        timestamp = datetime.now().isoformat()

        self.queries.insert_interaction(user_input, response, embedding, timestamp)

    def retrieve_relevant_context(self, query, top_k=5):
        """Retrieves relevant past user interactions using DuckDB and ranks them based on semantic similarity."""
        query_embedding = self._get_embedding(query)

        # Retrieve all stored interactions
        all_results = self.queries.get_recent_interactions(top_k * 2)  # Fetch more to rank

        if not all_results:
            return []

        def compute_similarity(row):
            """Computes cosine similarity using np.inner() instead of np.dot()."""
            similarity_score = np.inner(self._get_embedding(row[0]), query_embedding)  # ✅ More stable than np.dot()
            return similarity_score

        # Compute similarity scores
        ranked_results = sorted(all_results, key=compute_similarity, reverse=True)

        return [row[0] for row in ranked_results[:top_k]]

    def clear_memory(self):
        """Clears all stored interactions from memory."""
        self.queries.delete_all_interactions()
        print("✅ All stored memory has been cleared.")
