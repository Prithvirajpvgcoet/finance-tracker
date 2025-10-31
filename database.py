import sqlite3
import hashlib

def init_db():
    """Initializes the database with all tables, constraints, and a view."""
    conn = sqlite3.connect('finance.db')
    cursor = conn.cursor()

    # Create admins table for login/registration
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL
    );
    """)

    # Create categories table with a UNIQUE constraint
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE
    );
    """)

    # Create transactions table with all constraints
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
        amount REAL NOT NULL CHECK(amount > 0),
        date TEXT NOT NULL,
        description TEXT,
        category_id INTEGER NOT NULL,
        FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE CASCADE
    );
    """)

    # Create a view for simplified reporting
    cursor.execute("""
    CREATE VIEW IF NOT EXISTS v_TransactionDetails AS
    SELECT
        t.id,
        t.type,
        t.amount,
        t.date,
        t.description,
        c.name AS category_name,
        c.id AS category_id
    FROM
        transactions t
    JOIN
        categories c ON t.category_id = c.id;
    """)

    # Insert default categories if empty
    cursor.execute("SELECT COUNT(*) FROM categories")
    if cursor.fetchone()[0] == 0:
        default_categories = ['Food', 'Transport', 'Salary', 'Utilities', 'Entertainment']
        cursor.executemany("INSERT INTO categories (name) VALUES (?)", [(cat,) for cat in default_categories])

    # Add default admin if none
    cursor.execute("SELECT COUNT(*) FROM admins")
    if cursor.fetchone()[0] == 0:
        default_username = "admin"
        default_password = hashlib.sha256("admin123".encode()).hexdigest()
        cursor.execute("INSERT INTO admins (username, password) VALUES (?, ?)", (default_username, default_password))

    conn.commit()
    conn.close()
    print("✅ Database has been initialized successfully.")

if __name__ == '__main__':
    init_db()
