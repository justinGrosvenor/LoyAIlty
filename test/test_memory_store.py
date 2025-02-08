from core.db.database import get_session, Interaction, select, init_db
init_db()


def test_store_interaction(memory_store, agent_id, session_id):
    """
    Test that storing an interaction adds one vector to FAISS and two entries to the in-memory list.
    (In your current implementation, both the user and AI text are stored in self.embeddings.)
    """
    user_input = "test"
    response = "This is a response."
    memory_store.store_interaction(agent_id, session_id, user_input, response)

    # FAISS index should now have one vector
    assert memory_store.index.ntotal == 2
    # The in-memory embeddings list should have 2 entries (user entry and agent response)
    assert len(memory_store.embeddings) == 2
    # Check that the first entry is the formatted user input.
    assert memory_store.embeddings[0] == "User: test"


def test_retrieve_relevant_context(memory_store, agent_id, session_id):
    """
    Test that retrieving context from FAISS returns the stored user text when queried with the same text.
    In this test we store an interaction and then query with the exact stored string.
    """
    user_input = "hello"
    response = "Hi there!"
    memory_store.store_interaction(agent_id, session_id, user_input, response)

    # We stored "User: hello" as the text in the FAISS index.
    # Query using the exact same string.
    retrieved = memory_store.retrieve_relevant_context(agent_id, "User: hello", top_k=5)
    # The retrieval should include "User: hello"
    assert "User: hello" in retrieved


def test_retrieve_relevant_context_combined(memory_store, agent_id, session_id):
    """
    Test that if the FAISS index is empty (or does not have enough entries),
    the combined retrieval falls back to querying DuckDB.
    """
    # First, clear in‑memory data (this will reset FAISS and self.embeddings).
    memory_store.clear_memory(agent_id)

    # Manually insert an interaction into the database (simulate fallback data)
    with get_session() as session:
        interaction = Interaction(
            agent_id=agent_id,
            session_id=session_id,
            role="User",
            sender="User",
            message="fallback message",
            embedding="[0]*384"  # Dummy embedding string
        )
        session.add(interaction)
        session.commit()

    # Since the FAISS index is empty, the combined retrieval should use the fallback.
    combined = memory_store.retrieve_relevant_context_combined(agent_id, "User: fallback message", top_k=5, fallback_k=5)
    # Check that the fallback message (with prefix) appears in the combined results.
    assert "User: fallback message" in combined


def test_clear_memory(memory_store, agent_id, session_id):
    """
    Test that after clearing memory, both the FAISS index and in-memory text list are empty,
    and that database interactions for the agent are removed.
    """
    memory_store.store_interaction(agent_id, session_id, "clear test", "Response for clear test")

    # Ensure that FAISS has at least one vector
    assert memory_store.index.ntotal > 0
    # Clear memory for this agent.
    memory_store.clear_memory(agent_id)

    # FAISS index should be empty.
    assert memory_store.index.ntotal == 0
    # In-memory embeddings list should be empty.
    assert len(memory_store.embeddings) == 0

    # Also verify that the database has no interactions for this agent.
    with get_session() as session:
        statement = select(Interaction).where(Interaction.agent_id == agent_id)
        results = session.exec(statement).all()
        assert len(results) == 0
