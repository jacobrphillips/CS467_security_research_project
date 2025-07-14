from flask import Flask, render_template
import psycopg2
import os

# Citation for the following web service configuration:
# Date: 14th July 2025
# Adapted from: Copilot Chat suggestion
# Source URL: \docs\Copilot-Chat-1.pdf

app = Flask(__name__)

DATABASE_URL = os.environ.get('DATABASE_URL')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard', methods=['GET'])
def dashboard():
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()
        cur.execute("SELECT * FROM cs467.users;")
        rows = cur.fetchall()
        if rows:
            return str(rows)
        else:
            return "No users found."
    except Exception as e:
        return f"Database error: {e}"

if __name__ == '__main__':
    app.run(host='0.0.0.0')