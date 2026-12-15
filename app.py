import os
from flask import Flask, redirect, url_for, flash
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from config import Config
from extensions import db, migrate
from models.user import User
from routes.auth import auth_bp
from routes.organizer import organizer_bp
from routes.participant import participant_bp
from routes.volunteer import volunteer_bp
from routes.dashboard import dashboard_bp

login_manager = LoginManager()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"
    csrf.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    app.register_blueprint(auth_bp)
    app.register_blueprint(organizer_bp, url_prefix="/organizer")
    app.register_blueprint(participant_bp, url_prefix="/participant")
    app.register_blueprint(volunteer_bp, url_prefix="/volunteer")
    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")

    @app.route("/")
    def index():
        return redirect(url_for("auth.login"))

    @app.errorhandler(403)
    def forbidden(error):
        flash("You do not have permission to access that page.", "error")
        return redirect(url_for("auth.login"))

    @app.cli.command("init-db")
    def init_db():
        """Create database tables."""
        db.create_all()
        print("Database tables created.")

    @app.cli.command("create-user")
    def create_user():
        """Interactively create an organizer or volunteer account."""
        import click
        db.create_all()
        name = click.prompt("Full name")
        email = click.prompt("Email").strip().lower()
        role = click.prompt("Role", type=click.Choice(["organizer", "volunteer"], case_sensitive=False)).lower()
        password = click.prompt("Password (minimum 12 characters)", hide_input=True, confirmation_prompt=True)
        if len(password) < 12:
            raise click.ClickException("Use a password with at least 12 characters.")
        if User.query.filter_by(email=email).first():
            raise click.ClickException("An account with this email already exists.")
        user = User(name=name, email=email, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f"Created {role} account for {email}.")

    @app.cli.command("seed-demo")
    def seed_demo():
        """Create demo accounts and a sample workshop. Change passwords before deployment."""
        from models.workshop import Workshop, Session
        from datetime import date, time, timedelta
        db.create_all()
        accounts = [
            ("organizer@eventsync.test", "Organizer123!", "S. Saranya", "organizer"),
            ("participant@eventsync.test", "Participant123!", "Demo Participant", "participant"),
            ("volunteer@eventsync.test", "Volunteer123!", "Demo Volunteer", "volunteer"),
        ]
        created = {}
        for email, password, name, role in accounts:
            user = User.query.filter_by(email=email).first()
            if not user:
                user = User(name=name, email=email, role=role)
                user.set_password(password)
                db.session.add(user)
            created[role] = user
        db.session.flush()
        if not Workshop.query.first():
            workshop = Workshop(
                title="Python Basics Workshop",
                description="A beginner-friendly introduction to Python programming.",
                event_date=date.today() + timedelta(days=7),
                mode="Online",
                location="Online",
                organizer_id=created["organizer"].id,
                capacity=30,
                registration_deadline=date.today() + timedelta(days=6),
                is_active=True,
            )
            db.session.add(workshop)
            db.session.flush()
            session = Session(
                workshop_id=workshop.id,
                title="Python Basics – Session 1",
                start_time=time(10, 0),
                end_time=time(12, 0),
            )
            db.session.add(session)
            db.session.flush()
            created["volunteer"].assigned_sessions.append(session)
        db.session.commit()
        print("Demo data ready. Use the demo credentials shown in README.")

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=os.environ.get("FLASK_DEBUG") == "1")
