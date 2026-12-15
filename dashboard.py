from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func
from extensions import db
from models.workshop import Workshop
from models.registration import Registration
from models.attendance import Attendance, AuditLog
from utils import roles_required

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/")
@login_required
def index():
    if current_user.role == "organizer":
        return render_template("dashboard.html")
    if current_user.role == "participant":
        from flask import redirect, url_for
        return redirect(url_for("participant.home"))
    if current_user.role == "volunteer":
        from flask import redirect, url_for
        return redirect(url_for("volunteer.home"))
    return ("Unknown role", 403)

@dashboard_bp.route("/stats")
@login_required
@roles_required("organizer")
def stats():
    workshops = Workshop.query.filter_by(organizer_id=current_user.id).all()
    ids = [w.id for w in workshops]
    registered = Registration.query.filter(Registration.workshop_id.in_(ids)).count() if ids else 0
    checked = Attendance.query.join(Registration).filter(Registration.workshop_id.in_(ids)).count() if ids else 0
    capacity = sum(w.capacity for w in workshops)
    recent = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(8).all()
    return jsonify({
        "workshops": len(workshops), "capacity": capacity, "registered": registered,
        "checked_in": checked, "pending": max(registered - checked, 0),
        "recent": [{"action": a.action.replace("_", " ").title(),
                    "details": a.details, "time": a.created_at.strftime("%d %b %Y, %I:%M %p")} for a in recent]
    })
