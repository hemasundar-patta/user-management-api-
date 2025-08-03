import sqlite3
import os
import bcrypt

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'users.db')

def init_db():
    """Initializes the database with a secure schema and sample data."""
    if os.path.exists(DATABASE_PATH):
        print("Database already exists. Skipping initialization.")
        return

    # Create the instance directory if it doesn't exist
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # Create the users table with a secure schema
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    ''')

    # Hash the sample passwords
    hashed_password1 = bcrypt.hashpw(b'password123', bcrypt.gensalt()).decode('utf-8')
    hashed_password2 = bcrypt.hashpw(b'secret456', bcrypt.gensalt()).decode('utf-8')
    hashed_password3 = bcrypt.hashpw(b'qwerty789', bcrypt.gensalt()).decode('utf-8')

    # Insert sample users with hashed passwords
    cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                   ('John Doe', 'john@example.com', hashed_password1))
    cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                   ('Jane Smith', 'jane@example.com', hashed_password2))
    cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                   ('Bob Johnson', 'bob@example.com', hashed_password3))

    conn.commit()
    conn.close()

    print("Database initialized successfully with sample data.")

if __name__ == '__main__':
    init_db()