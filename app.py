from flask import Flask, request, redirect, jsonify
import sqlite3, string, random

app = Flask(__name__)
DB = "urls.db"

def init_db():
    with sqlite3.connect(DB) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS urls (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            short_code TEXT UNIQUE,
                            long_url TEXT)''')

def generate_code(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

@app.route('/shorten', methods=['POST'])
def shorten():
    long_url = request.json.get("url")
    code = generate_code()
    with sqlite3.connect(DB) as conn:
        conn.execute("INSERT INTO urls (short_code, long_url) VALUES (?, ?)", (code, long_url))
    return jsonify({"short_url": f"http://localhost:5000/{code}"}), 201

@app.route('/<code>')
def redirect_url(code):
    with sqlite3.connect(DB) as conn:
        row = conn.execute("SELECT long_url FROM urls WHERE short_code=?", (code,)).fetchone()
    if row:
        return redirect(row[0])
    return jsonify({"error": "URL not found"}), 404

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
