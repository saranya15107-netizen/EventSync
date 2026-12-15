from datetime import datetime
from extensions import db
from models.user import volunteer_sessions

class Workshop(db.Model):
    __tablename__ = "workshops"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default="")
    event_date = db.Column(db.Date, nullable=False)
    mode = db.Column(db.String(20), default="Online", nullable=False)
    location = db.Column(db.String(220), default="Online")
    capacity = db.Column(db.Integer, nullable=False, default=30)
    registration_deadline = db.Column(db.Date)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    organizer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    organizer = db.relationship("User", foreign_keys=[organizer_id])
    sessions = db.relationship("Session", backref="workshop", cascade="all, delete-orphan", order_by="Session.id")
    registrations = db.relationship("Registration", backref="workshop", cascade="all, delete-orphan")

class Session(db.Model):
    __tablename__ = "sessions"
    id = db.Column(db.Integer, primary_key=True)
    workshop_id = db.Column(db.Integer, db.ForeignKey("workshops.id"), nullable=False)
    title = db.Column(db.String(160), nullable=False)
    start_time = db.Column(db.Time)
    end_time = db.Column(db.Time)
    volunteers = db.relationship("User", secondary=volunteer_sessions, back_populates="assigned_sessions")
    attendances = db.relationship("Attendance", backref="session", cascade="all, delete-orphan")
