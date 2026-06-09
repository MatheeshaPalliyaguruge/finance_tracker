from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)


def get_db():
    conn = sqlite3.connect('finances.db')
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            note TEXT,
            date TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


@app.route('/')
def index():
    conn = get_db()
    transactions = conn.execute(
        'SELECT * FROM transactions ORDER BY date DESC'
    ).fetchall()

    total_income = conn.execute(
        "SELECT SUM(amount) FROM transactions WHERE type='income'"
    ).fetchone()[0] or 0

    total_expenses = conn.execute(
        "SELECT SUM(amount) FROM transactions WHERE type='expense'"
    ).fetchone()[0] or 0

    balance = total_income - total_expenses
    conn.close()

    return render_template('index.html',
                           transactions=transactions,
                           total_income=total_income,
                           total_expenses=total_expenses,
                           balance=balance
                           )


@app.route('/add', methods=['POST'])
def add_transaction():
    type_ = request.form['type']
    category = request.form['category']
    amount = float(request.form['amount'])
    note = request.form['note']
    date = datetime.now().strftime('%Y-%m-%d %H:%M')

    conn = get_db()
    conn.execute(
        'INSERT INTO transactions (type, category, amount, note, date) VALUES (?, ?, ?, ?, ?)',
        (type_, category, amount, note, date)
    )
    conn.commit()
    conn.close()
    return redirect('/')


@app.route('/delete/<int:id>')
def delete_transaction(id):
    conn = get_db()
    conn.execute('DELETE FROM transactions WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect('/')


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
