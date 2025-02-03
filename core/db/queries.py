import duckdb


class MemoryQueries:
    def __init__(self, conn):
        """Initializes the query handler for DuckDB memory storage."""
        self.conn = conn
        self.create_tables()

    def create_tables(self):
        """Creates necessary tables if they do not exist."""
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id BIGINT PRIMARY KEY,
                user_input TEXT NOT NULL,
                ai_response TEXT NOT NULL,
                embedding BLOB,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # ✅ Add an index on timestamp for faster queries
        self.conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp ON interactions (timestamp)
        """)

    def insert_interaction(self, user_input, ai_response, embedding, timestamp):
        """Inserts a new interaction into the database."""
        self.conn.execute(
            """INSERT INTO interactions (id, user_input, ai_response, embedding, timestamp)
               VALUES ((SELECT COALESCE(MAX(id) + 1, 1) FROM interactions), ?, ?, ?, ?)""",
            (user_input, ai_response, embedding, timestamp)
        )

    def get_recent_interactions(self, top_k=5):
        """Retrieves the most recent user interactions."""
        return self.conn.execute(
            """
            SELECT user_input FROM interactions
            ORDER BY timestamp DESC
            LIMIT ?
            """, (top_k,)
        ).fetchall()

    def delete_all_interactions(self):
        """Deletes all stored interactions."""
        self.conn.execute("DELETE FROM interactions")
        print("✅ All memory interactions cleared.")
