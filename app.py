from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path
from datetime import datetime
import re

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("shiftshield.db")

# Transparent, explainable starter risk vocabulary.
HIGH_TERMS = {
    "smoke": 5, "fire": 5, "sparking": 5, "burning smell": 5,
    "overheating": 4, "critical temperature": 4, "oil leak": 4,
    "pressure loss": 4, "electrical short": 5, "loud bang": 4
}
MEDIUM_TERMS = {
    "vibration": 2, "unusual noise": 2, "noise": 1, "temperature rise": 2,
    "high temperature": 2, "leak": 2, "belt slipping": 2,
    "slow": 1, "friction": 2, "warning light": 2, "misalignment": 2
}
LOW_TERMS = {
    "inspection required": 1, "minor": 1, "dust": 1, "routine": 0
}

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id TEXT NOT NULL,
                shift TEXT NOT NULL,
                operator TEXT NOT NULL,
                report TEXT NOT NULL,
                risk_level TEXT NOT NULL,
                risk_score INTEGER NOT NULL,
                matched_terms TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Open'
            )
        """)

def analyse_report(machine_id, report):
    text = report.lower()
    score = 0
    matches = []
    for term, weight in HIGH_TERMS.items():
        if term in text:
            score += weight
            matches.append(term)
    for term, weight in MEDIUM_TERMS.items():
        if term in text:
            score += weight
            matches.append(term)
    for term, weight in LOW_TERMS.items():
        if term in text:
            score += weight
            matches.append(term)

    # Recurrence: count earlier reports for this machine with overlapping
    # symptom terms. This is a heuristic, not a trained prediction.
    symptom_terms = set(matches)
    with db() as conn:
        previous = conn.execute(
            "SELECT report, matched_terms FROM reports WHERE machine_id = ? ORDER BY id DESC LIMIT 10",
            (machine_id,)
        ).fetchall()

    recurring = []
    for row in previous:
        old_terms = set(filter(None, row["matched_terms"].split(",")))
        overlap = symptom_terms.intersection(old_terms)
        if overlap:
            recurring.extend(sorted(overlap))
    recurring = sorted(set(recurring))
    if recurring:
        score += min(3, len(recurring))
        matches.extend([f"recurring:{term}" for term in recurring])

    if score >= 5:
        level = "High"
    elif score >= 2:
        level = "Medium"
    else:
        level = "Low"

    return level, score, sorted(set(matches)), recurring

def get_summary():
    with db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
        high = conn.execute("SELECT COUNT(*) FROM reports WHERE risk_level='High' AND status='Open'").fetchone()[0]
        medium = conn.execute("SELECT COUNT(*) FROM reports WHERE risk_level='Medium' AND status='Open'").fetchone()[0]
        open_count = conn.execute("SELECT COUNT(*) FROM reports WHERE status='Open'").fetchone()[0]
        latest = conn.execute("SELECT * FROM reports ORDER BY id DESC LIMIT 8").fetchall()
        machines = conn.execute("SELECT COUNT(DISTINCT machine_id) FROM reports").fetchone()[0]
    return {"total": total, "high": high, "medium": medium,
            "open": open_count, "machines": machines, "latest": latest}

@app.route("/")
def index():
    return render_template("index.html", summary=get_summary())

@app.route("/reports", methods=["GET", "POST"])
def reports():
    if request.method == "POST":
        machine_id = request.form.get("machine_id", "").strip().upper()
        shift = request.form.get("shift", "").strip()
        operator = request.form.get("operator", "").strip()
        report = request.form.get("report", "").strip()

        if not all([machine_id, shift, operator, report]):
            flash("Please complete every field.", "error")
            return redirect(url_for("reports"))

        level, score, matches, recurring = analyse_report(machine_id, report)
        with db() as conn:
            conn.execute("""
                INSERT INTO reports
                (machine_id, shift, operator, report, risk_level, risk_score,
                 matched_terms, created_at, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Open')
            """, (machine_id, shift, operator, report, level, score,
                  ",".join(matches), datetime.now().strftime("%d %b %Y, %I:%M %p")))
        flash(f"Report saved. Initial risk assessment: {level}.", "success")
        return redirect(url_for("report_detail", report_id=get_last_id()))
    with db() as conn:
        rows = conn.execute("SELECT * FROM reports ORDER BY id DESC").fetchall()
    return render_template("reports.html", reports=rows)

def get_last_id():
    with db() as conn:
        return conn.execute("SELECT MAX(id) FROM reports").fetchone()[0]

@app.route("/reports/<int:report_id>")
def report_detail(report_id):
    with db() as conn:
        item = conn.execute("SELECT * FROM reports WHERE id=?", (report_id,)).fetchone()
    if not item:
        flash("Report not found.", "error")
        return redirect(url_for("reports"))
    terms = [x for x in item["matched_terms"].split(",") if x]
    actions = action_recommendations(item["risk_level"], terms)
    return render_template("detail.html", item=item, terms=terms, actions=actions)

def action_recommendations(level, terms):
    actions = []
    if any(t in terms for t in ["smoke", "fire", "sparking", "electrical short", "burning smell"]):
        actions.append("Follow site emergency procedures and isolate the affected equipment only if trained and safe to do so.")
        actions.append("Notify the authorised safety or maintenance supervisor immediately.")
    if any(t in terms for t in ["overheating", "critical temperature", "temperature rise", "high temperature"]):
        actions.append("Arrange an authorised temperature inspection and compare readings with manufacturer limits.")
    if any(t in terms for t in ["vibration", "misalignment", "friction", "unusual noise", "noise"]):
        actions.append("Request a qualified mechanical inspection for vibration, alignment and bearing condition.")
    if any(t in terms for t in ["oil leak", "leak", "pressure loss"]):
        actions.append("Ask maintenance personnel to inspect the leak source and relevant pressure levels.")
    if level == "High":
        actions.insert(0, "Treat this as a priority alert; do not rely on this software as a safety clearance.")
    if not actions:
        actions.append("Review the observation during the next scheduled inspection.")
    actions.append("Record the inspection outcome in the next shift handover.")
    return actions

@app.post("/reports/<int:report_id>/resolve")
def resolve_report(report_id):
    with db() as conn:
        conn.execute("UPDATE reports SET status='Resolved' WHERE id=?", (report_id,))
    flash("Report marked as resolved.", "success")
    return redirect(url_for("reports"))

@app.post("/seed")
def seed():
    examples = [
        ("PRESS-01", "Morning", "Demo Operator", "Unusual vibration noticed near the motor housing during operation."),
        ("PRESS-01", "Evening", "Demo Operator", "Vibration continues and temperature rise observed near the motor."),
        ("PUMP-02", "Night", "Demo Operator", "Small oil leak visible near the pump seal; inspection required."),
        ("MOTOR-03", "Morning", "Demo Operator", "Burning smell and sparking observed near electrical panel. Stop and escalate.")
    ]
    with db() as conn:
        existing = conn.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
    if existing == 0:
        for machine, shift, operator, report in examples:
            level, score, matches, _ = analyse_report(machine, report)
            with db() as conn:
                conn.execute("""
                    INSERT INTO reports
                    (machine_id, shift, operator, report, risk_level, risk_score,
                     matched_terms, created_at, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Open')
                """, (machine, shift, operator, report, level, score,
                      ",".join(matches), datetime.now().strftime("%d %b %Y, %I:%M %p")))
    flash("Demo reports loaded. Submit a new report to see live analysis.", "success")
    return redirect(url_for("index"))

@app.post("/clear")
def clear():
    with db() as conn:
        conn.execute("DELETE FROM reports")
    flash("All reports cleared.", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
