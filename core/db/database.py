from sqlmodel import SQLModel, Field, create_engine, Session, select
from datetime import datetime
from typing import Optional, List
from sqlalchemy import Sequence, desc, delete
from config.logging_config import get_logger

logger = get_logger(__name__)


def id_field(table_name: str):
    """Creates an auto-incrementing ID field using SQLAlchemy sequences for DuckDB."""
    sequence = Sequence(f"{table_name}_id_seq")
    return Field(
        default=None,
        primary_key=True,
        sa_column_args=[sequence],
        sa_column_kwargs={"server_default": sequence.next_value()},
    )


class Agent(SQLModel, table=True):
    id: Optional[int] = id_field("agent")
    name: str = Field(unique=True, nullable=False)
    profile_pic: Optional[str] = None


class SessionData(SQLModel, table=True):
    id: Optional[int] = id_field("sessiondata")
    agent_id: int = Field(foreign_key="agent.id")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Interaction(SQLModel, table=True):
    id: Optional[int] = id_field("interaction")
    agent_id: int = Field(foreign_key="agent.id", nullable=False)
    session_id: int = Field(foreign_key="sessiondata.id", nullable=False)
    role: str = Field(nullable=False)
    sender: str = Field(nullable=False)
    message: str = Field(nullable=False)
    embedding: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class MemoryEntry(SQLModel, table=True):
    __tablename__ = 'memoryentry'
    id: Optional[int] = id_field("memoryentry")
    agent_id: int = Field(foreign_key="agent.id")
    interaction_id: int = Field(foreign_key="interaction.id")
    embedding: str = Field(nullable=False)


DATABASE_URL = "duckdb:///loyailty.db"
engine = create_engine(DATABASE_URL, connect_args={"read_only": False})


def init_db():
    """Initializes the DuckDB database and creates all tables."""
    SQLModel.metadata.create_all(engine)


def get_session():
    """Creates and returns a new SQLModel session."""
    return Session(engine)


def get_agent(name: str) -> Agent:
    """Retrieves an agent by name."""
    with get_session() as session:
        statement = select(Agent).where(Agent.name == name)
        return session.exec(statement).first()


def get_agent_by_id(agent_id: int):
    with get_session() as session:
        statement = select(Agent).where(Agent.id == agent_id)
        return session.exec(statement).first()


def get_selected_agent():
    """Retrieves the last used AI agent (or the first available one)."""
    with get_session() as session:
        statement = select(Agent).order_by(Agent.id)
        return session.exec(statement).first()


def create_agent(name: str, profile_pic: Optional[str] = None):
    """Creates an AI agent in the database."""
    with get_session() as session:
        # Check if agent exists
        statement = select(Agent).where(Agent.name == name)
        existing_agent = session.exec(statement).first()

        if existing_agent:
            logger.info(f"Agent '{name}' already exists")
            return existing_agent

        # Create new agent
        agent = Agent(name=name, profile_pic=profile_pic)
        session.add(agent)
        session.commit()
        session.refresh(agent)
        logger.info(f"Created new AI agent: {name}")
        return agent


def save_interaction(agent_id: int, session_id: int, sender: str, message: str):
    with get_session() as session:
        new_interaction = Interaction(agent_id=agent_id, session_id=session_id, sender=sender, message=message)
        session.add(new_interaction)
        session.commit()


def get_recent_interactions(agent_id: int, limit: int = 50):
    with get_session() as session:
        statement = select(Interaction).where(
            Interaction.agent_id == agent_id
        ).order_by(Interaction.timestamp.desc()).limit(limit)
        return session.exec(statement).all()


def clear_agent_interactions(agent_id: int):
    with get_session() as session:
        # Single statement: DELETE from Interaction where agent_id=...
        session.exec(
            delete(Interaction).where(Interaction.agent_id == agent_id)
        )
        session.commit()


def get_or_create_session(agent_id: int):
    """Fetches the latest session or creates a new one for an agent."""
    with get_session() as session:
        statement = select(SessionData).where(
            SessionData.agent_id == agent_id
        ).order_by(SessionData.timestamp.desc())
        existing_session = session.exec(statement).first()

        if existing_session:
            return existing_session.id  # ✅ Use existing session

        # ✅ Create new session if none exists
        new_session = SessionData(agent_id=agent_id)
        session.add(new_session)
        session.commit()
        session.refresh(new_session)
        return new_session.id


# if __name__ == '__main__':
#     init_db()
