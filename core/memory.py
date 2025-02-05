import faiss
import numpy as np
from sqlmodel import select, desc
from transformers import AutoTokenizer
from sentence_transformers import SentenceTransformer
from core.db.database import get_session, Interaction


class MemoryStore:
    def __init__(self, model_name="sentence-transformers/all-MiniLM-L6-v2"):
        """Initializes the memory store with FAISS for fast retrieval and DuckDB for structured storage."""
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.embedding_model = SentenceTransformer(model_name)
        self.index = faiss.IndexFlatL2(384)  # Vector storage
        self.embeddings = []  # In-memory storage for text
        with get_session() as session:
            self.session = session

    def _get_embedding(self, text: str):
        """Encodes text into an embedding vector."""
        return self.embedding_model.encode([text])[0].tolist()

    def store_interaction(self, agent_id, session_id, user_input, response):
        """Stores interactions both in FAISS (for fast search) and in DuckDB (for persistence)."""
        user_entry = f"User: {user_input}"
        ai_entry = f"Agent: {response}"

        user_embedding = self._get_embedding(user_entry)
        self.index.add(np.array([user_embedding]))
        self.embeddings.append(user_entry)
        self.embeddings.append(ai_entry)

        with get_session() as session:
            interaction = Interaction(
                agent_id=agent_id,
                session_id=session_id,
                role="User",
                sender="User",
                message=user_input,
                embedding=str(user_embedding),
            )
            session.add(interaction)
            session.commit()

    def retrieve_relevant_context(self, agent_id: int, query: str, top_k: int = 5):
        if self.index.ntotal == 0:
            return []

        query_embedding = self._get_embedding(query)
        k = min(top_k, self.index.ntotal)
        distances, indices = self.index.search(np.array([query_embedding]), k)

        # ✅ Ensure valid indices before accessing them
        valid_indices = [i for i in indices[0] if i < len(self.embeddings)]
        return [self.embeddings[i] for i in valid_indices if "User:" in self.embeddings[i]]

    def clear_memory(self, agent_id):
        """Clears all stored interactions for a specific agent."""
        self.embeddings.clear()
        self.index.reset()
        with self.session as session:
            session.exec(select(Interaction).where(Interaction.agent_id == agent_id).delete())
            session.commit()
