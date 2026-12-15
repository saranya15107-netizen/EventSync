import secrets
from datetime import datetime, timedelta, date, time
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models.workshop import Workshop
from models.registration import Registration
from utils import roles_required, audit

participant_bp = Blueprint("participant", __name__)

@participant_bp.route("/")
@login_required
@roles_required("participant")
def home():
    workshops = Workshop.query.filter_by(is_active=True).filter(Workshop.event_date >= date.today()).order_by(Workshop.event_date).all()
    registrations = Registration.query.filter_by(participant_id=current_user.id).all()
    registered_ids = {r.workshop_id for r in registrations}
    return render_template("participant/home.html", workshops=workshops, registrations=registrations, registered_ids=registered_ids)

@participant_bp.route("/register/<int:workshop_id>", methods=["POST"])
@login_required
@roles_required("participant")
def register(workshop_id):
    workshop = db.session.get(Workshop, workshop_id)
    if not workshop or not workshop.is_active:
        flash("This workshop is not available.", "error")
        return redirect(url_for("participant.home"))
    if workshop.registration_deadline and date.today() > workshop.registration_deadline:
        flash("Registration deadline has passed.", "error")
        return redirect(url_for("participant.home"))
    if Registration.query.filter_by(participant_id=current_user.id, workshop_id=workshop.id).first():
        flash("You are already registered for this workshop.", "info")
        return redirect(url_for("participant.home"))
    if Registration.query.filter_by(workshop_id=workshop.id).count() >= workshop.capacity:
        flash("This workshop has reached its seat capacity.", "error")
        return redirect(url_for("participant.home"))
    token = secrets.token_urlsafe(9).upper()
    registration = Registration(participant_id=current_user.id, workshop_id=workshop.id,
                                token=token, token_expires_at=datetime.combine(workshop.event_date + timedelta(days=1), time.min))
    db.session.add(registration)
    audit("participant_registered", f"Registered for {workshop.title}")
    db.session.commit()
    flash(f"Registration successful. Your check-in code is {token}. Keep it private; it is valid through the workshop date.", "success")
    return redirect(url_for("participant.home"))
