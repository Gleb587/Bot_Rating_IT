import sqlite3

DB_NAME = "users.db"

def create_table():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRYMARY KEY,
            name TEXT NOT NULL,
            age INTERGER NOT NULL,
            email TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

def get_user():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id name, age, email
        FROM users
        WHERE id = 2
        """)

    users = cursor.fetchall
    connection.close()
    return users

def add_user(name, age, email):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO users (name, age, email) VALUES(?, ?, ?)
    """, (name, age, email))

    connection.commit()
    connection.close()

def update_name(user_id, new_name):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    
    cursor.execute("""
    UPDATE users
    SET name = ?
    WHERE id = ?
    """, (new_name, user_id))

    changed = cursor.rowcount > 0

    connection.commit()
    connection.close()

    return changed

def delete_user(user_id):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    
    cursor.execute("""
    DELETE FROM users
    WHERE id = ?
    """, (user_id))

    changed = cursor.rowcount > 0

    connection.commit()
    connection.close()

    return changed
