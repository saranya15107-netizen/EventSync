from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db

volunteer_sessions = db.Table(
    "volunteer_sessions",
    db.Column("volunteer_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("session_id", db.Integer, db.ForeignKey("sessions.id"), primary_key=True),
)

class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    department = db.Column(db.String(80))
    student_id = db.Column(db.String(80), unique=True)
    year = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    assigned_sessions = db.relationship("Session", secondary=volunteer_sessions, back_populates="volunteers")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
