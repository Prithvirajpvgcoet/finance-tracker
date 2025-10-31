from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import hashlib

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})  # Allow frontend access

def get_db_connection():
    conn = sqlite3.connect('finance.db')
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    """Hash the password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()

# ==========================
# ADMIN AUTH ENDPOINTS
# ==========================

@app.route('/api/register', methods=['POST'])
def register_admin():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO admins (username, password) VALUES (?, ?)",
                       (username, hash_password(password)))
        conn.commit()
        conn.close()
        return jsonify({'message': 'Admin registered successfully'}), 201
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error': 'Username already exists'}), 409


@app.route('/api/login', methods=['POST'])
def login_admin():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM admins WHERE username = ? AND password = ?",
                   (username, hash_password(password)))
    admin = cursor.fetchone()
    conn.close()

    if admin:
        return jsonify({'message': 'Login successful', 'username': username}), 200
    else:
        return jsonify({'error': 'Invalid username or password'}), 401


# ==========================
# FINANCE TRACKER ENDPOINTS
# ==========================

@app.route('/api/categories', methods=['GET'])
def get_categories():
    conn = get_db_connection()
    categories = conn.execute("SELECT id, name FROM categories ORDER BY name").fetchall()
    conn.close()
    return jsonify([dict(row) for row in categories])


@app.route('/api/transactions', methods=['POST'])
def add_transaction():
    data = request.get_json()
    conn = get_db_connection()
    sql = "INSERT INTO transactions (type, amount, date, description, category_id) VALUES (?, ?, ?, ?, ?)"
    cursor = conn.cursor()
    cursor.execute(sql, (
        data['type'], data['amount'], data['date'], data.get('description', ''), data['category_id']
    ))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Transaction added successfully'}), 201


@app.route('/api/report', methods=['GET'])
def get_report():
    month = request.args.get('month', '')
    report_type = request.args.get('type', 'expense')
    conn = get_db_connection()

    report_sql = """
    SELECT
        category_name,
        SUM(amount) AS total_amount
    FROM
        v_TransactionDetails
    WHERE
        type = ? AND strftime('%Y-%m', date) = ?
    GROUP BY
        category_name
    ORDER BY
        total_amount DESC;
    """
    report = conn.execute(report_sql, (report_type, month)).fetchall()
    conn.close()
    return jsonify([dict(row) for row in report])


@app.route('/api/summary', methods=['GET'])
def get_summary():
    month = request.args.get('month', '')
    conn = get_db_connection()

    income_sql = "SELECT SUM(amount) AS total FROM v_TransactionDetails WHERE type = 'income' AND strftime('%Y-%m', date) = ?"
    expense_sql = "SELECT SUM(amount) AS total FROM v_TransactionDetails WHERE type = 'expense' AND strftime('%Y-%m', date) = ?"

    total_income = conn.execute(income_sql, (month,)).fetchone()['total'] or 0
    total_expense = conn.execute(expense_sql, (month,)).fetchone()['total'] or 0
    conn.close()

    net_savings = total_income - total_expense
    return jsonify({
        'total_income': total_income,
        'total_expense': total_expense,
        'net_savings': net_savings
    })


if __name__ == '__main__':
    app.run(debug=True)
