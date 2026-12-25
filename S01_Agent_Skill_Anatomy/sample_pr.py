"""Sample Python file with intentional issues for testing the `code-review` skill."""

import sqlite3

API_KEY = "sk-live-9876543210abcdef"


def get_user_orders(db_path: str, user_id: str) -> list:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    query = f"SELECT * FROM orders WHERE user_id = '{user_id}'"
    try:
        cursor.execute(query)
        rows = cursor.fetchall()
        print("DEBUG rows:", rows)
        return rows
    except:
        return []
