from flask import Flask, render_template, request, redirect, session
from models import db, User, ResumeResult
from werkzeug.security import generate_password_hash, check_password_hash
from resume_analyzer import extract_text, calculate_ats
import os

app = Flask(__name__)

app.secret_key = "resumeai_secret_key"

# Database Configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///resumeai.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Upload Folder
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Initialize Database
db.init_app(app)

# Create Tables
with app.app_context():
    db.create_all()


# Home Page
@app.route("/")
def home():
    return render_template("index.html")


# Register Page
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form["fullname"]
        email = request.form["email"]

        password = generate_password_hash(
            request.form["password"]
        )

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:
            return "Email already exists!"

        new_user = User(
            fullname=fullname,
            email=email,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")


# Login Page
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(
            email=email
        ).first()

        if user and check_password_hash(
            user.password,
            password
        ):

            session["user_id"] = user.id
            session["user_name"] = user.fullname

            return redirect("/dashboard")

        return "Invalid Email or Password"

    return render_template("login.html")


# Dashboard
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    results = ResumeResult.query.filter_by(
        user_id=session["user_id"]
    ).all()

    total_uploads = len(results)

    latest_score = (
        results[-1].ats_score
        if results else 0
    )

    return render_template(
        "dashboard.html",
        username=session["user_name"],
        results=results,
        total_uploads=total_uploads,
        latest_score=latest_score
    )


# Upload Resume
@app.route("/upload", methods=["GET", "POST"])
def upload():

    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":

        resume = request.files["resume"]

        if resume.filename != "":

            filepath = os.path.join(
                app.config["UPLOAD_FOLDER"],
                resume.filename
            )

            resume.save(filepath)

            text = extract_text(filepath)

            score, skills, missing_skills = calculate_ats(text)

            result = ResumeResult(
                user_id=session["user_id"],
                filename=resume.filename,
                ats_score=score,
                skills=", ".join(skills)
            )

            db.session.add(result)
            db.session.commit()

            return render_template(
                "result.html",
                score=score,
                skills=skills,
                missing_skills=missing_skills
            )

    return render_template("upload.html")


# Profile
@app.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect("/login")

    user = User.query.get(
        session["user_id"]
    )

    return render_template(
        "profile.html",
        username=user.fullname,
        email=user.email
    )


# Logout
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)