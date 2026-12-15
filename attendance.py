from datetime import datetime
from extensions import db

class Attendance(db.Model):
    __tablename__ = "attendance"
    id = db.Column(db.Integer, primary_key=True)
    registration_id = db.Column(db.Integer, db.ForeignKey("registrations.id"), nullable=False, unique=True)
    session_id = db.Column(db.Integer, db.ForeignKey("sessions.id"), nullable=False)
    checked_in_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    checked_in_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    registration = db.relationship("Registration", backref=db.backref("attendance", uselist=False))
    checker = db.relationship("User", foreign_keys=[checked_in_by])

class AuditLog(db.Model):
    __tablename__ = "audit_logs"
    id = db.Column(db.Integer, primary_key=True)
    actor_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    action = db.Column(db.String(100), nullable=False)
    details = db.Column(db.String(500), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    actor = db.relationship("User")
