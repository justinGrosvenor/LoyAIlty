import sqlite3


class Database:
    def __init__(self):
        self.conn = sqlite3.connect("data/loyailty.db", check_same_thread=False)
        self.cursor = self.conn.cursor()
        self._create_tables()

    def _create_tables(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                id INTEGER PRIMARY KEY, 
                ai_name TEXT UNIQUE,
                profile_pic TEXT
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY, 
                user_message TEXT,
                ai_response TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        self.conn.commit()

    def get_ai_name(self):
        try:
            self.cursor.execute("SELECT ai_name FROM user_settings LIMIT 1")
            row=self.cursor.fetchone()
            return row[0] if row else None
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return None

    def get_ai_details(self):
        try:
            self.cursor.execute("SELECT ai_name, profile_pic FROM user_settings LIMIT 1")
            row=self.cursor.fetchone()
            return row if row else (None, None)
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return (None, None)

    def save_ai_details(self, ai_name, profile_pic):
        try:
            self.cursor.execute("INSERT OR REPLACE INTO user_settings (id, ai_name, profile_pic) VALUES (1, ?, ?)",
                                (ai_name, profile_pic))
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Database error: {e}")

    def update_profile_picture(self, profile_pic):
        try:
            self.cursor.execute("UPDATE user_settings SET profile_pic = ? WHERE id = 1", (profile_pic,))
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Database error: {e}")

    def reset_ai_settings(self):
        try:
            self.cursor.execute("DELETE FROM user_settings")
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Database error: {e}")

    def save_chat_message(self, user_message, ai_response):
        try:
            self.cursor.execute("INSERT INTO chat_history (user_message, ai_response) VALUES (?, ?)",
                                (user_message, ai_response))
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Database error: {e}")

    def get_chat_history(self, limit=50):
        try:
            self.cursor.execute(
                "SELECT user_message, ai_response, timestamp FROM chat_history ORDER BY timestamp DESC LIMIT ?",
                (limit,))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return []
