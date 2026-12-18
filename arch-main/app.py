from flask import Flask, render_template, request, jsonify, session, redirect
from llama_cpp import Llama
import sqlite3
import hashlib

REPO_ID = "bartowski/Qwen2.5-0.5B-Instruct-GGUF"
FILENAME = "Qwen2.5-0.5B-Instruct-Q4_K_M.gguf"

print(f"Загрузка модели {FILENAME} из {REPO_ID}...")
llm = Llama.from_pretrained(
    repo_id=REPO_ID,
    filename=FILENAME,
    n_ctx=2048,
    verbose=False
)
print("Модель успешно загружена.")

app = Flask(__name__)
app.secret_key = "1581"

DB_FILE = "app.db"

def connect():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = connect()
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        email TEXT UNIQUE,
        password_hash TEXT,
        balance REAL DEFAULT 0
    )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        amount REAL,
        type TEXT,
        cost REAL,
        description TEXT,
        balance_after REAL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )''')
    conn.commit()
    conn.close()

init_db()

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

@app.route('/api/user_register', methods=['POST'])
def user_register():
    req = request.get_json()
    name = req.get('name')
    email = req.get('email')
    password = req.get('password')

    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute('SELECT id FROM users WHERE email = ?', (email,))
        if cur.fetchone():
            return jsonify({'error': 'Пользователь с таким email уже существует'}), 400

        cur.execute(
            'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
            (name, email, hash_password(password))
        )
        conn.commit()
    finally:
        conn.close()

    return jsonify({'ok': True})

@app.route('/api/login', methods=['POST'])
def login():
    req = request.get_json()
    email = req.get('email')
    password = req.get('password')

    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute('SELECT id, username, email, password_hash FROM users WHERE email = ?', (email,))
        user = cur.fetchone()
    finally:
        conn.close()

    if not user:
        return jsonify({'error': 'Пользователь с такой почтой не найден'}), 404

    if user['password_hash'] != hash_password(password):
        return jsonify({'error': 'Неверный пароль'}), 401

    session.clear()
    session['user_id'] = user['id']
    session['username'] = user['username']

    return jsonify({
        'id': user['id'],
        'username': user['username'],
        'email': user['email']
    })

@app.route('/api/chat', methods=['POST'])
def api_chat():
    if 'user_id' not in session:
        return jsonify({'error': 'не авторизован'}), 401

    req = request.get_json(silent=True) or {}
    message = (req.get('message') or '').strip()
    if not message:
        return jsonify({'error': 'пустое сообщение'}), 400

    prompt = f"<|im_start|>system\nТы полезный ассистент. Отвечай кратко и по-русски.<|im_end|>\n<|im_start|>user\n{message}<|im_end|>\n<|im_start|>assistant\n"

    output = llm(
        prompt,
        max_tokens=150,
        temperature=0.7,
        stop=["<|im_end|>"]
    )
    reply = output['choices'][0]['text'].strip()
    return jsonify({'reply': reply})

@app.route('/api/deposit', methods=['POST'])
def api_deposit():
    if 'user_id' not in session:
        return jsonify({'error': 'не авторизован'}), 401

    amount = 100
    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute('SELECT balance FROM users WHERE id = ?', (session['user_id'],))
        row = cur.fetchone()
        if not row:
            return jsonify({'error': 'пользователь не найден'}), 404

        new_balance = float(row['balance'] or 0) + amount
        cur.execute('UPDATE users SET balance = ? WHERE id = ?',
                    (new_balance, session['user_id']))
        cur.execute(
            '''INSERT INTO transactions (user_id, amount, type, description, balance_after)
               VALUES (?, ?, 'deposit', ?, ?)''',
            (session['user_id'], amount, 'Пополнение на 100 ₽', new_balance)
        )
        conn.commit()
    finally:
        conn.close()

    return jsonify({'balance': new_balance})

@app.route('/profile')
def profile_page():
    if 'user_id' not in session:
        return redirect('/login')

    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute('SELECT id, username, email, balance FROM users WHERE id = ?', (session['user_id'],))
        user = cur.fetchone()
    finally:
        conn.close()

    if not user:
        session.clear()
        return redirect('/login')

    return render_template('profile.html', user=user)

@app.route('/logout', methods=['POST'])
def api_logout():
    session.clear()
    return redirect('/login')

@app.route('/transactions')
def transactions_page():
    if 'user_id' not in session:
        return redirect('/login')

    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute(
            '''SELECT id, amount, type, cost, description, balance_after, created_at
               FROM transactions
               WHERE user_id = ?
               ORDER BY created_at DESC, id DESC''',
            (session['user_id'],)
        )
        transactions = cur.fetchall()
    finally:
        conn.close()

    return render_template('transactions.html', transactions=transactions)

@app.route("/")
def registration():
    return render_template('registration.html')

@app.route("/login")
def login_page():
    return render_template('login.html')

if __name__ == '__main__':
    app.run(debug=False)