from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models.registration import Registration
from models.attendance import Attendance
from models.workshop import Session
from utils import roles_required, audit

volunteer_bp = Blueprint("volunteer", __name__)

@volunteer_bp.route("/")
@login_required
@roles_required("volunteer")
def home():
    sessions = current_user.assigned_sessions
    return render_template("volunteer/home.html", sessions=sessions)

@volunteer_bp.route("/check-in", methods=["POST"])
@login_required
@roles_required("volunteer")
def check_in():
    code = request.form.get("code", "").strip()
    session = db.session.get(Session, request.form.get("session_id", type=int))
    if not session or session not in current_user.assigned_sessions:
        flash("You are not assigned to this session.", "error")
        return redirect(url_for("volunteer.home"))
    registration = Registration.query.filter_by(token=code).first()
    if not registration:
        flash("Invalid check-in code.", "error")
        return redirect(url_for("volunteer.home"))
    if registration.workshop_id != session.workshop_id:
        flash("This code belongs to a different workshop/session.", "error")
        return redirect(url_for("volunteer.home"))
    if registration.token_expires_at < datetime.utcnow():
        flash("This check-in code has expired.", "error")
        return redirect(url_for("volunteer.home"))
    if Attendance.query.filter_by(registration_id=registration.id).first():
        flash("Duplicate check-in prevented. Attendance already exists.", "error")
        return redirect(url_for("volunteer.home"))
    attendance = Attendance(registration_id=registration.id, session_id=session.id, checked_in_by=current_user.id)
    db.session.add(attendance)
    audit("check_in_success", f"Checked in participant for {session.title}")
    try:
        db.session.commit()
        flash("Check-in successful. Attendance has been recorded.", "success")
    except Exception:
        db.session.rollback()
        flash("Check-in could not be saved. Please retry or contact the organizer.", "error")
    return redirect(url_for("volunteer.home"))
