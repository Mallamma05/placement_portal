from flask import Flask, render_template, request, redirect, url_for, session, flash
from database import get_db
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import mysql.connector

app = Flask(__name__)
app.secret_key = "change-this-to-a-long-random-secret"

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "student_id" not in session:
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


@app.route("/")
def home():
    return render_template("index.html")


# STUDENT REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        usn = request.form["usn"]
        branch = request.form["branch"]
        email = request.form["email"]
        password = request.form["password"]

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("register"))

        db = get_db()
        cursor = db.cursor()

        try:
            password_hash = generate_password_hash(password)

            cursor.execute("""
                INSERT INTO students
                (name, usn, branch, email, password_hash)
                VALUES (%s, %s, %s, %s, %s)
            """, (name, usn, branch, email, password_hash))

            db.commit()
            flash("Registration successful. Please login.")

            return redirect(url_for("login"))

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("USN or email already registered.")
        finally:
            cursor.close()
            db.close()

    return render_template("register.html")


# STUDENT LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM students WHERE email=%s", (email,)
        )
        student = cursor.fetchone()

        cursor.close()
        db.close()

        if student and check_password_hash(
            student["password_hash"], password
        ):
            session.clear()
            session["student_id"] = student["id"]
            session["student_name"] = student["name"]

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


# DASHBOARD
@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    sid = session["student_id"]

    cursor.execute(
        "SELECT * FROM students WHERE id=%s", (sid,)
    )
    student = cursor.fetchone()

    cursor.execute(
        "SELECT COUNT(*) AS total FROM companies"
    )
    companies = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT COUNT(*) AS total FROM applications WHERE student_id=%s",
        (sid,)
    )
    applications = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT COUNT(*) AS total FROM test_results WHERE student_id=%s",
        (sid,)
    )
    tests = cursor.fetchone()["total"]

    cursor.execute("""
        SELECT * FROM test_results
        WHERE student_id=%s ORDER BY test_date DESC LIMIT 5
    """, (sid,))
    results = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "dashboard.html",
        student=student,
        companies=companies,
        applications=applications,
        tests=tests,
        results=results
    )


# STUDENT PROFILE
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    sid = session["student_id"]

    if request.method == "POST":
        name = request.form["name"]
        branch = request.form["branch"]

        cursor.execute("""
            UPDATE students SET name=%s, branch=%s WHERE id=%s
        """, (name, branch, sid))

        db.commit()
        session["student_name"] = name
        flash("Profile updated successfully.")

    cursor.execute(
        "SELECT * FROM students WHERE id=%s", (sid,)
    )
    student = cursor.fetchone()

    cursor.close()
    db.close()

    return render_template("profile.html", student=student)


# PLACEMENT PREPARATION
@app.route("/preparation")
@login_required
def preparation():
    return render_template("preparation.html")


# MOCK TEST
@app.route("/mock-test", methods=["GET", "POST"])
@login_required
def mock_test():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    if request.method == "POST":
        cursor.execute("SELECT * FROM questions ORDER BY id")
        questions = cursor.fetchall()

        score = 0

        for q in questions:
            answer = request.form.get(f"q{q['id']}")
            if answer and int(answer) == q["correct_answer"]:
                score += 1

        cursor.execute("""
            INSERT INTO test_results (student_id, score, total)
            VALUES (%s, %s, %s)
        """, (session["student_id"], score, len(questions)))

        db.commit()
        cursor.close()
        db.close()

        return redirect(url_for("results"))

    cursor.execute("SELECT * FROM questions ORDER BY id")
    questions = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("mock_test.html", questions=questions)


# TEST RESULTS
@app.route("/results")
@login_required
def results():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM test_results
        WHERE student_id=%s ORDER BY test_date DESC
    """, (session["student_id"],))

    results = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("results.html", results=results)


# COMPANY LIST
@app.route("/companies")
@login_required
def companies():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM companies ORDER BY id DESC")
    companies = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("companies.html", companies=companies)


# APPLY FOR COMPANY
@app.route("/apply/<int:company_id>", methods=["GET", "POST"])
@login_required
def apply(company_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM companies WHERE id=%s", (company_id,)
    )
    company = cursor.fetchone()

    if not company:
        cursor.close()
        db.close()
        flash("Company not found.")
        return redirect(url_for("companies"))

    if request.method == "POST":
        try:
            cursor.execute("""
                INSERT INTO applications (student_id, company_id)
                VALUES (%s, %s)
            """, (session["student_id"], company_id))

            db.commit()
            flash("Application submitted successfully.")

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("You have already applied to this company.")

        finally:
            cursor.close()
            db.close()

        return redirect(url_for("applications"))

    cursor.close()
    db.close()

    return render_template("apply.html", company=company)


# APPLICATION TRACKING
@app.route("/applications")
@login_required
def applications():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT c.company_name, c.job_role, c.package,
               a.status, a.applied_at
        FROM applications a
        JOIN companies c ON a.company_id = c.id
        WHERE a.student_id=%s
        ORDER BY a.applied_at DESC
    """, (session["student_id"],))

    applications = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "applications.html", applications=applications
    )


if __name__ == "__main__":
    app.run(debug=True)