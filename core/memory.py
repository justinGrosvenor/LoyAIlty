import os
import faiss
import numpy as np
from sqlmodel import select, desc
from transformers import AutoTokenizer
from sentence_transformers import SentenceTransformer
from core.db.database import get_session, Interaction, clear_agent_interactions
from config.settings import settings
from config.logging_config import get_logger

logger = get_logger(__name__)


class MemoryStore:
    FAISS_INDEX_PATH = "faiss_index.bin"

    def __init__(self, model_name=f"sentence-transformers/{settings.embeddings_model_name}"):
        """Initializes the memory store with FAISS for fast retrieval and DuckDB for structured storage."""
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.embedding_model = SentenceTransformer(model_name)
        self.index = faiss.IndexFlatL2(384)  # FAISS expects float32 vectors
        self.embeddings = []  # In-memory storage for text

        # Load persisted FAISS index if exists
        self._load_index()

    def _load_index(self):
        """Loads FAISS index from disk if it exists."""
        if os.path.exists(self.FAISS_INDEX_PATH):
            try:
                self.index = faiss.read_index(self.FAISS_INDEX_PATH)
                logger.info(f"Loaded FAISS index from {self.FAISS_INDEX_PATH} with {self.index.ntotal} vectors.")

                # Rebuild embeddings list from DuckDB to match FAISS index order
                with get_session() as session:
                    statement = select(Interaction).order_by(Interaction.id)
                    results = session.exec(statement).all()
                    for interaction in results:
                        if interaction.role == "User":
                            self.embeddings.append(f"User: {interaction.message}")
                        else:
                            self.embeddings.append(f"Agent: {interaction.message}")
                logger.info(f"Rebuilt embeddings list with {len(self.embeddings)} entries.")
            except Exception as e:
                logger.warning(f"Failed to load FAISS index: {e}. Starting with empty index.")
                self.index = faiss.IndexFlatL2(384)
                self.embeddings = []
        else:
            logger.info("No existing FAISS index found. Starting fresh.")

    def _save_index(self):
        """Saves FAISS index to disk."""
        try:
            faiss.write_index(self.index, self.FAISS_INDEX_PATH)
            logger.debug(f"FAISS index saved to {self.FAISS_INDEX_PATH}")
        except Exception as e:
            logger.error(f"Failed to save FAISS index: {e}")

    def _get_embedding(self, text: str):
        """Encodes text into an embedding vector and converts to float32."""
        # Convert to numpy array of type float32
        return np.array(self.embedding_model.encode([text])[0], dtype=np.float32)

    def store_interaction(self, agent_id, session_id, user_input, response):
        """Stores interactions both in FAISS (for fast search) and in DuckDB (for persistence)."""
        user_entry = f"User: {user_input}"
        ai_entry = f"Agent: {response}"

        # Convert the embedding to np.float32
        user_embedding = self._get_embedding(user_entry)
        agent_embedding = self._get_embedding(ai_entry)
        self.index.add(user_embedding.reshape(1, -1))
        self.index.add(agent_embedding.reshape(1, -1))
        self.embeddings.append(user_entry)
        self.embeddings.append(ai_entry)

        # Store to DuckDB
        user_interaction = Interaction(
            agent_id=agent_id,
            session_id=session_id,
            role="User",
            sender="User",
            message=user_input,
            embedding=str(user_embedding.tolist()),
        )
        agent_interaction = Interaction(
            agent_id=agent_id,
            session_id=session_id,
            role="Agent",
            sender="Agent",
            message=response,
            embedding=str(agent_embedding.tolist()),
        )
        with get_session() as session:
            session.add(user_interaction)
            session.add(agent_interaction)
            session.commit()
        logger.debug(f"Stored interaction for agent {agent_id}: {len(user_input)} chars input, {len(response)} chars response")

        # Persist FAISS index to disk
        self._save_index()

    def retrieve_relevant_context(self, agent_id: int, query: str, top_k: int = 5):
        """Retrieves context solely using FAISS."""
        if self.index.ntotal == 0:
            return []

        # np.float32 array
        query_embedding = self._get_embedding(query)
        k = min(top_k, self.index.ntotal)
        distances, indices = self.index.search(query_embedding.reshape(1, -1), k=k)

        # Ensure valid indices before accessing the in-memory embeddings list
        valid_indices = [i for i in indices[0] if i < len(self.embeddings)]
        return [self.embeddings[i] for i in valid_indices]

    def retrieve_relevant_context_combined(self, agent_id: int, query: str, top_k: int = 5, fallback_k: int = 5):
        faiss_context = self.retrieve_relevant_context(agent_id, query, top_k)
        if len(faiss_context) >= top_k:
            return faiss_context[:top_k]

        from core.db.database import get_session, Interaction
        fallback_context = []
        with get_session() as session:
            statement = (
                select(Interaction)
                .where(Interaction.agent_id == agent_id)
                .order_by(desc(Interaction.timestamp))
                .limit(fallback_k)
            )
            results = session.exec(statement).all()
            for interaction in results:
                fallback_context.append(f"User: {interaction.message}")

        combined = []
        for context in faiss_context + fallback_context:
            if context not in combined:
                combined.append(context)

        return combined[:top_k]

    def clear_memory(self, agent_id):
        """Clears all stored interactions for a specific agent."""
        self.embeddings.clear()
        self.index.reset()
        clear_agent_interactions(agent_id)
        logger.info(f"Cleared all memory for agent {agent_id}")

        # Delete persisted FAISS index
        if os.path.exists(self.FAISS_INDEX_PATH):
            try:
                os.remove(self.FAISS_INDEX_PATH)
                logger.info(f"Deleted FAISS index file: {self.FAISS_INDEX_PATH}")
            except Exception as e:
                logger.error(f"Failed to delete FAISS index file: {e}")
