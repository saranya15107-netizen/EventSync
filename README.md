# EventSync – Live Workshop Check-In

A Flask-based workshop registration and attendance system with three roles:
Organizer, Participant and Volunteer Checker. The organizer dashboard is a view,
not a fourth user role.

## Included features

- Separate role-aware login for organizer, participant and volunteer checker.
- Participant self-registration with Student ID uniqueness check.
- Organizer creates workshops and the first session.
- Seat-capacity and registration-deadline checks.
- Unique check-in token generation with expiry at the end of the workshop date.
- Organizer creates volunteer accounts and assigns them to sessions.
- Volunteer can check in only for sessions assigned to their account.
- Code validation: invalid code, expired code, wrong workshop/session and duplicate check-in.
- Database-backed attendance and audit history.
- Organizer dashboard refreshes its counts and activity feed every 10 seconds.
- CSRF protection, password hashing and role-based route authorization.
- SQLite for local development; PostgreSQL through `DATABASE_URL` for deployment.

## 1. Requirements

- Python 3.10+ (Python 3.12 recommended)
- pip
- Git (for deployment)

## 2. Run locally (Windows PowerShell)

```powershell
cd EventSync
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
$env:FLASK_APP = "app.py"
flask --app app init-db
flask --app app seed-demo
flask --app app run --debug
```

If PowerShell blocks activation, use the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\flask.exe --app app init-db
.\.venv\Scripts\flask.exe --app app seed-demo
.\.venv\Scripts\flask.exe --app app run --debug
```

Open http://127.0.0.1:5000

## 3. Demo accounts (local testing only)

Run `flask --app app seed-demo` to create:

| Role | Email | Password |
|---|---|---|
| Organizer | organizer@eventsync.test | Organizer123! |
| Participant | participant@eventsync.test | Participant123! |
| Volunteer | volunteer@eventsync.test | Volunteer123! |

These are public demo credentials. Do not use them on a public deployment.
Create real accounts and use strong unique passwords. The demo command is optional.

## 4. Suggested demo flow

1. Sign in as organizer and create a workshop with one session.
2. Create a volunteer account and assign that volunteer to the session.
3. Sign out. Create a participant account from the login page.
4. Sign in as participant and register for the workshop. Copy the generated code.
5. Sign out and sign in as the assigned volunteer.
6. Enter the participant code in the assigned session's check-in form.
7. Sign in as organizer and open the overview. Dashboard counts refresh every 10 seconds.
8. Try the same code again to see duplicate check-in prevention.

## 5. Deploy to Render

1. Create a GitHub repository and push this project (do not commit `.env`, database files or secrets).
2. In Render, choose **New → Blueprint** and connect the repository.
3. Render reads `render.yaml`, creates the web service and PostgreSQL database.
4. Wait for build and deploy to complete. Open the Render service URL.
5. Open the Render Shell and create the first organizer account:
   - `flask --app app create-user`
   - Follow the prompts and choose the `organizer` role. Use a unique password of at least 12 characters.
6. Sign in using that organizer account. Create volunteer accounts and assign them to sessions from the Organizer workspace.

### Important production setup

The current app intentionally does not expose public organizer/volunteer sign-up.
Create the first organizer using `flask --app app create-user` in the Render Shell. Then the organizer can create volunteer accounts from the Organizer workspace. Participant self-registration is available.

Set a strong random `SECRET_KEY` in Render. Keep the database private. Use HTTPS (Render provides it). Configure backups and monitoring for real events. Do not publish real participant information in screenshots or demo recordings.

## 6. Database migrations

For the first migration in a fresh development clone:

```bash
flask --app app db init
flask --app app db migrate -m "initial schema"
flask --app app db upgrade
```

For later model changes:

```bash
flask --app app db migrate -m "describe change"
flask --app app db upgrade
```

The `migrations/` folder in this starter includes a README; generate the actual migration scripts with the commands above.

## 7. Tests

```bash
python -m unittest discover -s tests
```

## 8. Current implementation notes / limitations

- The dashboard uses 10-second polling, not push-based WebSockets/SSE.
- Check-in tokens expire at midnight immediately after the workshop date. For production, align this expiry with the event's actual check-in window and timezone.
- The first version supports one attendance record per registration. If a participant attends multiple separate sessions in the same workshop, extend the unique attendance rule to be per registration and session.
- Capacity is checked before registration. For very high-concurrency public events, use a database transaction/locking strategy and load tests to prevent race conditions.
- Volunteer assignment is per session. A volunteer sees only sessions assigned to their account.
- Email delivery, password reset, organizer invitation/first-admin provisioning, CSV export and profile editing are not included yet.
- Run tests and complete a staging rehearsal before using this for a real event. This is a starter implementation, not a security audit or production certification.
