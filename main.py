import sqlite3
from datetime import datetime

def get_db_connection():
    """Establishes a connection to the database."""
    conn = sqlite3.connect('finance.db')
    # This allows accessing columns by name
    conn.row_factory = sqlite3.Row
    return conn

def add_transaction():
    """Adds a new transaction by first letting the user choose a category."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # --- Step 1: Let user choose a category ---
    categories = cursor.execute("SELECT id, name FROM categories ORDER BY name").fetchall()
    print("\nPlease select a category:")
    for cat in categories:
        print(f"{cat['id']}. {cat['name']}")
    
    category_id = int(input("Category ID: "))
    
    # --- Step 2: Get transaction details ---
    trans_type = input("Enter transaction type (income/expense): ").lower()
    amount = float(input("Enter amount: "))
    description = input("Enter a short description (optional): ")
    date = input("Enter date (YYYY-MM-DD) or leave blank for today: ")

    if not date:
        date = datetime.now().strftime('%Y-%m-%d')
    
    # --- Step 3: Insert into the database ---
    sql = "INSERT INTO transactions (type, amount, date, description, category_id) VALUES (?, ?, ?, ?, ?)"
    cursor.execute(sql, (trans_type, amount, date, description, category_id))
    
    conn.commit()
    conn.close()
    print("Transaction added successfully!")

def generate_report():
    """Generates a spending report using a JOIN query to link transactions and categories."""
    month = input("Enter month for report (e.g., YYYY-MM): ")
    
    conn = get_db_connection()
    cursor = conn.cursor()

    # --- The "Complex" Database Query using JOIN ---
    report_sql = """
    SELECT
        c.name AS category_name,
        SUM(t.amount) AS total_amount
    FROM
        transactions t
    JOIN
        categories c ON t.category_id = c.id
    WHERE
        t.type = 'expense' AND strftime('%Y-%m', t.date) = ?
    GROUP BY
        c.name
    ORDER BY
        total_amount DESC;
    """
    
    cursor.execute(report_sql, (month,))
    results = cursor.fetchall()
    conn.close()

    if not results:
        print(f"\nNo expenses found for {month}.")
        return

    print(f"\n--- Spending Report for {month} ---")
    total_spent = 0
    for row in results:
        print(f"{row['category_name']:<20} | ₹{row['total_amount']:.2f}")
        total_spent += row['total_amount']
    print("-----------------------------------------")
    print(f"{'Total Spending':<20} | ₹{total_spent:.2f}")

def manage_categories():
    """A new function to let the user add or view categories."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    print("\n--- Category Management ---")
    print("1. View all categories")
    print("2. Add a new category")
    choice = input("Choose an option: ")
    
    if choice == '1':
        categories = cursor.execute("SELECT id, name FROM categories ORDER BY name").fetchall()
        for cat in categories:
            print(f"- {cat['name']} (ID: {cat['id']})")
    elif choice == '2':
        new_name = input("Enter new category name: ")
        try:
            cursor.execute("INSERT INTO categories (name) VALUES (?)", (new_name,))
            conn.commit()
            print(f"Category '{new_name}' added successfully.")
        except sqlite3.IntegrityError:
            print(f"Error: Category '{new_name}' already exists.")
            
    conn.close()


def main():
    """Main function to run the application menu."""
    while True:
        print("\n--- Advanced Finance Tracker ---")
        print("1. Add Transaction")
        print("2. Generate Monthly Spending Report")
        print("3. Manage Categories")
        print("4. Exit")
        choice = input("Choose an option: ")
        if choice == '1':
            add_transaction()
        elif choice == '2':
            generate_report()
        elif choice == '3':
          manage_categories()
        elif choice == '4':
             print("Goodbye!")
             break
        else:
              print("Invalid choice. Please try again.")

if __name__ == '__main__':
    main()