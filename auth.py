from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from extensions import db
from models.user import User
from utils import audit

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password) and user.role == role:
            login_user(user)
            audit("login", f"{user.role} logged in")
            db.session.commit()
            return redirect(url_for("dashboard.index"))
        flash("Login details or selected role are incorrect.", "error")
    return render_template("login.html")

@auth_bp.route("/register-account", methods=["POST"])
def register_account():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    student_id = request.form.get("student_id", "").strip()
    department = request.form.get("department", "").strip()
    year = request.form.get("year", "").strip()
    if not name or not email or len(password) < 8:
        flash("Enter your name, email and a password of at least 8 characters.", "error")
    elif User.query.filter_by(email=email).first():
        flash("An account with this email already exists.", "error")
    elif student_id and User.query.filter_by(student_id=student_id).first():
        flash("This Student ID is already registered.", "error")
    else:
        user = User(name=name, email=email, role="participant", student_id=student_id or None,
                    department=department, year=year)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Participant account created. You can now sign in.", "success")
    return redirect(url_for("auth.login"))

@auth_bp.route("/logout", methods=["POST"])
def logout():
    if current_user.is_authenticated:
        audit("logout", "User logged out")
        db.session.commit()
    logout_user()
    flash("You have been signed out.", "success")
    return redirect(url_for("auth.login"))
