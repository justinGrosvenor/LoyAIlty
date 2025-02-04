import pytest
from core.agent import Agent
from core.task_manager import TaskManager
from core.plugin_loader import PluginLoader
from core.llm.deepseek_engine import DeepSeekEngine
from core.db.database import Database


@pytest.fixture(scope="module")
def agent():
    """Provides a test instance of the agent."""
    return Agent()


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
    return DeepSeekEngine(model_name="./models/deepseek-r1-34B")


@pytest.fixture(scope="function")
def mock_database():
    """Provides a temporary mock database for testing."""
    db = Database()
    yield db
    db.conn.close()
