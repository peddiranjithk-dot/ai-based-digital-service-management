from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, jsonify)
from database import get_db, init_db
from ai_engine import AIEngine

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
ADMIN_USER, ADMIN_PASS = "admin", "admin123"   # demo credentials

init_db()
ai = AIEngine()
STATUSES = ["Open", "In Progress", "Resolved", "Closed"]


def admin_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return f(*a, **kw)
    return wrapper


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        title = request.form["title"].strip()
        desc = request.form["description"].strip()
        if not (name and email and title and desc):
            flash("All fields are required.", "error")
            return redirect(url_for("index"))
        r = ai.analyze(title, desc)
        with get_db() as db:
            cur = db.execute(
                """INSERT INTO requests (name,email,title,description,category,priority,
                   sentiment,confidence,team,suggestion) VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (name, email, title, desc, r["category"], r["priority"], r["sentiment"],
                 r["confidence"], r["team"], r["suggestion"]))
        return redirect(url_for("track", ticket_id=cur.lastrowid, new=1))
    return render_template("index.html")


@app.route("/track", methods=["GET", "POST"])
@app.route("/track/<int:ticket_id>")
def track(ticket_id=None):
    if request.method == "POST":
        ticket_id = request.form.get("ticket_id", type=int)
    elif ticket_id is None:
        ticket_id = request.args.get("ticket_id", type=int)
    ticket = None
    if ticket_id:
        ticket = get_db().execute("SELECT * FROM requests WHERE id=?", (ticket_id,)).fetchone()
        if not ticket:
            flash("Ticket not found.", "error")
    return render_template("track.html", ticket=ticket, new=request.args.get("new"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == ADMIN_USER and request.form["password"] == ADMIN_PASS:
            session["admin"] = True
            return redirect(url_for("dashboard"))
        flash("Invalid credentials.", "error")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/dashboard")
@admin_required
def dashboard():
    db = get_db()
    status = request.args.get("status")
    q = "SELECT * FROM requests" + (" WHERE status=?" if status else "") + \
        " ORDER BY CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END, id DESC"
    tickets = db.execute(q, (status,) if status else ()).fetchall()
    stats = {
        "total": db.execute("SELECT COUNT(*) FROM requests").fetchone()[0],
        "open": db.execute("SELECT COUNT(*) FROM requests WHERE status='Open'").fetchone()[0],
        "high": db.execute("SELECT COUNT(*) FROM requests WHERE priority='High' AND status IN ('Open','In Progress')").fetchone()[0],
        "resolved": db.execute("SELECT COUNT(*) FROM requests WHERE status IN ('Resolved','Closed')").fetchone()[0],
    }
    by_cat = db.execute("SELECT category, COUNT(*) c FROM requests GROUP BY category").fetchall()
    return render_template("dashboard.html", tickets=tickets, stats=stats,
                           by_cat=by_cat, statuses=STATUSES, current=status)


@app.route("/update/<int:ticket_id>", methods=["POST"])
@admin_required
def update(ticket_id):
    new_status = request.form["status"]
    if new_status in STATUSES:
        with get_db() as db:
            db.execute("UPDATE requests SET status=? WHERE id=?", (new_status, ticket_id))
    return redirect(url_for("dashboard"))


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    data = request.get_json(force=True)
    return jsonify(ai.analyze(data.get("title", ""), data.get("description", "")))


if __name__ == "__main__":
    app.run(debug=True)
