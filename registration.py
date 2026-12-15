from datetime import datetime
from extensions import db

class Registration(db.Model):
    __tablename__ = "registrations"
    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    workshop_id = db.Column(db.Integer, db.ForeignKey("workshops.id"), nullable=False)
    token = db.Column(db.String(64), unique=True, nullable=False, index=True)
    token_expires_at = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default="registered", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    participant = db.relationship("User", backref="registrations")
    __table_args__ = (db.UniqueConstraint("participant_id", "workshop_id", name="uq_participant_workshop"),)
