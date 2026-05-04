from flask_cors import CORS
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
CORS(app)
# --- DB ---
def get_db():
    return sqlite3.connect('database.db')

# --- INIT DB ---
@app.route('/init_db')
def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute('''
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        amount REAL,
        category TEXT,
        date TEXT
    )
    ''')

    conn.commit()
    conn.close()
    return "Database initialized"

# --- ADD EXPENSE ---
@app.route('/add_expense', methods=['POST'])
def add_expense():
    data = request.json

    conn = get_db()
    c = conn.cursor()

    c.execute(
        "INSERT INTO expenses (user_id, amount, category, date) VALUES (?, ?, ?, datetime('now'))",
        (1, data['amount'], data['category'])
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Expense added"})

# --- GET EXPENSES ---
@app.route('/expenses')
def get_expenses():
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM expenses ORDER BY id DESC")
    rows = c.fetchall()

    conn.close()

    result = []
    for r in rows:
        result.append({
            "id": r[0],
            "user_id": r[1],
            "amount": r[2],
            "category": r[3],
            "date": r[4]
        })

    return jsonify(result)

# --- AI ---
@app.route('/ai')
def ai():
    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT SUM(amount) FROM expenses")
    total = c.fetchone()[0] or 0

    conn.close()

    if total > 10000:
        return jsonify({"advice": "Warning: your spending is high"})
    else:
        return jsonify({"advice": "Your spending is under control"})

# --- RUN ---
if __name__ == '__main__':
    app.run(debug=True)