from sqlmodel import select, desc
from core.db.database import get_session, Interaction
from sentence_transformers import SentenceTransformer


class MemoryStore:
    def __init__(self):
        self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        self.session = get_session()

    def _get_embedding(self, text: str):
        """Generates an embedding for a given text."""
        return self.model.encode([text])[0].tolist()

    def retrieve_relevant_context(self, agent_id: int, role: str = "default", top_k: int = 5):
        """Retrieves relevant past interactions using DuckDB for a specific AI persona."""
        statement = (
            select(Interaction.message)
            .where(Interaction.agent_id == agent_id, Interaction.role == role)
            .order_by(desc(Interaction.timestamp))
            .limit(top_k)
        )
        results = self.session.exec(statement).all()
        return results

    def store_interaction(self, agent_id, session_id, user_input, response):
        """Stores the user and AI messages in the database with a valid session_id."""
        embedding = self._get_embedding(user_input)

        interaction = Interaction(
            agent_id=agent_id,
            session_id=session_id,
            role="User",
            sender="User",
            message=user_input,
            embedding=str(embedding),
        )

        self.session.add(interaction)
        self.session.commit()

    def clear_memory(self, agent_id):
        """Clears all stored interactions from memory for a specific agent."""
        with self.session as session:
            session.exec(select(Interaction).where(Interaction.agent_id == agent_id).delete())
            session.commit()
