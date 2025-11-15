from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

# ---------- DATABASE INITIALIZATION ----------
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS records(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor TEXT,
            litres REAL,
            rate REAL,
            amount REAL,
            date TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- HOME (FORM PAGE) ----------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        vendor = request.form["vendor"]
        litres = float(request.form["litres"])
        rate = float(request.form["rate"])
        amount = litres * rate
        date = datetime.now().strftime("%Y-%m-%d")

        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO records (vendor, litres, rate, amount, date) VALUES (?, ?, ?, ?, ?)",
                    (vendor, litres, rate, amount, date))
        conn.commit()
        conn.close()

        return redirect("/daily")

    return render_template("index.html")

# ---------- VIEW DAILY RECORDS ----------
@app.route("/daily")
def daily():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM records ORDER BY id DESC")
    data = cur.fetchall()
    conn.close()
    return render_template("daily.html", records=data)

# ---------- SUMMARY ----------
@app.route("/summary")
def summary():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    # Weekly summary
    cur.execute("""
        SELECT SUM(amount) FROM records 
        WHERE date >= date('now', '-7 days')
    """)
    weekly_total = cur.fetchone()[0] or 0

    # Monthly summary
    cur.execute("""
        SELECT SUM(amount) FROM records 
        WHERE strftime('%Y-%m', date) = strftime('%Y-%m', 'now')
    """)
    monthly_total = cur.fetchone()[0] or 0

    conn.close()

    return render_template("summary.html",
                           weekly=weekly_total,
                           monthly=monthly_total)

# ---------- RUN LOCALLY ----------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
