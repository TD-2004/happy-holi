from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey123"   # Change to anything random

# -------- DATABASE --------
def init_db():
    conn = sqlite3.connect('wishes.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS wishes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            date TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()


# -------- HOME PAGE --------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form["name"]
        date = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

        conn = sqlite3.connect("wishes.db")
        c = conn.cursor()
        c.execute("INSERT INTO wishes (name, date) VALUES (?, ?)", (name, date))
        conn.commit()
        conn.close()

        return redirect(f"/wish/{name}")

    return render_template("index.html")


# -------- WISH PAGE --------
@app.route("/wish/<name>")
def wish(name):
    return render_template("wish.html", name=name)


# -------- ADMIN LOGIN --------
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # CHANGE THESE TO YOUR OWN
        if username == "" and password == "":
            session["admin"] = True
            return redirect("/dashboard")
        else:
            return "Wrong Credentials"

    return render_template("admin.html")


# -------- DASHBOARD (PROTECTED) --------
@app.route("/dashboard")
def dashboard():
    if not session.get("admin"):
        return redirect("/admin")

    conn = sqlite3.connect("wishes.db")
    c = conn.cursor()
    c.execute("SELECT * FROM wishes ORDER BY id DESC")
    data = c.fetchall()
    conn.close()

    return render_template("dashboard.html", data=data)


# -------- DELETE --------
@app.route("/delete/<int:id>")
def delete(id):
    if not session.get("admin"):
        return redirect("/admin")

    conn = sqlite3.connect("wishes.db")
    c = conn.cursor()
    c.execute("DELETE FROM wishes WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/dashboard")


# -------- LOGOUT --------
@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)