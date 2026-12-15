from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models.user import User
from models.workshop import Workshop, Session
from models.attendance import AuditLog
from utils import roles_required, audit

organizer_bp = Blueprint("organizer", __name__)

@organizer_bp.route("/")
@login_required
@roles_required("organizer")
def home():
    workshops = Workshop.query.filter_by(organizer_id=current_user.id).order_by(Workshop.event_date.desc()).all()
    volunteers = User.query.filter_by(role="volunteer").order_by(User.name).all()
    return render_template("organizer/home.html", workshops=workshops, volunteers=volunteers)

@organizer_bp.route("/workshops/create", methods=["POST"])
@login_required
@roles_required("organizer")
def create_workshop():
    try:
        title = request.form.get("title", "").strip()
        event_date = datetime.strptime(request.form.get("event_date", ""), "%Y-%m-%d").date()
        capacity = int(request.form.get("capacity", "30"))
        if not title or capacity < 1:
            raise ValueError()
        mode = request.form.get("mode", "Online")
        location = request.form.get("location", "Online").strip() or "Online"
        deadline_raw = request.form.get("registration_deadline", "")
        deadline = datetime.strptime(deadline_raw, "%Y-%m-%d").date() if deadline_raw else None
        workshop = Workshop(title=title, description=request.form.get("description", "").strip(),
                            event_date=event_date, capacity=capacity, mode=mode, location=location,
                            registration_deadline=deadline, organizer_id=current_user.id)
        db.session.add(workshop)
        db.session.flush()
        session_title = request.form.get("session_title", "").strip() or f"{title} – Session 1"
        start_raw, end_raw = request.form.get("start_time", ""), request.form.get("end_time", "")
        session = Session(workshop_id=workshop.id, title=session_title,
                          start_time=datetime.strptime(start_raw, "%H:%M").time() if start_raw else None,
                          end_time=datetime.strptime(end_raw, "%H:%M").time() if end_raw else None)
        db.session.add(session)
        audit("workshop_created", f"Created workshop: {title}")
        db.session.commit()
        flash("Workshop and first session created.", "success")
    except (ValueError, TypeError):
        db.session.rollback()
        flash("Please check the workshop title, date and capacity.", "error")
    return redirect(url_for("organizer.home"))

@organizer_bp.route("/assign", methods=["POST"])
@login_required
@roles_required("organizer")
def assign_volunteer():
    session = db.session.get(Session, request.form.get("session_id", type=int))
    volunteer = db.session.get(User, request.form.get("volunteer_id", type=int))
    if not session or session.workshop.organizer_id != current_user.id or not volunteer or volunteer.role != "volunteer":
        flash("Select a valid session and volunteer.", "error")
    else:
        if volunteer not in session.volunteers:
            session.volunteers.append(volunteer)
            audit("volunteer_assigned", f"{volunteer.name} assigned to {session.title}")
            db.session.commit()
            flash("Volunteer assigned successfully.", "success")
        else:
            flash("This volunteer is already assigned.", "info")
    return redirect(url_for("organizer.home"))

@organizer_bp.route("/volunteers/create", methods=["POST"])
@login_required
@roles_required("organizer")
def create_volunteer():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    if not name or not email or len(password) < 8:
        flash("Enter name, email and a password with at least 8 characters.", "error")
    elif User.query.filter_by(email=email).first():
        flash("That email is already in use.", "error")
    else:
        volunteer = User(name=name, email=email, role="volunteer")
        volunteer.set_password(password)
        db.session.add(volunteer)
        audit("volunteer_created", f"Created volunteer account: {email}")
        db.session.commit()
        flash("Volunteer account created. You can now assign them to a session.", "success")
    return redirect(url_for("organizer.home"))
