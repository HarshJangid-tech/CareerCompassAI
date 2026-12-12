from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "careercompass.db"

app = Flask(__name__)
app.secret_key = "careercompass-demo-key"

CAREERS = {
    "Python Developer": {
        "skills": ["Python", "Problem Solving", "SQL", "Git", "APIs"],
        "roadmap": [
            "Python fundamentals",
            "Data structures and problem solving",
            "SQL and databases",
            "Git and GitHub",
            "Build and deploy a Flask API"
        ]
    },
    "Data Analyst": {
        "skills": ["Excel", "SQL", "Python", "Statistics", "Data Visualization"],
        "roadmap": [
            "Excel and data cleaning",
            "SQL queries",
            "Statistics fundamentals",
            "Python with Pandas",
            "Build a data dashboard"
        ]
    },
    "Frontend Developer": {
        "skills": ["HTML", "CSS", "JavaScript", "Responsive Design", "Git"],
        "roadmap": [
            "HTML structure and accessibility",
            "CSS layouts and responsive design",
            "JavaScript fundamentals",
            "Build interactive projects",
            "Deploy a portfolio website"
        ]
    },
    "AI/ML Engineer": {
        "skills": ["Python", "Mathematics", "Statistics", "Machine Learning", "SQL"],
        "roadmap": [
            "Python and NumPy",
            "Linear algebra and statistics",
            "Data preparation with Pandas",
            "Core machine-learning algorithms",
            "Build and evaluate an ML project"
        ]
    },
    "Java Developer": {
        "skills": ["Java", "OOP", "SQL", "Data Structures", "Git"],
        "roadmap": [
            "Java syntax and core concepts",
            "Object-oriented programming",
            "Collections and data structures",
            "SQL and JDBC",
            "Build a Java application"
        ]
    }
}

def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def init_db():
    with get_db() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                education TEXT,
                target_role TEXT NOT NULL,
                skills TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                item TEXT NOT NULL,
                completed INTEGER DEFAULT 0,
                FOREIGN KEY(student_id) REFERENCES students(id)
            )
        """)

init_db()

def get_student():
    with get_db() as connection:
        return connection.execute(
            "SELECT * FROM students ORDER BY id DESC LIMIT 1"
        ).fetchone()

@app.route("/")
def home():
    if get_student():
        return redirect(url_for("dashboard"))
    return redirect(url_for("setup"))

@app.route("/setup", methods=["GET", "POST"])
def setup():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        education = request.form.get("education", "").strip()
        target_role = request.form.get("target_role", "").strip()
        skills = request.form.get("skills", "").strip()

        if not name or target_role not in CAREERS:
            flash("Please enter your name and select a career goal.", "error")
            return render_template("setup.html", careers=CAREERS)

        with get_db() as connection:
            connection.execute("DELETE FROM progress")
            connection.execute("DELETE FROM students")
            cursor = connection.execute("""
                INSERT INTO students
                (name, email, education, target_role, skills, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                name, email, education, target_role, skills,
                datetime.now().isoformat(timespec="minutes")
            ))
            student_id = cursor.lastrowid

            for milestone in CAREERS[target_role]["roadmap"]:
                connection.execute(
                    "INSERT INTO progress (student_id, item) VALUES (?, ?)",
                    (student_id, milestone)
                )

        flash("Your career workspace is ready!", "success")
        return redirect(url_for("dashboard"))

    return render_template("setup.html", careers=CAREERS)

@app.route("/dashboard")
def dashboard():
    student = get_student()
    if not student:
        return redirect(url_for("setup"))

    with get_db() as connection:
        tasks = connection.execute(
            "SELECT * FROM progress WHERE student_id = ? ORDER BY id",
            (student["id"],)
        ).fetchall()

    completed = sum(task["completed"] for task in tasks)
    total = len(tasks)
    percentage = round((completed / total) * 100) if total else 0

    return render_template(
        "dashboard.html",
        student=student,
        tasks=tasks,
        completed=completed,
        total=total,
        percent=percentage,
        career=CAREERS[student["target_role"]]
    )

@app.post("/progress/<int:task_id>")
def update_progress(task_id):
    student = get_student()
    if not student:
        return redirect(url_for("setup"))

    with get_db() as connection:
        connection.execute("""
            UPDATE progress
            SET completed = CASE completed WHEN 0 THEN 1 ELSE 0 END
            WHERE id = ? AND student_id = ?
        """, (task_id, student["id"]))

    return redirect(url_for("dashboard"))

@app.route("/career-match", methods=["GET", "POST"])
def career_match():
    student = get_student()
    results = []
    entered_skills = ""

    if request.method == "POST":
        entered_skills = request.form.get("skills", "")
        user_skills = {
            skill.strip().lower()
            for skill in entered_skills.split(",")
            if skill.strip()
        }

        for role, details in CAREERS.items():
            required = details["skills"]
            matched = [skill for skill in required if skill.lower() in user_skills]
            missing = [skill for skill in required if skill.lower() not in user_skills]
            score = round(len(matched) / len(required) * 100)
            results.append({
                "role": role,
                "score": score,
                "matched": matched,
                "missing": missing
            })

        results.sort(key=lambda result: result["score"], reverse=True)

    return render_template(
        "career_match.html",
        student=student,
        results=results,
        entered=entered_skills
    )

@app.route("/resume-review", methods=["GET", "POST"])
def resume_review():
    student = get_student()
    report = None

    if request.method == "POST":
        resume_text = request.form.get("resume_text", "").strip()

        if resume_text:
            lower_text = resume_text.lower()
            checks = {
                "Contact details": "@" in lower_text or "linkedin" in lower_text or "phone" in lower_text,
                "Projects": any(word in lower_text for word in ["project", "built", "developed"]),
                "Technical skills": any(word in lower_text for word in ["python", "java", "sql", "javascript", "html"]),
                "Action words": any(word in lower_text for word in ["created", "improved", "designed", "implemented", "analyzed"]),
                "Education": any(word in lower_text for word in ["education", "university", "college", "degree"])
            }
            score = round(sum(checks.values()) / len(checks) * 100)
            tips = [
                f"Consider adding more detail about: {label.lower()}."
                for label, passed in checks.items() if not passed
            ]
            report = {"score": score, "checks": checks, "tips": tips}

    return render_template("resume_review.html", student=student, report=report)

@app.route("/assistant", methods=["GET", "POST"])
def assistant():
    student = get_student()
    answer = None
    question = ""

    if request.method == "POST":
        question = request.form.get("question", "").strip()
        query = question.lower()

        if any(word in query for word in ["roadmap", "start", "begin"]):
            answer = (
                "Start with the first milestone on your dashboard. Learn the concept, "
                "practise it, and build a small project before moving to the next milestone."
            )
        elif any(word in query for word in ["resume", "cv"]):
            answer = (
                "As a student, keep your resume clear and focused. Highlight your projects, "
                "the technologies you used, your contribution, and what you learned."
            )
        elif any(word in query for word in ["interview", "job", "internship"]):
            answer = (
                "Prepare a clear explanation of one project: the problem, your approach, "
                "the technology used, one challenge, and what you learned."
            )
        elif any(word in query for word in ["skill", "learn"]):
            answer = (
                "Choose one target role, compare your current skills with its requirements, "
                "and focus on the two most important missing skills first."
            )
        else:
            answer = (
                "Choose one clear career goal, identify the skills it needs, and turn those "
                "skills into small weekly milestones. Use Career Match and your Roadmap to plan."
            )

    return render_template(
        "assistant.html", student=student, answer=answer, question=question
    )

@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "app": "CareerCompass AI"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
