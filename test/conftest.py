import pytest
import asyncio
from core.task_manager import TaskManager
from core.plugin_loader import PluginLoader
from core.llm.deepseek_engine import DeepSeekEngine
from core.db.database import create_agent, get_or_create_session, init_db
from core.agent import Agent
from core.prompt_formatter import PromptFormatter
import numpy as np
from core.memory import MemoryStore


@pytest.fixture(scope="module")
def task_manager():
    """Provides a test instance of the task manager."""
    return TaskManager()


@pytest.fixture(scope="module")
def plugin_loader():
    """Provides a test instance of the plugin loader."""
    return PluginLoader()


@pytest.fixture(scope="module")
def deepseek_engine():
    """Provides a test instance of the DeepSeek LLM engine."""
    return DeepSeekEngine()


@pytest.fixture(scope="function")
def mock_database():
    """Provides a temporary mock database for testing."""
    db = Database()
    yield db
    db.conn.close()


# Fixture for a predictable MemoryStore
@pytest.fixture
def memory_store():
    """
    Returns an instance of MemoryStore with a dummy _get_embedding function.
    This dummy function returns a vector where each element is the length of the text.
    This makes it easier to simulate and test similarity matching.
    """
    store = MemoryStore()

    def dummy_get_embedding(text: str):
        # For a vector of dimension 384, return an array filled with the length of the text.
        return np.full((384,), len(text), dtype=np.float32)

    store._get_embedding=dummy_get_embedding
    return store


# Fixture for creating an agent in the database
@pytest.fixture
def agent_id():
    """
    Creates a test agent in the database (or returns an existing one) and returns its id.
    """
    agent = create_agent("TestAgent")
    return agent.id


# Fixture for getting a session id for the test agent
@pytest.fixture
def session_id(agent_id):
    return get_or_create_session(agent_id)


@pytest.fixture(scope="session", autouse=True)
def initialize_db():
    """Initializes the database at the start of the test session."""
    init_db()


@pytest.fixture
def agent(monkeypatch):
    a = Agent()
    monkeypatch.setattr(
        a.memory,
        "retrieve_relevant_context",
        lambda agent_id, query, top_k=5: ["User: context"]
    )

    monkeypatch.setattr(
        a.llm, "generate",
        lambda prompt,
        max_tokens=4096,
        temperature=0.7: "Dummy response"
    )

    monkeypatch.setattr(
        a.memory,
        "store_interaction",
        lambda agent_id, session_id, user_input, response: None
    )

    return a

