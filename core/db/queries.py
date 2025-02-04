import duckdb


class MemoryQueries:
    def __init__(self):
        self.conn = duckdb.connect("memory_store.db")

    def create_tables(self):
        """Creates the interactions table with AI persona support."""
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT DEFAULT 'default',
                user_message TEXT,
                ai_response TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

    def insert_interaction(self, user_message, ai_response, role):
        """Stores a conversation exchange under the given AI persona."""
        self.conn.execute(
            "INSERT INTO interactions (role, user_message, ai_response) VALUES (?, ?, ?)",
            (role, user_message, ai_response)
        )

    def get_recent_interactions(self, role, top_k=5):
        """Retrieves recent interactions for the given AI persona."""
        return self.conn.execute(
            "SELECT user_message, ai_response FROM interactions WHERE role = ? ORDER BY timestamp DESC LIMIT ?",
            (role, top_k)
        ).fetchall()
