from flask import Flask, request, redirect, render_template
import sqlite3
import string
import random

app = Flask(__name__)

DATABASE = "urls.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_database():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_url TEXT NOT NULL,
            short_code TEXT UNIQUE NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def generate_short_code(length=6):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/shorten", methods=["POST"])
def shorten_url():

    original_url = request.form["url"]

    short_code = generate_short_code()

    conn = get_db_connection()

    conn.execute(
        "INSERT INTO urls (original_url, short_code) VALUES (?, ?)",
        (original_url, short_code)
    )

    conn.commit()
    conn.close()

    short_url = request.host_url + short_code

    return render_template(
        "index.html",
        short_url=short_url
    )


@app.route("/<short_code>")
def redirect_url(short_code):

    conn = get_db_connection()

    url = conn.execute(
        "SELECT original_url FROM urls WHERE short_code = ?",
        (short_code,)
    ).fetchone()

    conn.close()

    if url:
        return redirect(url["original_url"])

    return "Short URL not found", 404


if __name__ == "__main__":
    create_database()
    app.run(debug=True)