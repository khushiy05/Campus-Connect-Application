from flask import Flask, request, render_template, Response, redirect, url_for, session, jsonify, send_from_directory
from functools import wraps
from datetime import date
from werkzeug.security import generate_password_hash, check_password_hash
import pyodbc
import smtplib
import json
import os
import secrets
import string
from email.mime.text import MIMEText
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv
from flask_cors import CORS
from werkzeug.utils import secure_filename
import random
import time
import hmac


load_dotenv()
app = Flask(__name__)
extra_origins = [o.strip() for o in os.environ.get("FRONTEND_ORIGINS", "").split(",") if o.strip()]

CORS(app, supports_credentials=True, origins=[
    "http://127.0.0.1:5173", "http://127.0.0.1:5174", "http://127.0.0.1:5175", "http://127.0.0.1:5176",
    "http://localhost:5173", "http://localhost:5174", "http://localhost:5175", "http://localhost:5176",
] + extra_origins)

app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'dev-secret-change-this')

IS_PROD = os.environ.get("RENDER") is not None

app.config.update(
    SESSION_COOKIE_SAMESITE='None' if IS_PROD else 'Lax',
    SESSION_COOKIE_SECURE=IS_PROD,
)

oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=os.environ.get('GOOGLE_CLIENT_ID'),
    client_secret=os.environ.get('GOOGLE_CLIENT_SECRET'),
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)


EMAIL_SENDER = os.environ.get("EMAIL_SENDER")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD")

# Admin login credentials
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
APP_BASE_URL = os.environ.get("APP_BASE_URL", "http://127.0.0.1:5000")

# Where each role lands after a successful login.
ADMIN_DASHBOARD_URL = os.environ.get("ADMIN_DASHBOARD_URL", "/admin/" if IS_PROD else "http://127.0.0.1:5173/")
CAMPUS_DASHBOARD_URL = os.environ.get("CAMPUS_DASHBOARD_URL", "/campus/" if IS_PROD else "http://127.0.0.1:5174/")
# NOTE: use 127.0.0.1 (same host as the Flask API on :5000) so the session
# cookie is sent from the student panel. localhost vs 127.0.0.1 = different site.
STUDENT_DASHBOARD_URL = os.environ.get("STUDENT_DASHBOARD_URL", "/student/" if IS_PROD else "http://127.0.0.1:5175/")
# Expert panel (same 127.0.0.1 rule applies so the session cookie is sent).
EXPERT_DASHBOARD_URL = os.environ.get("EXPERT_DASHBOARD_URL", "/expertise/" if IS_PROD else "http://127.0.0.1:5176/")


def get_db_connection():
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={os.environ.get('DB_SERVER')};"
        f"DATABASE={os.environ.get('DB_NAME')};"
        f"UID={os.environ.get('DB_USER')};"
        f"PWD={os.environ.get('DB_PASSWORD')};"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )
    return conn

def smtp_send(to_email, msg):
    """Sends a prepared message via Gmail. Tries SSL (465) first, then STARTTLS (587)."""
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=20) as server:
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, to_email, msg.as_string())
    except Exception as e1:
        print("SMTP 465 failed, trying 587:", e1)
        with smtplib.SMTP('smtp.gmail.com', 587, timeout=20) as server:
            server.starttls()
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, to_email, msg.as_string())

def send_confirmation_email(to_email):
    html_body = """
    <html>
    <body style="margin:0; padding:0; background-color:#f4f4f7; font-family: 'Segoe UI', Arial, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#f4f4f7; padding: 40px 0;">
            <tr>
                <td align="center">
                    <table width="600" cellpadding="0" cellspacing="0" style="background-color:#ffffff; border-radius:10px; overflow:hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.08);">

                        <!-- Header -->
                        <tr>
                            <td style="background-color:#2d2d3a; padding: 35px 40px; text-align:center;">
                                <h1 style="margin:0; color:#ffffff; font-size:24px;">
                                    <span style="color:#ff6b35;">CAMPUS</span>CONNECT AI
                                </h1>
                            </td>
                        </tr>

                        <!-- Body -->
                        <tr>
                            <td style="padding: 40px;">
                                <h2 style="color:#2d2d3a; margin-top:0;">Hi there</h2>
                                <p style="color:#555555; font-size:15px; line-height:1.6;">
                                    Thank you for subscribing to <strong>CampusConnect AI</strong>!
                                </p>
                                <p style="color:#555555; font-size:15px; line-height:1.6;">
                                    You're now part of a growing community of students who stay ahead &mdash;
                                    with real-time updates on campus events, mess menus, hostel openings,
                                    and placement drives, delivered straight to your inbox.
                                </p>

                                <p style="color:#2d2d3a; font-size:16px; font-weight:600; margin-top:30px;">
                                    What you'll get access to:
                                </p>

                                <table width="100%" cellpadding="0" cellspacing="0" style="margin-top:10px;">
                                    <tr>
                                        <td style="padding:8px 0; color:#555555; font-size:14px;">
                                            <span style="color:#ff6b35; font-weight:bold;">&#10003;</span> Mess &amp; Tiffin Finder
                                        </td>
                                    </tr>
                                    <tr>
                                        <td style="padding:8px 0; color:#555555; font-size:14px;">
                                            <span style="color:#ff6b35; font-weight:bold;">&#10003;</span> Hostel Locator
                                        </td>
                                    </tr>
                                    <tr>
                                        <td style="padding:8px 0; color:#555555; font-size:14px;">
                                            <span style="color:#ff6b35; font-weight:bold;">&#10003;</span> Library Locator
                                        </td>
                                    </tr>
                                    <tr>
                                        <td style="padding:8px 0; color:#555555; font-size:14px;">
                                            <span style="color:#ff6b35; font-weight:bold;">&#10003;</span> Verified Student Chat
                                        </td>
                                    </tr>
                                    <tr>
                                        <td style="padding:8px 0; color:#555555; font-size:14px;">
                                            <span style="color:#ff6b35; font-weight:bold;">&#10003;</span> Mentor Connect
                                        </td>
                                    </tr>
                                    <tr>
                                        <td style="padding:8px 0; color:#555555; font-size:14px;">
                                            <span style="color:#ff6b35; font-weight:bold;">&#10003;</span> Live Campus Events &amp; Placement Updates
                                        </td>
                                    </tr>
                                </table>

                                <p style="color:#555555; font-size:15px; line-height:1.6; margin-top:30px;">
                                    We're glad to have you on board. Stay tuned &mdash; your first update is on its way!
                                </p>
                            </td>
                        </tr>

                        <!-- Footer -->
                        <tr>
                            <td style="background-color:#f4f4f7; padding: 25px 40px; text-align:center; border-top:1px solid #eaeaea;">
                                <p style="color:#999999; font-size:13px; margin:0;">
                                    Best regards,<br>
                                    <strong style="color:#2d2d3a;">Team CampusConnect AI</strong><br>
                                    NRSolution4u
                                </p>
                            </td>
                        </tr>

                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """

    msg = MIMEText(html_body, 'html')
    msg['Subject'] = 'Welcome to CampusConnect AI'
    msg['From'] = EMAIL_SENDER
    msg['To'] = to_email

    smtp_send(to_email, msg)


def generate_random_password(length=10):
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def send_expert_login_email(to_email, name, password):
    login_url = f"{APP_BASE_URL}/login.html"

    html_body = f"""
    <html>
    <body style="margin:0; padding:0; background-color:#f4f4f7; font-family: 'Segoe UI', Arial, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#f4f4f7; padding: 40px 0;">
            <tr>
                <td align="center">
                    <table width="600" cellpadding="0" cellspacing="0" style="background-color:#ffffff; border-radius:10px; overflow:hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.08);">
                        <tr>
                            <td style="background-color:#2d2d3a; padding: 35px 40px; text-align:center;">
                                <h1 style="margin:0; color:#ffffff; font-size:24px;">
                                    <span style="color:#ff6b35;">CAMPUS</span>CONNECT AI
                                </h1>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 40px;">
                                <h2 style="color:#2d2d3a; margin-top:0;">Congratulations {name}, you are approved!</h2>
                                <p style="color:#555555; font-size:15px; line-height:1.6;">
                                    Your expert registration on <strong>CampusConnect AI</strong> has been approved by the admin.
                                    Use the login details below to log in:
                                </p>
                                <table cellpadding="0" cellspacing="0" style="margin: 25px 0; width:100%; background:#f9f9fb; border-radius:8px;">
                                    <tr>
                                        <td style="padding: 18px 20px;">
                                            <p style="margin:0 0 8px 0; color:#555555; font-size:14px;">
                                                <strong style="color:#2d2d3a;">Email:</strong> {to_email}
                                            </p>
                                            <p style="margin:0; color:#555555; font-size:14px;">
                                                <strong style="color:#2d2d3a;">Password:</strong> {password}
                                            </p>
                                        </td>
                                    </tr>
                                </table>
                                <p style="color:#555555; font-size:15px; line-height:1.6;">
                                    For your security, we recommend changing this password after your first login.
                                </p>
                                <div style="text-align:center; margin: 30px 0;">
                                    <a href="{login_url}" style="background-color:#fd7e14; color:#ffffff; text-decoration:none; padding: 14px 32px; border-radius:8px; font-weight:600; display:inline-block;">
                                        Log In to Your Account
                                    </a>
                                </div>
                                <p style="color:#999999; font-size:13px; line-height:1.6;">
                                    If the button above doesn't work, copy and paste this link into your browser:<br>
                                    <a href="{login_url}" style="color:#fd7e14;">{login_url}</a>
                                </p>
                            </td>
                        </tr>
                        <tr>
                            <td style="background-color:#f4f4f7; padding: 25px 40px; text-align:center; border-top:1px solid #eaeaea;">
                                <p style="color:#999999; font-size:13px; margin:0;">
                                    Best regards,<br>
                                    <strong style="color:#2d2d3a;">Team CampusConnect AI</strong><br>
                                    NRSolution4u
                                </p>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """

    msg = MIMEText(html_body, 'html')
    msg['Subject'] = 'Your CampusConnect AI expert account is approved'
    msg['From'] = EMAIL_SENDER
    msg['To'] = to_email

    smtp_send(to_email, msg)


def send_campus_approved_email(to_email, name, college_name):
    """Sent when an admin approves a college registration, so the college
    knows they can now log in to their campus panel."""
    login_url = f"{APP_BASE_URL}/login.html"

    html_body = f"""
    <html>
    <body style="margin:0; padding:0; background-color:#f4f4f7; font-family: 'Segoe UI', Arial, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#f4f4f7; padding: 40px 0;">
            <tr>
                <td align="center">
                    <table width="600" cellpadding="0" cellspacing="0" style="background-color:#ffffff; border-radius:10px; overflow:hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.08);">
                        <tr>
                            <td style="background-color:#2d2d3a; padding: 35px 40px; text-align:center;">
                                <h1 style="margin:0; color:#ffffff; font-size:24px;">
                                    <span style="color:#ff6b35;">CAMPUS</span>CONNECT AI
                                </h1>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 40px;">
                                <h2 style="color:#2d2d3a; margin-top:0;">Your campus account is approved</h2>
                                <p style="color:#555555; font-size:15px; line-height:1.6;">
                                    Hi {name}, the registration for <strong>{college_name}</strong> has been
                                    approved. You can now log in with the email and password you registered with.
                                </p>
                                <div style="text-align:center; margin: 30px 0;">
                                    <a href="{login_url}" style="background-color:#fd7e14; color:#ffffff; text-decoration:none; padding: 14px 32px; border-radius:8px; font-weight:600; display:inline-block;">
                                        Log In to Your Campus Panel
                                    </a>
                                </div>
                            </td>
                        </tr>
                        <tr>
                            <td style="background-color:#f4f4f7; padding: 25px 40px; text-align:center; border-top:1px solid #eaeaea;">
                                <p style="color:#999999; font-size:13px; margin:0;">
                                    Best regards,<br>
                                    <strong style="color:#2d2d3a;">Team CampusConnect AI</strong><br>
                                    NRSolution4u
                                </p>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """

    msg = MIMEText(html_body, 'html')
    msg['Subject'] = 'Your CampusConnect AI campus account is approved'
    msg['From'] = EMAIL_SENDER
    msg['To'] = to_email

    smtp_send(to_email, msg)


def send_invite_email(to_email, subject, message):
    """Plain-text invite/broadcast email used by /api/invite/send."""
    msg = MIMEText(message, 'plain')
    msg['Subject'] = subject or "CampusConnect AI"
    msg['From'] = EMAIL_SENDER
    msg['To'] = to_email

    smtp_send(to_email, msg)


# ---- Basic Auth helpers ----
def check_auth(username, password):
    return username == ADMIN_USERNAME and password == ADMIN_PASSWORD


def authenticate():
    return Response(
        "Login required", 401,
        {"WWW-Authenticate": 'Basic realm="Admin Area"'}
    )


def requires_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return authenticate()
        return f(*args, **kwargs)
    return decorated


def requires_college(f):
    """Guards the campus-panel APIs: only a logged-in, approved,
    non-blocked college account may call them."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'college' or not session.get('college_id'):
            return {"success": False, "error": "Not logged in."}, 401
        return f(*args, **kwargs)
    return decorated


def requires_student(f):
    """Guards the student-panel APIs: only a logged-in student."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get('role') != 'student' or not session.get('student_id'):
            return {"success": False, "error": "Not logged in."}, 401
        return f(*args, **kwargs)
    return decorated


def requires_expert(f):
    """Guards the expert-panel APIs: only a logged-in expert."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if (session.get('role') or '').lower() != 'expert' or not session.get('user_email'):
            return {"success": False, "error": "Not logged in."}, 401
        return f(*args, **kwargs)
    return decorated
# -----------------------------


def ensure_college_status_columns():
    """Adds the Approved / Blocked columns to collegedb if they aren't
    there yet, so the admin panel's approve/block buttons have something
    to write to. Safe to run on every startup."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM sys.columns
                WHERE Name = N'Approved' AND Object_ID = Object_ID(N'collegedb')
            )
            ALTER TABLE collegedb ADD Approved BIT NOT NULL DEFAULT 0
        """)
        conn.commit()
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM sys.columns
                WHERE Name = N'Blocked' AND Object_ID = Object_ID(N'collegedb')
            )
            ALTER TABLE collegedb ADD Blocked BIT NOT NULL DEFAULT 0
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure collegedb status columns:", e)


ensure_college_status_columns()


# ---- Page routes: ab render_template use ho raha hai, templates/ folder se HTML padhega ----
@app.route('/submit-enquiry', methods=['POST'])
def submit_enquiry():
    data = request.get_json(silent=True) or {}
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip()
    mobile = (data.get('mobile') or '').strip()
    subject = (data.get('subject') or '').strip()
    message = (data.get('message') or '').strip()

    if not name or not email or not mobile:
        return {"success": False, "error": "Missing required fields"}, 400

    # Enqdb has no Subject column, so keep the subject inside the message.
    if subject:
        message = f"[Subject: {subject}]\n{message}"

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Enqdb (Name, Email, [Mobile No.], Message) VALUES (?, ?, ?, ?)",
            (name, email, mobile, message)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

@app.route('/')
def home():
    experts = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT ID, Name, Photo, Domain FROM Expertdb ORDER BY ID DESC")
        columns = [col[0] for col in cursor.description]
        experts = [dict(zip(columns, row)) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
    except Exception as e:
        print("DB ERROR:", e)
    return render_template('index.html', experts=experts)


@app.route('/internship.html')
def internship():
    return render_template('internship.html')


@app.route('/rojgarsetu.html')
def rojgarsetu():
    jobs = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM RojgarSetu ORDER BY JobId DESC")
        columns = [col[0] for col in cursor.description]
        jobs = [dict(zip(columns, row)) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
    except Exception as e:
        print("DB ERROR:", e)
    return render_template('rojgarsetu.html', jobs=jobs)

@app.route('/advertisement.html')
def advertisement():
    ads = []
    try:
        ads = fetch_campus_ads()
    except Exception as e:
        print("DB ERROR:", e)
    return render_template('advertisement.html', ads=ads)


@app.route('/contact.html')
def contact():
    return render_template('contact.html')


@app.route('/auth/google')
def auth_google():
    redirect_uri = url_for('auth_google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)


@app.route('/auth/google/callback')
def auth_google_callback():
    token = google.authorize_access_token()
    user_info = token.get('userinfo')

    if not user_info:
        return redirect('/registration.html?error=google_failed')

    # NOTE: these are dedicated one-time "prefill" keys used ONLY to pre-fill
    # the registration form after Google sign-in. They are intentionally
    # separate from session['user_email'] / session['role'], which track an
    # actual logged-in admin/expert session. Reusing the same key caused the
    # registration form to prefill with whichever account was last logged in
    # (e.g. the admin's email) instead of the Google account that just signed in.
    session['oauth_prefill_email'] = user_info.get('email')
    session['oauth_prefill_name'] = user_info.get('name')

    print(f"Signed in via Google: {user_info.get('name')} ({user_info.get('email')})")

    return redirect('/registration.html?google_success=1')


@app.route('/registration.html')
def registration():
    prefill_name = session.pop('oauth_prefill_name', '')
    prefill_email = session.pop('oauth_prefill_email', '')
    return render_template('registration.html', prefill_name=prefill_name, prefill_email=prefill_email)


@app.route('/login.html')
def login():
    return render_template('login.html')


@app.route('/invite', methods=['POST'])
def invite():
    email = request.form.get('email')
    if not email:
        return "Missing email", 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO invitedb (email) VALUES (?)", (email,))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("DB ERROR:", e)
        return f"Error: {e}", 500

    try:
        send_confirmation_email(email)
    except Exception as e:
        print("EMAIL ERROR:", e)

    return "OK", 200


@app.route('/api/subscribers', methods=['GET'])
def get_subscribers():
    """Emails collected via the 'Invite Us' newsletter box on the homepage
    (stored in invitedb). Used as a source for the Admin > Invite page."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT email FROM invitedb")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        # invitedb only stores the email itself, so we assign a synthetic id
        data = [{"id": i + 1, "email": row.email} for i, row in enumerate(rows)]
        return {"success": True, "data": data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/invite/send', methods=['POST'])
def send_invite():
    """Used by the Admin > Invite page: sends the composed subject/message
    to every selected recipient email."""
    data = request.get_json(silent=True) or {}

    emails = data.get('emails') or []
    subject = (data.get('subject') or '').strip()
    message = (data.get('message') or '').strip()

    if not isinstance(emails, list) or len(emails) == 0:
        return {"success": False, "error": "No recipients provided."}, 400

    if not message:
        return {"success": False, "error": "Message body is required."}, 400

    if not EMAIL_SENDER or not EMAIL_PASSWORD:
        return {"success": False, "error": "Email sender is not configured on the server."}, 500

    sent = []
    failed = []

    for to_email in emails:
        try:
            msg = MIMEText(message, 'plain')
            msg['Subject'] = subject or "CampusConnect AI"
            msg['From'] = EMAIL_SENDER
            msg['To'] = to_email
            smtp_send(to_email, msg)
            sent.append(to_email)
        except Exception as e:
            print("INVITE SEND ERROR for", to_email, ":", e)
            failed.append(to_email)

    if failed and not sent:
        return {"success": False, "error": f"Failed to send to: {', '.join(failed)}"}, 500

    if failed:
        return {
            "success": True,
            "sent": len(sent),
            "failed": failed,
            "message": f"Sent to {len(sent)} recipient(s); failed for {len(failed)}."
        }, 200

    return {"success": True, "sent": len(sent)}, 200


@app.route('/admin/subscribers')
@requires_auth
def view_subscribers():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT email FROM invitedb")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
    except Exception as e:
        return f"Error: {e}", 500

    table_rows = "".join(f"<tr><td>{i+1}</td><td>{row.email}</td></tr>" for i, row in enumerate(rows))

    html = f"""
    <html>
    <head>
        <title>Subscribers</title>
        <style>
            body {{ font-family: Arial, sans-serif; padding: 30px; background: #f4f4f4; }}
            table {{ border-collapse: collapse; width: 100%; max-width: 600px; background: white; }}
            th, td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
            th {{ background: #333; color: white; }}
            tr:nth-child(even) {{ background: #f9f9f9; }}
        </style>
    </head>
    <body>
        <h2>Subscribers ({len(rows)})</h2>
        <table>
            <tr><th>#</th><th>Email</th></tr>
            {table_rows}
        </table>
    </body>
    </html>
    """
    return html


CITIES_JSON_PATH = os.path.join(app.root_path, "static", "data", "cities_by_state.json")

@app.route('/api/cities', methods=['GET'])
def get_cities():
    with open(CITIES_JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data


@app.route('/api/register', methods=['POST'])
def register_student():
    """Campus (college) registration. Student registration is a separate
    route further below: /api/student-register."""
    data = request.get_json(silent=True) or {}

    name = data.get('name')
    email = data.get('email')
    mobile = data.get('mobile')
    city = data.get('city')
    college_name = data.get('college_name')
    college_code = data.get('college_code')
    password = data.get('password')

    if not name or not email or not mobile or not city or not college_name or not college_code or not password:
        return {"success": False, "error": "Missing required fields"}, 400

    if len(password) < 6:
        return {"success": False, "error": "Password must be at least 6 characters."}, 400

    # The email must have passed OTP verification first
    email_key = email.strip().lower()
    rec = otp_store.get(email_key)
    if not rec or not rec.get("verified") or time.time() > rec["expires"]:
        return {"success": False, "error": "Email not verified. Please verify the OTP first."}, 403

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT 1 FROM collegedb WHERE Email = ?", (email,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return {"success": False, "error": "This email is already registered."}, 409

        cursor.execute("SELECT 1 FROM studentdb WHERE Email = ?", (email,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return {"success": False, "error": "This email is already used by a student account. Please use a different email."}, 409

        # Hash the password before storing — never store plain text
        hashed_password = generate_password_hash(password)

        cursor.execute(
            "INSERT INTO collegedb (Name, Email, MobileNo, City, CollegeName, CollegeCode, Password) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (name, email, mobile, city, college_name, college_code, hashed_password)
        )
        conn.commit()
        cursor.close()
        conn.close()

        # OTP is single-use: remove it after a successful registration
        otp_store.pop(email_key, None)

        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/login', methods=['POST'])
def login_student():
    """One login endpoint for four kinds of account:

      1. admin / expert   -> stored in logindb
      2. college (campus) -> stored in collegedb, created by /api/register
      3. student          -> stored in studentdb, created by /api/student-register

    A college / student may only get in once an admin has approved it in the
    admin panel (Approved = 1) and hasn't blocked it (Blocked = 0).
    An expert likewise needs Expertdb.Approved = 1.
    """
    data = request.get_json()

    email = data.get('email')
    password = data.get('password')

    # Optional: the page the user was trying to reach before being sent to
    # login (e.g. /expert/12). login.html should read `?next=` from its own
    # URL and pass it through here so we can send the user back to it.
    # Only allow relative, same-site paths (must start with "/") to avoid
    # open-redirect vulnerabilities.
    next_url = data.get('next')
    if not next_url or not isinstance(next_url, str) or not next_url.startswith('/'):
        next_url = None

    if not email or not password:
        return {
            "success": False,
            "error": "Email and password are required."
        }, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # ---- 1. admin / expert accounts (logindb) ----
        cursor.execute(
            """
            SELECT login_id, email, password, role
            FROM logindb
            WHERE email = ?
            """,
            (email,)
        )

        row = cursor.fetchone()

        if row:
            # Check password.
            # logindb currently has a mix of legacy plain-text passwords and
            # (going forward) hashed ones. check_password_hash() safely fails
            # instead of throwing if row.password isn't a valid hash, so we
            # fall back to a plain-text comparison for old rows. Once every
            # row in logindb has been migrated to a hash, drop the fallback.
            password_ok = False
            try:
                password_ok = check_password_hash(row.password, password)
            except Exception:
                password_ok = False

            if not password_ok and row.password == password:
                password_ok = True

            if not password_ok:
                cursor.close()
                conn.close()
                return {
                    "success": False,
                    "error": "Invalid email or password."
                }, 401

            role = row.role.lower()

            if role == "admin":
                session['logged_in'] = True
                session['user_email'] = row.email
                session['role'] = row.role
                session.pop('college_id', None)
                session.pop('student_id', None)
                cursor.close()
                conn.close()

                # Admins go to the admin dashboard unless they were sent here
                # from a specific page (rare, but honor it if present).
                return {
                    "success": True,
                    "role": "admin",
                    "redirect": next_url or ADMIN_DASHBOARD_URL
                }, 200

            if role == "expert":
                # Expert must be approved by the admin first
                cursor.execute("SELECT Approved FROM Expertdb WHERE Email = ?", (email,))
                ex_row = cursor.fetchone()
                if not ex_row or not ex_row.Approved:
                    cursor.close()
                    conn.close()
                    return {
                        "success": False,
                        "error": "Your registration is still awaiting admin approval."
                    }, 403

                session['logged_in'] = True
                session['user_email'] = row.email
                session['role'] = row.role
                session.pop('college_id', None)
                session.pop('student_id', None)
                cursor.close()
                conn.close()

                # Experts land on their own panel (port 5176), or on the page
                # they were trying to reach (e.g. /expert/12) if `next` is set.
                return {
                    "success": True,
                    "role": "expert",
                    "redirect": next_url or EXPERT_DASHBOARD_URL
                }, 200

            cursor.close()
            conn.close()
            return {
                "success": False,
                "error": "You are not authorized to access this page."
            }, 403

        # ---- 2. college / campus accounts (collegedb) ----
        cursor.execute(
            """
            SELECT ID, Name, Email, Password, CollegeName, Approved, Blocked
            FROM collegedb
            WHERE Email = ?
            """,
            (email,)
        )
        college = cursor.fetchone()
        cursor.close()
        conn.close()

        # ---- 3. student accounts (studentdb) ----
        if not college:
            student_resp = student_login(email, password, next_url)
            if student_resp:
                return student_resp
            return {
                "success": False,
                "error": "Invalid email or password."
            }, 401

        password_ok = False
        try:
            password_ok = check_password_hash(college.Password, password)
        except Exception:
            password_ok = False

        if not password_ok:
            return {
                "success": False,
                "error": "Invalid email or password."
            }, 401

        # Blocked wins over approved — a blocked college stays out even if
        # it was approved earlier.
        if college.Blocked:
            return {
                "success": False,
                "error": "Your account has been blocked. Please contact the admin."
            }, 403

        if not college.Approved:
            return {
                "success": False,
                "error": "Your registration is still awaiting admin approval."
            }, 403

        session['logged_in'] = True
        session['user_email'] = college.Email
        session['role'] = 'college'
        session['college_id'] = college.ID
        session.pop('student_id', None)

        return {
            "success": True,
            "role": "college",
            "redirect": next_url or CAMPUS_DASHBOARD_URL
        }, 200

    except Exception as e:
        print("LOGIN DB ERROR:", e)

        return {
            "success": False,
            "error": "Database connection error."
        }, 500


# ---- Campus panel APIs (the logged-in college's own data) ----
@app.route('/api/campus/profile', methods=['GET'])
@requires_college
def campus_profile():
    """Everything the campus panel header needs: the college's own details
    plus the logo that was uploaded for it on the Advertisement page.

    The logo is matched on Advertisement.Name == collegedb.CollegeName, so
    whoever adds the ad must type the college name exactly as registered.
    If no ad/logo exists yet, logo_url comes back as null and the panel
    should fall back to the default CampusConnect logo.
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT ID, Name, Email, MobileNo, City, CollegeName, CollegeCode
            FROM collegedb
            WHERE ID = ?
            """,
            (session['college_id'],)
        )
        college = cursor.fetchone()

        if not college:
            cursor.close()
            conn.close()
            session.clear()
            return {"success": False, "error": "Account no longer exists."}, 404

        cursor.execute(
            """
            SELECT TOP 1 Name, LogoPath
            FROM Advertisement
            WHERE Name = ? AND LogoPath IS NOT NULL
            ORDER BY RegistrationDate DESC
            """,
            (college.CollegeName,)
        )
        ad = cursor.fetchone()

        cursor.close()
        conn.close()

        return {
            "success": True,
            "data": {
                "id": college.ID,
                "name": college.Name,
                "email": college.Email,
                "mobile": college.MobileNo,
                "city": college.City,
                "college_name": college.CollegeName,
                "college_code": college.CollegeCode,
                "logo_url": (
                    f"/static/uploads/advertisements/{ad.LogoPath}"
                    if ad and ad.LogoPath else None
                )
            }
        }, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/campus/session', methods=['GET'])
def campus_session():
    """Lightweight check the campus panel can call on load to find out
    whether it still has a valid college session."""
    if session.get('role') == 'college' and session.get('college_id'):
        return {
            "success": True,
            "logged_in": True,
            "email": session.get('user_email')
        }, 200
    return {"success": True, "logged_in": False}, 200


@app.route('/api/campus/profile', methods=['PUT'])
@requires_college
def update_campus_profile():
    """Campus can edit ONLY mobile and city."""
    data = request.get_json(silent=True) or {}
    mobile = (data.get('mobile') or '').strip()
    city = (data.get('city') or '').strip()

    if not mobile or not city:
        return {"success": False, "error": "Mobile and city are required."}, 400
    if not mobile.isdigit() or not (10 <= len(mobile) <= 15):
        return {"success": False, "error": "Enter a valid mobile number."}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE collegedb SET MobileNo = ?, City = ? WHERE ID = ?",
            (mobile, city, session['college_id'])
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/campus/password', methods=['PUT'])
@requires_college
def change_campus_password():
    data = request.get_json(silent=True) or {}
    current_password = data.get('current_password') or ''
    new_password = data.get('new_password') or ''

    if len(new_password) < 6:
        return {"success": False, "error": "New password must be at least 6 characters."}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Password FROM collegedb WHERE ID = ?", (session['college_id'],))
        row = cursor.fetchone()

        if not row or not check_password_hash(row.Password, current_password):
            cursor.close()
            conn.close()
            return {"success": False, "error": "Current password is incorrect."}, 400

        cursor.execute(
            "UPDATE collegedb SET Password = ? WHERE ID = ?",
            (generate_password_hash(new_password), session['college_id'])
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/enquiries', methods=['GET'])
def get_enquiries():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT ID, Name, Email, [Mobile No.], Message FROM Enqdb")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        data = [
            {"id": r[0], "name": r[1], "email": r[2], "mobile": r[3], "message": r[4]}
            for r in rows
        ]
        return {"success": True, "data": data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/enquiries/<int:enquiry_id>', methods=['DELETE'])
def delete_enquiry(enquiry_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Enqdb WHERE ID = ?", (enquiry_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()

        if deleted == 0:
            return {"success": False, "error": "Enquiry not found."}, 404

        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/registrations', methods=['GET'])
def get_registrations():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT ID, Name, Email, MobileNo, City, CollegeName, RegisteredOn, Approved, Blocked FROM collegedb"
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        data = [
            {
                "id": r[0],
                "name": r[1],
                "email": r[2],
                "mobile": r[3],
                "city": r[4],
                "college_name": r[5],
                "registered_on": str(r[6]) if r[6] else "",
                "approved": bool(r[7]),
                "blocked": bool(r[8])
            }
            for r in rows
        ]
        return {"success": True, "data": data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/registrations/<int:reg_id>/approve', methods=['PUT'])
def approve_registration(reg_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("UPDATE collegedb SET Approved = 1, Blocked = 0 WHERE ID = ?", (reg_id,))
        conn.commit()
        updated = cursor.rowcount

        if updated == 0:
            cursor.close()
            conn.close()
            return {"success": False, "error": "Registration not found."}, 404

        # Grab the details so we can tell the college they're approved.
        cursor.execute(
            "SELECT Name, Email, CollegeName FROM collegedb WHERE ID = ?",
            (reg_id,)
        )
        row = cursor.fetchone()
        cursor.close()
        conn.close()
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

    if row and row.Email:
        try:
            send_campus_approved_email(row.Email, row.Name, row.CollegeName)
        except Exception as e:
            print("EMAIL ERROR:", e)
            # Approval already saved; the email is best-effort.

    return {"success": True}, 200


@app.route('/api/registrations/<int:reg_id>/block', methods=['PUT'])
def block_registration(reg_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE collegedb SET Blocked = 1 WHERE ID = ?", (reg_id,))
        conn.commit()
        updated = cursor.rowcount
        cursor.close()
        conn.close()

        if updated == 0:
            return {"success": False, "error": "Registration not found."}, 404

        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/registrations/<int:reg_id>/unblock', methods=['PUT'])
def unblock_registration(reg_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE collegedb SET Blocked = 0 WHERE ID = ?", (reg_id,))
        conn.commit()
        updated = cursor.rowcount
        cursor.close()
        conn.close()

        if updated == 0:
            return {"success": False, "error": "Registration not found."}, 404

        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/registrations/<int:reg_id>', methods=['DELETE'])
def delete_registration(reg_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM collegedb WHERE ID = ?", (reg_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()

        if deleted == 0:
            return {"success": False, "error": "Registration not found."}, 404

        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads', 'experts')
ALLOWED_EXT = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT


@app.route('/api/experts', methods=['GET'])
def get_experts():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Expertdb ORDER BY ID DESC")
        columns = [col[0] for col in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        for r in rows:
            for k, v in r.items():
                if not isinstance(v, (str, int, float, type(None))):
                    r[k] = str(v)
        return {"success": True, "data": rows}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/experts', methods=['POST'])
def add_expert():
    """Expert registration. Every expert is approved automatically:
    login is created and the password is emailed right away."""
    name = request.form.get('name')
    email = request.form.get('email')
    mobile = request.form.get('mobile')
    domain = request.form.get('domain_select')
    if domain == 'Other':
        domain = request.form.get('domain_other')
    linkedin = request.form.get('linkedin')
    city = request.form.get('city')
    role = request.form.get('role')
    about = request.form.get('about')
    plan_type = request.form.get('plan_type', 'Yearly')
    amount = request.form.get('amount', 1200)
    transaction_id = request.form.get('transaction_id')
    payment_date = request.form.get('payment_date')
    expiry_date = request.form.get('expiry_date')

    if not name or not email or not mobile or not domain:
        return {"success": False, "error": "Missing required fields"}, 400

    photo_filename = None
    photo = request.files.get('photo')
    if photo and photo.filename and allowed_file(photo.filename):
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        photo_filename = secure_filename(f"{mobile}_{photo.filename}")
        photo.save(os.path.join(UPLOAD_FOLDER, photo_filename))

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Don't overwrite an admin/college/student account that already uses this email
        cursor.execute("SELECT role FROM logindb WHERE email = ?", (email,))
        existing = cursor.fetchone()
        if existing and (existing.role or '').lower() != 'expert':
            cursor.close()
            conn.close()
            return {"success": False, "error": "This email is already used by another account."}, 409

        cursor.execute("SELECT 1 FROM collegedb WHERE Email = ?", (email,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return {"success": False, "error": "This email is already used by a campus account."}, 409

        cursor.execute("SELECT 1 FROM studentdb WHERE Email = ?", (email,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return {"success": False, "error": "This email is already used by a student account."}, 409

        cursor.execute(
            """INSERT INTO Expertdb
               (Name, Email, Mobile, Domain, LinkedinURL, Photo, City,
                PlanType, Amount, TransactionID, PaymentDate, ExpiryDate,
                Approved, Role, About)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)""",
            (name, email, mobile, domain, linkedin, photo_filename, city,
             plan_type, amount, transaction_id, payment_date, expiry_date,
             role, about)
        )

        new_password = generate_random_password()
        hashed = generate_password_hash(new_password)
        cursor.execute(
            "UPDATE logindb SET password = ? WHERE email = ? AND role = 'expert'",
            (hashed, email)
        )
        if cursor.rowcount == 0:
            cursor.execute(
                "INSERT INTO logindb (email, password, role) VALUES (?, ?, 'expert')",
                (email, hashed)
            )

        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

    email_sent = True
    try:
        send_expert_login_email(email, name, new_password)
    except Exception as e:
        email_sent = False
        print("EMAIL ERROR:", e)  # expert is saved and approved; email is best-effort

    return {"success": True, "approved": True, "email_sent": email_sent}, 201


@app.route('/expert/<int:expert_id>')
def expert_detail(expert_id):
    if not session.get('user_email'):
        return redirect(url_for('login') + f'?next=/expert/{expert_id}')

    expert = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Expertdb WHERE ID = ?", expert_id)
        columns = [col[0] for col in cursor.description]
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if row:
            expert = dict(zip(columns, row))
    except Exception as e:
        print("DB ERROR:", e)

    if not expert:
        return "Expert not found", 404

    return render_template('expert_detail.html', expert=expert)


@app.route('/api/experts/<int:expert_id>', methods=['DELETE'])
def delete_expert(expert_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # get the email first, before the row is gone
        cursor.execute("SELECT Email FROM Expertdb WHERE ID = ?", (expert_id,))
        ex = cursor.fetchone()

        if not ex:
            cursor.close()
            conn.close()
            return {"success": False, "error": "Expert not found."}, 404

        cursor.execute("DELETE FROM Expertdb WHERE ID = ?", (expert_id,))
        if ex.Email:
            cursor.execute(
                "DELETE FROM logindb WHERE email = ? AND role = 'expert'",
                (ex.Email,)
            )

        conn.commit()  # both deletes succeed or neither does
        cursor.close()
        conn.close()
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


# ---- Advertisement routes ----
ADV_UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads', 'advertisements')
ALLOWED_ADV_EXT = {'png', 'jpg', 'jpeg'}

def allowed_adv_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_ADV_EXT


@app.route('/api/advertisements', methods=['GET'])
def get_advertisements():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Advertisement ORDER BY AdvertisementId DESC")
        columns = [col[0] for col in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        for r in rows:
            for k, v in r.items():
                if not isinstance(v, (str, int, float, type(None))):
                    r[k] = str(v)
        return {"success": True, "data": rows}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/advertisements', methods=['POST'])
def add_advertisement():
    name = request.form.get('name')
    email = request.form.get('email')
    mobile = request.form.get('mobile')
    cost = request.form.get('cost', 1200)
    duration = request.form.get('duration', '6 Months')
    registration_date = request.form.get('registration_date')  # yyyy-mm-dd from <input type="date">

    if not name or not email or not mobile or not registration_date:
        return {"success": False, "error": "Missing required fields"}, 400

    logo_filename = None
    logo = request.files.get('logo')
    if logo and logo.filename and allowed_adv_file(logo.filename):
        os.makedirs(ADV_UPLOAD_FOLDER, exist_ok=True)
        logo_filename = secure_filename(f"{mobile}_{logo.filename}")
        logo.save(os.path.join(ADV_UPLOAD_FOLDER, logo_filename))

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # ExpiryDate is a computed column in SQL Server — do NOT insert it here
        cursor.execute(
            """INSERT INTO Advertisement
               (Name, Email, Mobile, LogoPath, Cost, Duration, RegistrationDate)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (name, email, mobile, logo_filename, cost, duration, registration_date)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/advertisements/<int:adv_id>', methods=['DELETE'])
def delete_advertisement(adv_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Advertisement WHERE AdvertisementId = ?", (adv_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()

        if deleted == 0:
            return {"success": False, "error": "Advertisement not found."}, 404

        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


# ---- Internship routes ----
@app.route('/api/internships', methods=['GET'])
def get_internships():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT InternshipId, Company AS company, Email AS email, Mobile AS mobile,
                   CompanyType AS companyType, Duration AS duration, Stipend AS stipend,
                   ApplicationLink AS link, Location AS location, Branch AS branch,
                   Status AS status, PostedOn AS postedOn
            FROM Internship ORDER BY InternshipId DESC
        """)
        columns = [col[0] for col in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        for r in rows:
            for k, v in r.items():
                if not isinstance(v, (str, int, float, type(None))):
                    r[k] = str(v)
        return {"success": True, "data": rows}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/internships', methods=['POST'])
def add_internship():
    # Keys match the Vue form's `form` object exactly:
    # company, email, mobile, companyType, duration, stipend, link, location, branch, status
    data = request.get_json()

    company = data.get('company')
    email = data.get('email')
    mobile = data.get('mobile')
    company_type = data.get('companyType')
    duration = data.get('duration')
    stipend = data.get('stipend')
    link = data.get('link')
    location = data.get('location')
    branch = data.get('branch')
    status = data.get('status')

    if not company or not email or not mobile:
        return {"success": False, "error": "Company, Email and Mobile are required"}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO Internship
               (Company, Email, Mobile, CompanyType, Duration, Stipend, ApplicationLink, Location, Branch, Status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (company, email, mobile, company_type, duration, stipend, link, location, branch, status)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/internships/<int:internship_id>', methods=['DELETE'])
def delete_internship(internship_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Internship WHERE InternshipId = ?", (internship_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()

        if deleted == 0:
            return {"success": False, "error": "Internship not found."}, 404

        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/internships/<int:internship_id>/status', methods=['PATCH'])
def update_internship_status(internship_id):
    data = request.get_json(silent=True) or {}
    status = data.get('status')

    if status not in ('Open', 'Closed'):
        return {"success": False, "error": "Status must be 'Open' or 'Closed'."}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE Internship SET Status = ? WHERE InternshipId = ?",
            (status, internship_id)
        )
        conn.commit()
        updated = cursor.rowcount
        cursor.close()
        conn.close()

        if updated == 0:
            return {"success": False, "error": "Internship not found."}, 404

        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return {"success": True}, 200


# ---- News routes ----
NEWS_UPLOAD_FOLDER = os.path.join(app.root_path, 'static', 'uploads', 'news')
ALLOWED_NEWS_EXT = {'png', 'jpg', 'jpeg', 'pdf', 'doc', 'docx'}

def allowed_news_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_NEWS_EXT


def ensure_news_table():
    """Creates the News table automatically on startup if it doesn't
    already exist yet — no manual SSMS/SQL setup required."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='News' AND xtype='U')
            CREATE TABLE News (
                NewsId INT IDENTITY(1,1) PRIMARY KEY,
                Title NVARCHAR(255) NOT NULL,
                Description NVARCHAR(MAX) NOT NULL,
                FilePath NVARCHAR(255) NULL,
                PostedOn DATETIME NOT NULL DEFAULT GETDATE()
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure News table exists:", e)


# Runs once when this module is imported (i.e. when Flask starts up).
ensure_news_table()


@app.route('/api/news', methods=['GET'])
def get_news():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM News ORDER BY NewsId DESC")
        columns = [col[0] for col in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        for r in rows:
            for k, v in r.items():
                if not isinstance(v, (str, int, float, type(None))):
                    r[k] = str(v)
        return {"success": True, "data": rows}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/news', methods=['POST'])
def add_news():
    title = request.form.get('title')
    description = request.form.get('description')

    if not title or not description:
        return {"success": False, "error": "Title and Description are required"}, 400

    file_filename = None
    uploaded_file = request.files.get('file')
    if uploaded_file and uploaded_file.filename:
        if not allowed_news_file(uploaded_file.filename):
            return {"success": False, "error": "Unsupported file type."}, 400
        os.makedirs(NEWS_UPLOAD_FOLDER, exist_ok=True)
        file_filename = secure_filename(uploaded_file.filename)
        uploaded_file.save(os.path.join(NEWS_UPLOAD_FOLDER, file_filename))

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO News (Title, Description, FilePath)
               VALUES (?, ?, ?)""",
            (title, description, file_filename)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/campus-agent')
def campus_agent():
    return render_template('campus_agent.html')


@app.route('/api/news/<int:news_id>', methods=['DELETE'])
def delete_news(news_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM News WHERE NewsId = ?", (news_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()

        if deleted == 0:
            return {"success": False, "error": "News not found."}, 404

        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


# ---- RojgarSetu routes ----
@app.route('/api/rojgarsetu', methods=['GET'])
def get_job_postings():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM RojgarSetu ORDER BY JobId DESC")
        columns = [col[0] for col in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        for r in rows:
            for k, v in r.items():
                if not isinstance(v, (str, int, float, type(None))):
                    r[k] = str(v)
        return {"success": True, "data": rows}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/rojgarsetu', methods=['POST'])
def add_job_posting():
    # Keys here match the Vue form's `form` object exactly:
    # category, jobTitle, companyName, location, email, mobile, experience, salary, link
    data = request.get_json()

    job_category = data.get('category')
    job_title = data.get('jobTitle')
    company_name = data.get('companyName')
    location = data.get('location')
    email = data.get('email')
    mobile = data.get('mobile')
    experience = data.get('experience')
    salary = data.get('salary')
    link = data.get('link')

    if not job_title or not company_name:
        return {"success": False, "error": "Job Title and Company Name are required"}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO RojgarSetu
               (JobCategory, JobTitle, CompanyName, Location, Email, Mobile, Experience, SalaryLPA, ApplicationLink)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (job_category, job_title, company_name, location, email, mobile, experience, salary, link)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/rojgarsetu/<int:job_id>', methods=['DELETE'])
def delete_job_posting(job_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM RojgarSetu WHERE JobId = ?", (job_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()

        if deleted == 0:
            return {"success": False, "error": "Job posting not found."}, 404

        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/advertisements/active', methods=['GET'])
def get_active_advertisements():
    """Public endpoint — only non-expired ads with a logo, no personal fields.
    NOTE: table is 'Advertisement' (singular) to match the rest of the app's
    routes (get_advertisements, add_advertisement, delete_advertisement)."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT Name, LogoPath
            FROM Advertisement
            WHERE LogoPath IS NOT NULL
              AND ExpiryDate >= ?
            ORDER BY RegistrationDate DESC
        """, (date.today(),))

        rows = cursor.fetchall()
        data = [{"Name": r.Name, "LogoPath": r.LogoPath} for r in rows]
        cursor.close()
        conn.close()

        return {"success": True, "data": data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


APP_FOLDERS = ('admin', 'campus', 'student', 'expertise')


@app.route('/images/<path:path>')
def dashboard_images(path):
    # the dashboards share one set of images referenced as /images/...
    for folder in APP_FOLDERS:
        root = os.path.join(app.root_path, 'static', folder, 'images')
        if os.path.isfile(os.path.join(root, path)):
            return send_from_directory(root, path)
    return '', 404


def serve_spa(folder, path):
    """Serve a built Vue dashboard; unknown paths fall back to index.html."""
    root = os.path.join(app.root_path, 'static', folder)
    if path and os.path.isfile(os.path.join(root, path)):
        return send_from_directory(root, path)
    return send_from_directory(root, 'index.html')


@app.route('/admin/')
@app.route('/admin/<path:path>')
def admin_dashboard(path=''):
    return serve_spa('admin', path)


@app.route('/campus/')
@app.route('/campus/<path:path>')
def campus_dashboard(path=''):
    return serve_spa('campus', path)


@app.route('/student/')
@app.route('/student/<path:path>')
def student_dashboard(path=''):
    return serve_spa('student', path)


@app.route('/expertise/')
@app.route('/expertise/<path:path>')
def expertise_dashboard(path=''):
    return serve_spa('expertise', path)


# ---- Review routes ----
def ensure_reviews_table():
    """Creates the Reviews table automatically on startup if it doesn't
    already exist yet — no manual SSMS/SQL setup required."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Reviews' AND xtype='U')
            CREATE TABLE Reviews (
                ReviewId INT IDENTITY(1,1) PRIMARY KEY,
                Name NVARCHAR(255) NOT NULL,
                Message NVARCHAR(MAX) NOT NULL,
                Rating INT NOT NULL,
                PostedOn DATETIME NOT NULL DEFAULT GETDATE()
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure Reviews table exists:", e)


# Runs once when this module is imported (i.e. when Flask starts up).
ensure_reviews_table()


@app.route('/api/reviews', methods=['GET'])
def get_reviews():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Reviews ORDER BY ReviewId DESC")
        columns = [col[0] for col in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        for r in rows:
            for k, v in r.items():
                if not isinstance(v, (str, int, float, type(None))):
                    r[k] = str(v)
        return {"success": True, "data": rows}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/reviews', methods=['POST'])
def add_review():
    # Keys match the Vue ReviewForm's `form` object exactly: name, message, rating
    data = request.get_json()

    name = data.get('name')
    message = data.get('message')
    rating = data.get('rating')

    if not name or not message or not rating:
        return {"success": False, "error": "Name, Message and Rating are required"}, 400

    try:
        rating = int(rating)
    except (TypeError, ValueError):
        return {"success": False, "error": "Rating must be a number."}, 400

    if rating < 1 or rating > 5:
        return {"success": False, "error": "Rating must be between 1 and 5."}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO Reviews (Name, Message, Rating) VALUES (?, ?, ?)",
            (name, message, rating)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/reviews/<int:review_id>', methods=['DELETE'])
def delete_review(review_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Reviews WHERE ReviewId = ?", (review_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()

        if deleted == 0:
            return {"success": False, "error": "Review not found."}, 404

        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/debug/db-test')
def debug_db_test():
    try:
        conn = get_db_connection()
        conn.close()
        return {"db_connect": "success"}, 200
    except Exception as e:
        return {"db_connect": "failed", "error": str(e)}, 500


# ============================================================
# STUDENT FLOW (all student code lives in this one section)
#
#   1. Student registers   -> /student-registration  (Flask form, :5000)
#   2. Row goes to studentdb with Approved = 0
#   3. Admin approves      -> admin panel "Register Student" page (:5173)
#   4. Student logs in     -> /api/login  -> redirect to student panel (:5175)
#   5. Student panel calls /api/student/session:
#        has_college = False (college = 'Other') -> only Profile menu
#        has_college = True                      -> all menus
#   6. On Profile page the student picks a registered college
#        -> PUT /api/student/profile -> menus unlock
# ============================================================

def ensure_student_table():
    """Creates studentdb on startup if it doesn't exist."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='studentdb' AND xtype='U')
            CREATE TABLE studentdb (
                ID INT IDENTITY(1,1) PRIMARY KEY,
                Name NVARCHAR(255) NOT NULL,
                Email NVARCHAR(255) NOT NULL UNIQUE,
                MobileNo NVARCHAR(20) NOT NULL,
                CollegeName NVARCHAR(255) NOT NULL,
                Password NVARCHAR(255) NOT NULL,
                RegisteredOn DATE NOT NULL,
                Status NVARCHAR(10) NOT NULL DEFAULT 'Open',
                Approved BIT NOT NULL DEFAULT 0,
                Blocked BIT NOT NULL DEFAULT 0
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure studentdb table:", e)


ensure_student_table()


def ensure_student_profile_columns():
    """Adds City / CollegeCode to studentdb if they aren't there yet -
    same auto-migration pattern as ensure_college_status_columns()."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM sys.columns
                WHERE Name = N'City' AND Object_ID = Object_ID(N'studentdb')
            )
            ALTER TABLE studentdb ADD City NVARCHAR(100) NULL
        """)
        conn.commit()
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM sys.columns
                WHERE Name = N'CollegeCode' AND Object_ID = Object_ID(N'studentdb')
            )
            ALTER TABLE studentdb ADD CollegeCode NVARCHAR(50) NULL
        """)
        conn.commit()
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM sys.columns
                WHERE Name = N'OtherCollege' AND Object_ID = Object_ID(N'studentdb')
            )
            ALTER TABLE studentdb ADD OtherCollege NVARCHAR(255) NULL
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure studentdb profile columns:", e)


ensure_student_profile_columns()


def send_student_approved_email(to_email, name):
    login_url = f"{APP_BASE_URL}/login.html"
    html_body = f"""
    <html>
    <body style="margin:0; padding:0; background-color:#f4f4f7; font-family: 'Segoe UI', Arial, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#f4f4f7; padding: 40px 0;">
            <tr>
                <td align="center">
                    <table width="600" cellpadding="0" cellspacing="0" style="background-color:#ffffff; border-radius:10px; overflow:hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.08);">
                        <tr>
                            <td style="background-color:#2d2d3a; padding: 35px 40px; text-align:center;">
                                <h1 style="margin:0; color:#ffffff; font-size:24px;">
                                    <span style="color:#ff6b35;">CAMPUS</span>CONNECT AI
                                </h1>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 40px;">
                                <h2 style="color:#2d2d3a; margin-top:0;">Your student account is approved</h2>
                                <p style="color:#555555; font-size:15px; line-height:1.6;">
                                    Hi {name}, your <strong>student registration</strong> on CampusConnect AI has been
                                    approved. You can now log in with the email and password you registered with.
                                </p>
                                <div style="text-align:center; margin: 30px 0;">
                                    <a href="{login_url}" style="background-color:#fd7e14; color:#ffffff; text-decoration:none; padding: 14px 32px; border-radius:8px; font-weight:600; display:inline-block;">
                                        Log In to Your Student Panel
                                    </a>
                                </div>
                            </td>
                        </tr>
                        <tr>
                            <td style="background-color:#f4f4f7; padding: 25px 40px; text-align:center; border-top:1px solid #eaeaea;">
                                <p style="color:#999999; font-size:13px; margin:0;">
                                    Best regards,<br>
                                    <strong style="color:#2d2d3a;">Team CampusConnect AI</strong><br>
                                    NRSolution4u
                                </p>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """
    msg = MIMEText(html_body, 'html')
    msg['Subject'] = 'Your CampusConnect AI student account is approved'
    msg['From'] = EMAIL_SENDER
    msg['To'] = to_email
    smtp_send(to_email, msg)


def student_login(email, password, next_url):
    """Called by /api/login when the email isn't in logindb or collegedb.
    Returns a (json, status) tuple, or None if no such student."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT ID, Email, Password, Approved, Blocked FROM studentdb WHERE Email = ?",
        (email,)
    )
    st = cursor.fetchone()
    cursor.close()
    conn.close()

    if not st:
        return None

    if not check_password_hash(st.Password, password):
        return {"success": False, "error": "Invalid email or password."}, 401
    if st.Blocked:
        return {"success": False, "error": "Your account has been blocked. Please contact the admin."}, 403
    if not st.Approved:
        return {"success": False, "error": "Your registration is still awaiting admin approval."}, 403

    session['logged_in'] = True
    session['user_email'] = st.Email
    session['role'] = 'student'
    session['student_id'] = st.ID
    session.pop('college_id', None)

    return {"success": True, "role": "student", "redirect": next_url or STUDENT_DASHBOARD_URL}, 200


@app.route('/student-registration')
def student_registration():
    return render_template('student_registration.html')


@app.route('/api/colleges', methods=['GET'])
def get_colleges():
    """Every college registered through Campus Registration (collegedb).
    To show only approved ones, add:  WHERE Approved = 1"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT CollegeName FROM collegedb ORDER BY CollegeName")
        names = [r[0] for r in cursor.fetchall() if r[0]]
        cursor.close()
        conn.close()
        return {"success": True, "data": names}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/student-register', methods=['POST'])
def register_student_account():
    data = request.get_json(silent=True) or {}

    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip()
    mobile = (data.get('mobile') or '').strip()
    college_name = (data.get('college_name') or '').strip()
    other_college = (data.get('other_college') or '').strip()
    password = data.get('password') or ''
    status = data.get('status') or 'Open'

    if not name or not email or not mobile or not college_name or not password:
        return {"success": False, "error": "Missing required fields"}, 400
    if college_name != 'Other':
        other_college = ''
    if not mobile.isdigit() or not (10 <= len(mobile) <= 15):
        return {"success": False, "error": "Enter a valid mobile number."}, 400
    if len(password) < 6:
        return {"success": False, "error": "Password must be at least 6 characters."}, 400
    if status not in ('Open', 'Close'):
        return {"success": False, "error": "Status must be 'Open' or 'Close'."}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT 1 FROM studentdb WHERE Email = ?", (email,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return {"success": False, "error": "This email is already registered."}, 409

        # An email that belongs to a campus account can't also be a student
        # (login checks collegedb first, so it would open the campus panel).
        cursor.execute("SELECT 1 FROM collegedb WHERE Email = ?", (email,))
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return {"success": False, "error": "This email is already used by a campus account. Please use a different email."}, 409

        # College must be a registered campus, or the literal "Other"
        if college_name != 'Other':
            cursor.execute("SELECT 1 FROM collegedb WHERE CollegeName = ?", (college_name,))
            if not cursor.fetchone():
                cursor.close()
                conn.close()
                return {"success": False, "error": "Please choose a college from the list."}, 400

        cursor.execute(
            """INSERT INTO studentdb
               (Name, Email, MobileNo, CollegeName, OtherCollege, Password, RegisteredOn, Status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, email, mobile, college_name, other_college or None,
             generate_password_hash(password), date.today(), status)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


# ---- Admin panel: student registrations ----
@app.route('/api/students', methods=['GET'])
def get_students():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT ID, Name, Email, MobileNo, CollegeName, RegisteredOn, Status, Approved, Blocked, OtherCollege "
            "FROM studentdb ORDER BY ID DESC"
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        data = [
            {
                "id": r[0], "name": r[1], "email": r[2], "mobile": r[3],
                "college_name": (f"Other - {r[9]}" if r[4] == 'Other' and r[9] else r[4]),
                "registered_on": str(r[5]) if r[5] else "",
                "status": r[6], "approved": bool(r[7]), "blocked": bool(r[8])
            }
            for r in rows
        ]
        return {"success": True, "data": data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/students/<int:student_id>/approve', methods=['PUT'])
def approve_student(student_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE studentdb SET Approved = 1, Blocked = 0 WHERE ID = ?", (student_id,))
        conn.commit()
        if cursor.rowcount == 0:
            cursor.close()
            conn.close()
            return {"success": False, "error": "Student not found."}, 404
        cursor.execute("SELECT Name, Email FROM studentdb WHERE ID = ?", (student_id,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

    if row and row.Email:
        try:
            send_student_approved_email(row.Email, row.Name)
        except Exception as e:
            print("EMAIL ERROR:", e)  # approval already saved; email is best-effort

    return {"success": True}, 200


def _set_student_flag(student_id, sql):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(sql, (student_id,))
        conn.commit()
        updated = cursor.rowcount
        cursor.close()
        conn.close()
        if updated == 0:
            return {"success": False, "error": "Student not found."}, 404
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/students/<int:student_id>/block', methods=['PUT'])
def block_student(student_id):
    return _set_student_flag(student_id, "UPDATE studentdb SET Blocked = 1 WHERE ID = ?")


@app.route('/api/students/<int:student_id>/unblock', methods=['PUT'])
def unblock_student(student_id):
    return _set_student_flag(student_id, "UPDATE studentdb SET Blocked = 0 WHERE ID = ?")


@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    return _set_student_flag(student_id, "DELETE FROM studentdb WHERE ID = ?")


# ---- Student panel APIs (the logged-in student's own data) ----
@app.route('/api/student/session', methods=['GET'])
def student_session():
    """Student panel calls this on load.
    has_college = False  -> only the Profile menu (college is 'Other')
    has_college = True   -> all menus
    """
    if session.get('role') != 'student' or not session.get('student_id'):
        return {"success": True, "logged_in": False}, 200

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT Name, Email, CollegeName, Approved, Blocked FROM studentdb WHERE ID = ?",
            (session['student_id'],)
        )
        row = cursor.fetchone()
        cursor.close()
        conn.close()
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

    if not row:
        session.clear()
        return {"success": True, "logged_in": False}, 200

    has_college = bool(row.CollegeName) and row.CollegeName != 'Other'

    return {
        "success": True,
        "logged_in": True,
        "approved": bool(row.Approved),
        "blocked": bool(row.Blocked),
        "name": row.Name,
        "email": row.Email,
        "college_name": row.CollegeName,
        "has_college": has_college,
        "profile_completed": has_college
    }, 200


@app.route('/api/student/profile', methods=['GET'])
@requires_student
def get_student_profile():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT ID, Name, Email, MobileNo, CollegeName, RegisteredOn, City, CollegeCode, OtherCollege "
            "FROM studentdb WHERE ID = ?",
            (session['student_id'],)
        )
        r = cursor.fetchone()
        cursor.close()
        conn.close()

        if not r:
            session.clear()
            return {"success": False, "error": "Account no longer exists."}, 404

        return {
            "success": True,
            "data": {
                "id": r.ID,
                "name": r.Name,
                "email": r.Email,
                "mobile": r.MobileNo,
                "college_name": r.CollegeName,
                "registered_on": str(r.RegisteredOn) if r.RegisteredOn else "",
                "city": r.City,
                "college_code": r.CollegeCode,
                "other_college": r.OtherCollege,
                "has_college": bool(r.CollegeName) and r.CollegeName != 'Other'
            }
        }, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/student/profile', methods=['PUT'])
@requires_student
def update_student_profile():
    """Profile page: student adds their college (only while it is 'Other').
    The college must be one that is registered as a Campus."""
    data = request.get_json(silent=True) or {}
    college_name = (data.get('college_name') or '').strip()
    city = (data.get('city') or '').strip()

    if not college_name or college_name.lower() == 'other':
        return {"success": False, "error": "Please choose your college or type its name."}, 400
    if len(college_name) > 255:
        return {"success": False, "error": "College name is too long."}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT CollegeName FROM studentdb WHERE ID = ?", (session['student_id'],))
        current = cursor.fetchone()
        if not current:
            cursor.close()
            conn.close()
            return {"success": False, "error": "Student not found."}, 404
        if current.CollegeName != 'Other':
            cursor.close()
            conn.close()
            return {"success": False, "error": "College is already set."}, 403

        # The college can be one from the list OR a name the student typed
        # (college not registered as a campus yet), so no collegedb check here.
        cursor.execute(
            "UPDATE studentdb SET CollegeName = ?, City = ?, OtherCollege = NULL WHERE ID = ?",
            (college_name, city or None, session['student_id'])
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


# ---- Chatbook (student group chat) ----
CHATBOOK_ONLINE_SECONDS = 20


def ensure_chatbook_tables():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='chatbook_messages' AND xtype='U')
            CREATE TABLE chatbook_messages (
                id INT IDENTITY(1,1) PRIMARY KEY,
                sender_id INT NOT NULL,
                sender_name NVARCHAR(255) NOT NULL,
                text NVARCHAR(1000) NOT NULL,
                reply_to_id INT NULL,
                created_at DATETIME NOT NULL DEFAULT GETUTCDATE()
            )
        """)
        conn.commit()
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='chatbook_presence' AND xtype='U')
            CREATE TABLE chatbook_presence (
                student_id INT PRIMARY KEY,
                name NVARCHAR(255) NOT NULL,
                last_seen DATETIME NOT NULL
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure chatbook tables:", e)


ensure_chatbook_tables()


@app.route('/api/chatbook/sync', methods=['GET'])
@requires_student
def chatbook_sync():
    """One call does everything: marks this student online, returns who is
    online, and returns any messages newer than ?after_id=."""
    student_id = session['student_id']
    try:
        after_id = int(request.args.get('after_id', 0))
    except ValueError:
        after_id = 0

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT Name FROM studentdb WHERE ID = ?", (student_id,))
        me_row = cursor.fetchone()
        if not me_row:
            cursor.close()
            conn.close()
            session.clear()
            return {"success": False, "error": "Account no longer exists."}, 401
        my_name = me_row.Name

        # 1. mark me online
        cursor.execute(
            "UPDATE chatbook_presence SET last_seen = GETUTCDATE(), name = ? WHERE student_id = ?",
            (my_name, student_id)
        )
        if cursor.rowcount == 0:
            cursor.execute(
                "INSERT INTO chatbook_presence (student_id, name, last_seen) VALUES (?, ?, GETUTCDATE())",
                (student_id, my_name)
            )

        # 2. who is online right now
        cursor.execute(
            "SELECT student_id, name FROM chatbook_presence "
            "WHERE last_seen >= DATEADD(SECOND, ?, GETUTCDATE()) ORDER BY name",
            (-CHATBOOK_ONLINE_SECONDS,)
        )
        online = [{"id": r.student_id, "name": r.name} for r in cursor.fetchall()]

        # 3. messages (first load = last 100, after that only new ones)
        select = """
            SELECT {top} m.id, m.sender_id, m.sender_name, m.text, m.created_at,
                   r.id AS r_id, r.sender_id AS r_sender_id,
                   r.sender_name AS r_sender_name, r.text AS r_text
            FROM chatbook_messages m
            LEFT JOIN chatbook_messages r ON r.id = m.reply_to_id
            WHERE m.id > ?
            ORDER BY m.id {direction}
        """
        if after_id == 0:
            cursor.execute(select.format(top="TOP 100", direction="DESC"), (after_id,))
            rows = list(reversed(cursor.fetchall()))
        else:
            cursor.execute(select.format(top="", direction="ASC"), (after_id,))
            rows = cursor.fetchall()

        messages = [
            {
                "id": r.id,
                "senderId": r.sender_id,
                "sender": r.sender_name,
                "text": r.text,
                "time": r.created_at.isoformat() + "Z",
                "replyTo": (
                    {"id": r.r_id, "senderId": r.r_sender_id,
                     "sender": r.r_sender_name, "text": r.r_text}
                    if r.r_id else None
                ),
            }
            for r in rows
        ]

        conn.commit()
        cursor.close()
        conn.close()

        return {
            "success": True,
            "me": {"id": student_id, "name": my_name},
            "online": online,
            "messages": messages,
        }, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/chatbook/messages', methods=['POST'])
@requires_student
def chatbook_send():
    data = request.get_json(silent=True) or {}
    text = (data.get('text') or '').strip()[:1000]
    reply_to_id = data.get('reply_to_id')

    if not text:
        return {"success": False, "error": "Empty message."}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT Name FROM studentdb WHERE ID = ?", (session['student_id'],))
        me_row = cursor.fetchone()
        if not me_row:
            cursor.close()
            conn.close()
            return {"success": False, "error": "Account no longer exists."}, 401

        cursor.execute(
            "INSERT INTO chatbook_messages (sender_id, sender_name, text, reply_to_id) VALUES (?, ?, ?, ?)",
            (session['student_id'], me_row.Name, text, reply_to_id)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/student/dashboard-counts', methods=['GET'])
@requires_student
def student_dashboard_counts():
    """Total counts for the student dashboard cards (same style as admin)."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        def count(sql):
            cursor.execute(sql)
            return cursor.fetchone()[0]

        data = {
            "services": count("SELECT COUNT(*) FROM Internship"),
            "rojgarsetu": count("SELECT COUNT(*) FROM RojgarSetu"),
            "expertise": count("SELECT COUNT(*) FROM Expertdb"),
            "review": count("SELECT COUNT(*) FROM Reviews"),
            "chatbook": count("SELECT COUNT(*) FROM chatbook_messages"),
        }

        cursor.close()
        conn.close()
        return {"success": True, **data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


# ---- RojgarSetu: student applications (applydb) ----
@app.route('/api/apply', methods=['POST'])
@requires_student
def apply_job():
    data = request.get_json(silent=True) or {}

    jobid = data.get('jobid')
    jobtitle = (data.get('jobtitle') or '').strip()
    company = (data.get('company') or '').strip()

    if not jobid or not jobtitle or not company:
        return {"success": False, "message": "Missing required fields"}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT ID, Name, Email, MobileNo FROM studentdb WHERE ID = ?",
            (session['student_id'],)
        )
        st = cursor.fetchone()
        if not st:
            cursor.close()
            conn.close()
            session.clear()
            return {"success": False, "message": "Account no longer exists."}, 401

        cursor.execute(
            "SELECT 1 FROM applydb WHERE jobid = ? AND email = ?",
            (jobid, st.Email)
        )
        if cursor.fetchone():
            cursor.close()
            conn.close()
            return {"success": False, "message": "Already applied to this job"}, 409

        cursor.execute(
            """INSERT INTO applydb (jobid, jobtitle, company, name, email, mobile, studentid)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (jobid, jobtitle, company, st.Name, st.Email, st.MobileNo, st.ID)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True, "message": "Applied successfully"}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "message": str(e)}, 500


@app.route('/api/applied', methods=['GET'])
@requires_student
def applied_jobs():
    """Job ids jo logged-in student pehle apply kar chuka hai."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Email FROM studentdb WHERE ID = ?", (session['student_id'],))
        st = cursor.fetchone()
        if not st:
            cursor.close()
            conn.close()
            return {"success": True, "data": []}, 200

        cursor.execute("SELECT jobid FROM applydb WHERE email = ?", (st.Email,))
        ids = [r[0] for r in cursor.fetchall()]
        cursor.close()
        conn.close()
        return {"success": True, "data": ids}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "message": str(e)}, 500

# ---- Connect page (expert panel): message an expert ----
# The expert LIST reuses the existing GET /api/experts route, so only the send route is new. ----

def requires_login(f):
    """Any logged-in user (admin / expert / college / student)."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('user_email'):
            return {"success": False, "error": "Not logged in."}, 401
        return f(*args, **kwargs)
    return decorated


@app.route('/api/connect/send', methods=['POST'])
def connect_send():
    """Emails the message to the chosen expert. The expert's address is
    looked up on the server, so it is never exposed to the browser."""
    data = request.get_json(silent=True) or {}
    expert_id = data.get('expert_id')
    from_email = (data.get('from_email') or session.get('user_email') or '').replace('\r', '').replace('\n', '').strip()
    subject = (data.get('subject') or '').replace('\r', '').replace('\n', ' ').strip()
    message = (data.get('message') or '').strip()

    if not expert_id or not from_email or not subject or not message:
        return {"success": False, "error": "Email, subject and message are required."}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Name, Email FROM Expertdb WHERE ID = ?", (expert_id,))
        expert = cursor.fetchone()
        cursor.close()
        conn.close()
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

    if not expert or not expert.Email:
        return {"success": False, "error": "Expert not found."}, 404

    body = f"You have a new message on CampusConnect AI from {from_email}.\n\n{message}"
    msg = MIMEText(body, 'plain')
    msg['Subject'] = subject
    msg['From'] = EMAIL_SENDER
    msg['To'] = expert.Email
    msg['Reply-To'] = from_email

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=20) as server:
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, expert.Email, msg.as_string())
    except Exception as e:
        print("EMAIL ERROR:", e)
        return {"success": False, "error": "Could not send the email."}, 500

    return {"success": True}, 200

# ---- Email OTP for campus registration ----
otp_store = {}  # email -> {"otp", "expires", "attempts", "verified", "last_sent"}


def send_otp_email(to_email, name, otp):
    body = (
        f"Hi {name},\n\n"
        f"Your Campus Connect OTP is: {otp}\n"
        f"It is valid for 10 minutes. Do not share it with anyone."
    )
    msg = MIMEText(body, 'plain')
    msg['Subject'] = 'OTP for your Campus Registration authentication'
    msg['From'] = EMAIL_SENDER
    msg['To'] = to_email

    smtp_send(to_email, msg)


@app.route('/api/send-otp', methods=['POST'])
def api_send_otp():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower()
    name = (data.get('name') or 'there').strip()

    if not email:
        return {"success": False, "error": "Email is required."}, 400

    rec = otp_store.get(email)
    if rec and time.time() - rec["last_sent"] < 30:
        return {"success": False, "error": "Please wait 30 seconds before requesting another OTP."}, 429

    otp = str(random.SystemRandom().randint(100000, 999999))
    try:
        send_otp_email(email, name, otp)
    except Exception as e:
        print("OTP EMAIL ERROR:", e)
        return {"success": False, "error": "Could not send OTP email. Please try again."}, 500

    otp_store[email] = {
        "otp": otp,
        "expires": time.time() + 600,
        "attempts": 0,
        "verified": False,
        "last_sent": time.time(),
    }
    return {"success": True}, 200


@app.route('/api/verify-otp', methods=['POST'])
def api_verify_otp():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower()
    otp = (data.get('otp') or '').strip()
    rec = otp_store.get(email)

    if not rec or time.time() > rec["expires"]:
        return {"success": False, "error": "OTP expired. Please request a new one."}, 400
    if rec["attempts"] >= 5:
        return {"success": False, "error": "Too many attempts. Please request a new OTP."}, 429

    rec["attempts"] += 1
    if not hmac.compare_digest(rec["otp"], otp):
        return {"success": False, "error": "Incorrect OTP. Please try again."}, 400

    rec["verified"] = True
    return {"success": True}, 200

# ---- Create Add: public advertisement cards (logo, org name, description, visit link) ----
CAMPUS_ADS_FOLDER = os.path.join(app.root_path, 'static', 'uploads', 'ads')
ALLOWED_AD_LOGO_EXT = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

def allowed_ad_logo(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_AD_LOGO_EXT


def ensure_campus_ads_table():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='CampusAds' AND xtype='U')
            CREATE TABLE CampusAds (
                AdId INT IDENTITY(1,1) PRIMARY KEY,
                OrganizationName NVARCHAR(255) NOT NULL,
                Description NVARCHAR(200) NOT NULL,
                VisitLink NVARCHAR(500) NOT NULL,
                LogoPath NVARCHAR(300) NULL,
                CreatedOn DATETIME NOT NULL DEFAULT GETDATE()
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure CampusAds table exists:", e)


ensure_campus_ads_table()


def fetch_campus_ads():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT AdId, OrganizationName, Description, VisitLink, LogoPath "
        "FROM CampusAds ORDER BY AdId DESC"
    )
    columns = [col[0] for col in cursor.description]
    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return rows


@app.route('/api/ads', methods=['GET'])
def get_campus_ads():
    try:
        return {"success": True, "data": fetch_campus_ads()}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/ads', methods=['POST'])
def add_campus_ad():
    org = (request.form.get('organization_name') or '').strip()
    desc = (request.form.get('description') or '').strip()
    link = (request.form.get('visit_link') or '').strip()
    logo = request.files.get('logo')

    if not org or not desc or not link:
        return {"success": False, "error": "All fields are required."}, 400
    if not logo or not logo.filename:
        return {"success": False, "error": "College logo is required."}, 400
    if not allowed_ad_logo(logo.filename):
        return {"success": False, "error": "Logo must be png, jpg, jpeg, gif or webp."}, 400

    os.makedirs(CAMPUS_ADS_FOLDER, exist_ok=True)
    filename = f"{secrets.token_hex(6)}_{secure_filename(logo.filename)}"
    logo.save(os.path.join(CAMPUS_ADS_FOLDER, filename))

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO CampusAds (OrganizationName, Description, VisitLink, LogoPath) VALUES (?, ?, ?, ?)",
            (org, desc, link, f"uploads/ads/{filename}")
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/ads/<int:ad_id>', methods=['DELETE'])
def delete_campus_ad(ad_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT LogoPath FROM CampusAds WHERE AdId = ?", (ad_id,))
        row = cursor.fetchone()
        cursor.execute("DELETE FROM CampusAds WHERE AdId = ?", (ad_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()

        if deleted == 0:
            return {"success": False, "error": "Ad not found."}, 404

        if row and row.LogoPath:
            path = os.path.join(app.root_path, 'static', row.LogoPath)
            if os.path.exists(path):
                os.remove(path)

        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

# ---- Forgot / Reset password (admin, expert, college, student) ----
import hashlib
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature

reset_serializer = URLSafeTimedSerializer(app.secret_key)

# (table, email column, password column) - searched in this order
ACCOUNT_TABLES = [
    ("logindb", "email", "password"),
    ("collegedb", "Email", "Password"),
    ("studentdb", "Email", "Password"),
]


def find_account(email):
    """Returns (table, email_col, pw_col, current_password_value) or None."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        for table, email_col, pw_col in ACCOUNT_TABLES:
            cursor.execute(f"SELECT {pw_col} FROM {table} WHERE {email_col} = ?", (email,))
            row = cursor.fetchone()
            if row:
                return table, email_col, pw_col, row[0]
        return None
    finally:
        cursor.close()
        conn.close()


def password_fingerprint(pw_value):
    # Ties the token to the current password, so it stops working once used
    return hashlib.sha256((pw_value or "").encode("utf-8")).hexdigest()[:16]


def load_reset_token(token):
    """Returns the email if the token is valid, unexpired and unused."""
    try:
        data = reset_serializer.loads(token, salt="password-reset", max_age=1800)
    except (SignatureExpired, BadSignature):
        return None
    acc = find_account(data["e"])
    if not acc or password_fingerprint(acc[3]) != data["f"]:
        return None
    return data["e"]


def send_reset_email(to_email, link):
    body = (
        "We received a request to reset your CampusConnect AI password.\n\n"
        f"Click the link below to set a new password (valid for 30 minutes):\n{link}\n\n"
        "If you didn't request this, you can ignore this email."
    )
    msg = MIMEText(body, 'plain')
    msg['Subject'] = 'Reset your CampusConnect AI password'
    msg['From'] = EMAIL_SENDER
    msg['To'] = to_email
    smtp_send(to_email, msg)


@app.route('/forgot-password')
def forgot_password():
    return render_template('forgot-password.html')


@app.route('/api/forgot-password', methods=['POST'])
def api_forgot_password():
    data = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip()
    if email:
        try:
            acc = find_account(email)
            if acc:
                token = reset_serializer.dumps(
                    {"e": email, "f": password_fingerprint(acc[3])}, salt="password-reset"
                )
                link = f"{APP_BASE_URL}/reset-password/{token}"
                send_reset_email(email, link)
        except Exception as e:
            print("FORGOT PASSWORD ERROR:", e)
    # Same reply whether or not the email exists
    return {"success": True, "message": "If that email is registered, a reset link has been sent."}, 200


@app.route('/reset-password/<token>')
def reset_password_page(token):
    return render_template('reset-password.html', valid=bool(load_reset_token(token)), token=token)


@app.route('/api/reset-password/<token>', methods=['POST'])
def api_reset_password(token):
    email = load_reset_token(token)
    if not email:
        return {"success": False, "message": "This link is invalid or has expired."}, 400

    data = request.get_json(silent=True) or {}
    pw = data.get('password') or ''
    if len(pw) < 6:
        return {"success": False, "message": "Password must be at least 6 characters."}, 400

    acc = find_account(email)
    if not acc:
        return {"success": False, "message": "Account not found."}, 404
    table, email_col, pw_col, _ = acc

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            f"UPDATE {table} SET {pw_col} = ? WHERE {email_col} = ?",
            (generate_password_hash(pw), email)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True, "message": "Password updated. Redirecting to login..."}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "message": "Could not update password."}, 500

@app.route('/api/campus/dashboard-counts', methods=['GET'])
@requires_college
def campus_dashboard_counts():
    """Counts for the campus panel dashboard cards."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        def count(sql, params=()):
            cursor.execute(sql, params)
            return cursor.fetchone()[0]

        cursor.execute("SELECT CollegeName FROM collegedb WHERE ID = ?", (session['college_id'],))
        row = cursor.fetchone()
        college_name = row.CollegeName if row else ''

        data = {
            "news": count("SELECT COUNT(*) FROM News"),
            "rojgarsetu": count("SELECT COUNT(*) FROM RojgarSetu"),
            "review": count("SELECT COUNT(*) FROM Reviews"),
        }

        cursor.close()
        conn.close()
        return {"success": True, **data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


# ---- Expert requests: student -> expert ----
def ensure_expert_requests_table():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='expert_requests' AND xtype='U')
            CREATE TABLE expert_requests (
                id INT IDENTITY(1,1) PRIMARY KEY,
                expert_id INT NOT NULL,
                student_id INT NOT NULL,
                student_name NVARCHAR(255) NOT NULL,
                student_email NVARCHAR(255) NOT NULL,
                message NVARCHAR(2000) NOT NULL,
                status NVARCHAR(10) NOT NULL DEFAULT 'New',
                created_at DATETIME NOT NULL DEFAULT GETUTCDATE()
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure expert_requests table:", e)


ensure_expert_requests_table()


@app.route('/api/expert-requests', methods=['POST'])
@requires_student
def create_expert_request():
    data = request.get_json(silent=True) or {}
    expert_id = data.get('expert_id')
    message = (data.get('message') or '').strip()[:2000]

    if not expert_id or not message:
        return {"success": False, "error": "Expert and message are required."}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT 1 FROM Expertdb WHERE ID = ?", (expert_id,))
        if not cursor.fetchone():
            cursor.close()
            conn.close()
            return {"success": False, "error": "Expert not found."}, 404

        cursor.execute("SELECT Name, Email FROM studentdb WHERE ID = ?", (session['student_id'],))
        st = cursor.fetchone()
        if not st:
            cursor.close()
            conn.close()
            session.clear()
            return {"success": False, "error": "Account no longer exists."}, 401

        cursor.execute(
            """INSERT INTO expert_requests (expert_id, student_id, student_name, student_email, message)
               VALUES (?, ?, ?, ?, ?)""",
            (expert_id, session['student_id'], st.Name, st.Email, message)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/expert/requests', methods=['GET'])
@requires_expert
def get_expert_requests():
    """Requests addressed to the logged-in expert (matched by email)."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """SELECT r.id, r.student_name, r.student_email, r.message, r.status, r.created_at
               FROM expert_requests r
               WHERE r.expert_id IN (SELECT ID FROM Expertdb WHERE Email = ?)
               ORDER BY r.id DESC""",
            (session['user_email'],)
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        data = [
            {
                "id": r.id,
                "student_name": r.student_name,
                "student_email": r.student_email,
                "message": r.message,
                "status": r.status,
                "created_at": r.created_at.isoformat() + "Z",
            }
            for r in rows
        ]
        return {"success": True, "data": data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/expert/requests/<int:req_id>/read', methods=['PUT'])
@requires_expert
def mark_expert_request_read(req_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE expert_requests SET status = 'Read'
               WHERE id = ? AND expert_id IN (SELECT ID FROM Expertdb WHERE Email = ?)""",
            (req_id, session['user_email'])
        )
        conn.commit()
        updated = cursor.rowcount
        cursor.close()
        conn.close()
        if updated == 0:
            return {"success": False, "error": "Request not found."}, 404
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/expert/me', methods=['GET'])
@requires_expert
def expert_me():
    """Logged-in expert's own name/email/photo for the panel header."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT Name, Email, Photo FROM Expertdb WHERE Email = ?",
            (session['user_email'],)
        )
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if not row:
            return {"success": False, "error": "Expert not found."}, 404
        return {
            "success": True,
            "data": {
                "name": row.Name,
                "email": row.Email,
                "photo_url": f"{APP_BASE_URL}/static/uploads/experts/{row.Photo}" if row.Photo else None
            }
        }, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

    
@app.route('/api/expert/dashboard-counts', methods=['GET'])
@requires_expert
def expert_dashboard_counts():
    """Counts for the expert panel dashboard cards."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """SELECT COUNT(*),
                      SUM(CASE WHEN status = 'New' THEN 1 ELSE 0 END)
               FROM expert_requests
               WHERE expert_id IN (SELECT ID FROM Expertdb WHERE Email = ?)""",
            (session['user_email'],)
        )
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return {
            "success": True,
            "requests": row[0] or 0,       # total requests received
            "new_requests": row[1] or 0    # unread ones
        }, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

# ============================================================
# EXPERT PANEL (admin): approve / block / unblock experts
# ============================================================

def ensure_expert_blocked_column():
    """Adds Blocked column to Expertdb if missing (auto-migration)."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM sys.columns
                WHERE Name = N'Blocked' AND Object_ID = Object_ID(N'Expertdb')
            )
            ALTER TABLE Expertdb ADD Blocked BIT NOT NULL DEFAULT 0
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure Expertdb Blocked column:", e)


ensure_expert_blocked_column()


def ensure_expert_approved_column():
    """Adds Approved column to Expertdb if missing (auto-migration)."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM sys.columns
                WHERE Name = N'Approved' AND Object_ID = Object_ID(N'Expertdb')
            )
            ALTER TABLE Expertdb ADD Approved BIT NOT NULL DEFAULT 0
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure Expertdb Approved column:", e)


ensure_expert_approved_column()
def ensure_expert_role_about_columns():
    """Adds Role / About columns to Expertdb if missing (auto-migration)."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        for col, typ in (("Role", "NVARCHAR(150)"), ("About", "NVARCHAR(MAX)")):
            cursor.execute(f"""
                IF NOT EXISTS (
                    SELECT 1 FROM sys.columns
                    WHERE Name = N'{col}' AND Object_ID = Object_ID(N'Expertdb')
                )
                ALTER TABLE Expertdb ADD {col} {typ} NULL
            """)
            conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure Expertdb Role/About columns:", e)


ensure_expert_role_about_columns()


@app.route('/api/experts/<int:expert_id>/approve', methods=['PUT'])
def approve_expert(expert_id):
    """Approves an expert, creates/refreshes their login and emails the password."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Name, Email FROM Expertdb WHERE ID = ?", (expert_id,))
        ex = cursor.fetchone()
        if not ex:
            cursor.close()
            conn.close()
            return {"success": False, "error": "Expert not found."}, 404

        cursor.execute("UPDATE Expertdb SET Approved = 1, Blocked = 0 WHERE ID = ?", (expert_id,))

        new_password = generate_random_password()
        hashed = generate_password_hash(new_password)
        cursor.execute(
            "UPDATE logindb SET password = ? WHERE email = ? AND role = 'expert'",
            (hashed, ex.Email)
        )
        if cursor.rowcount == 0:
            cursor.execute(
                "INSERT INTO logindb (email, password, role) VALUES (?, ?, 'expert')",
                (ex.Email, hashed)
            )
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

    email_sent = True
    try:
        send_expert_login_email(ex.Email, ex.Name, new_password)
    except Exception as e:
        email_sent = False
        print("EMAIL ERROR:", e)  # approval already saved; email is best-effort

    return {"success": True, "email_sent": email_sent}, 200


def _set_expert_blocked(expert_id, value):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE Expertdb SET Blocked = ? WHERE ID = ?", (value, expert_id))
        conn.commit()
        updated = cursor.rowcount
        cursor.close()
        conn.close()
        if updated == 0:
            return {"success": False, "error": "Expert not found."}, 404
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/experts/<int:expert_id>/block', methods=['PUT'])
def block_expert(expert_id):
    return _set_expert_blocked(expert_id, 1)


@app.route('/api/experts/<int:expert_id>/unblock', methods=['PUT'])
def unblock_expert(expert_id):
    return _set_expert_blocked(expert_id, 0)


@app.before_request
def kick_blocked_or_deleted_experts():
    """If a logged-in expert was blocked or deleted by the admin, end their
    session on their next request. This covers 'blocked experts can't use
    the panel' and 'deleted experts can't keep using their old login'."""
    if (session.get('role') or '').lower() != 'expert':
        return None
    if request.path.startswith('/static'):
        return None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT Blocked FROM Expertdb WHERE Email = ?", (session.get('user_email'),))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        if row is None or row.Blocked:
            session.clear()
            return {
                "success": False,
                "error": "Your account has been blocked or removed. Please contact the admin."
            }, 403
    except Exception as e:
        print("EXPERT CHECK ERROR:", e)
    return None

# ---- Quick Wash ----
def get_quickwash_connection():
    return get_db_connection()


def requires_student_or_admin(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if (session.get('role') or '').lower() not in ('student', 'admin'):
            return {"success": False, "error": "Not logged in."}, 401
        return f(*args, **kwargs)
    return decorated


def _qw_error(msg, code=400):
    return {"success": False, "error": msg, "message": msg}, code


@app.route('/api/quickwash', methods=['POST'])
def add_quickwash():
    data = request.get_json(silent=True) or {}
    name = (data.get('name') or '').strip()
    mobile = (data.get('mobile') or '').strip()
    email = (data.get('email') or '').strip() or None
    city = (data.get('city') or '').strip()
    map_location = (data.get('map_location') or '').strip()
    address = (data.get('address') or '').strip()
    amount = data.get('amount') or {}

    if not name or not city or not map_location or not address:
        return _qw_error("Name, city, map location and address are required.")
    if not (mobile.isdigit() and len(mobile) == 10):
        return _qw_error("Enter a valid 10-digit mobile number.")
    try:
        dry = float(amount.get('dry_clean'))
        press = float(amount.get('press'))
        wash = float(amount.get('wash'))
    except (TypeError, ValueError):
        return _qw_error("Amounts must be numbers.")
    if dry < 0 or press < 0 or wash < 0:
        return _qw_error("Amounts cannot be negative.")

    try:
        conn = get_quickwash_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO dbo.QuickWash
               (Name, Mobile, Email, City, MapLocation, Address, DryClean, Press, Wash)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, mobile, email, city, map_location, address, dry, press, wash)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return _qw_error(str(e), 500)


@app.route('/api/quickwash', methods=['GET'])
@requires_student_or_admin
def get_quickwash():
    city = (request.args.get('city') or '').strip()
    try:
        conn = get_quickwash_connection()
        cursor = conn.cursor()
        sql = """SELECT Id, Name, Mobile, Email, City, MapLocation, Address, DryClean, Press, Wash
                 FROM dbo.QuickWash WHERE IsActive = 1"""
        params = ()
        if city:
            sql += " AND City = ?"
            params = (city,)
        sql += " ORDER BY Id DESC"
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        data = [{
            "id": r.Id, "name": r.Name, "mobile": r.Mobile, "email": r.Email,
            "city": r.City, "map_location": r.MapLocation, "address": r.Address,
            "dry_clean": float(r.DryClean), "press": float(r.Press), "wash": float(r.Wash),
        } for r in rows]
        return {"success": True, "data": data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return _qw_error(str(e), 500)


@app.route('/api/quickwash/<int:shop_id>', methods=['DELETE'])
def delete_quickwash(shop_id):
    try:
        conn = get_quickwash_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM dbo.QuickWash WHERE Id = ?", (shop_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()
        if deleted == 0:
            return _qw_error("Shop not found.", 404)
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return _qw_error(str(e), 500)



# ---- Mess & Tiffin Finder ----
def ensure_mess_address_column():
    """Adds Address to dbo.MessTiffin if missing (auto-migration)."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM sys.columns
                WHERE Name = N'Address' AND Object_ID = Object_ID(N'dbo.MessTiffin')
            )
            ALTER TABLE dbo.MessTiffin ADD Address NVARCHAR(500) NULL
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure MessTiffin Address column:", e)


ensure_mess_address_column()


@app.route('/api/mess', methods=['POST'])
def add_mess():
    data = request.get_json(silent=True) or {}
    name = (data.get('name') or '').strip()
    mobile = (data.get('mobile') or '').strip()
    email = (data.get('email') or '').strip() or None
    city = (data.get('city') or '').strip()
    address = (data.get('address') or '').strip() or None
    map_location = (data.get('map_location') or '').strip()
    amount = data.get('amount') or {}

    if not name or not city or not map_location:
        return {"success": False, "error": "Name, city and map location are required."}, 400
    if not (mobile.isdigit() and len(mobile) == 10):
        return {"success": False, "error": "Enter a valid 10-digit mobile number."}, 400
    try:
        full = float(amount.get('full_tiffin'))
        half = float(amount.get('half_tiffin'))
    except (TypeError, ValueError):
        return {"success": False, "error": "Amounts must be numbers."}, 400
    if full < 0 or half < 0:
        return {"success": False, "error": "Amounts cannot be negative."}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO dbo.MessTiffin
               (Name, Mobile, Email, City, Address, MapLocation, FullTiffin, HalfTiffin)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, mobile, email, city, address, map_location, full, half)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/mess', methods=['GET'])
@requires_student_or_admin
def get_mess():
    city = (request.args.get('city') or '').strip()
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = """SELECT Id, Name, Mobile, Email, City, Address, MapLocation, FullTiffin, HalfTiffin
                 FROM dbo.MessTiffin WHERE IsActive = 1"""
        params = ()
        if city:
            sql += " AND City = ?"
            params = (city,)
        sql += " ORDER BY Id DESC"
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        data = [{
            "id": r.Id, "name": r.Name, "mobile": r.Mobile, "email": r.Email,
            "city": r.City, "address": r.Address or "", "map_location": r.MapLocation,
            "full_tiffin": float(r.FullTiffin), "half_tiffin": float(r.HalfTiffin),
        } for r in rows]
        return {"success": True, "data": data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


# ---- Hostel Near Me ----
def ensure_hostel_table():
    """Creates dbo.Hostel on startup if it doesn't exist, and adds Mobile if missing."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Hostel' AND xtype='U')
            CREATE TABLE dbo.Hostel (
                Id INT IDENTITY(1,1) PRIMARY KEY,
                Name NVARCHAR(150) NOT NULL,
                Address NVARCHAR(300) NOT NULL,
                HostelType NVARCHAR(10) NOT NULL,
                Facilities NVARCHAR(500) NULL,
                MapLocation NVARCHAR(500) NOT NULL,
                City NVARCHAR(100) NOT NULL,
                Mobile NVARCHAR(15) NOT NULL DEFAULT '',
                IsActive BIT NOT NULL DEFAULT 1,
                CreatedOn DATETIME NOT NULL DEFAULT GETDATE()
            )
        """)
        conn.commit()
        cursor.execute("""
            IF NOT EXISTS (
                SELECT 1 FROM sys.columns
                WHERE Name = N'Mobile' AND Object_ID = Object_ID(N'dbo.Hostel')
            )
            ALTER TABLE dbo.Hostel ADD Mobile NVARCHAR(15) NOT NULL DEFAULT ''
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure Hostel table:", e)


ensure_hostel_table()


def requires_admin(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if (session.get('role') or '').lower() != 'admin':
            return {"success": False, "error": "Not logged in."}, 401
        return f(*args, **kwargs)
    return decorated


def _hostel_fields(data):
    """Returns (values, error). values = name, address, type, facilities, map, city, mobile."""
    name = (data.get('name') or '').strip()
    address = (data.get('address') or '').strip()
    city = (data.get('city') or '').strip()
    mobile = (data.get('mobile') or '').strip()
    map_location = (data.get('map_location') or '').strip()
    hostel_type = (data.get('hostel_type') or '').strip().capitalize()
    facilities = (data.get('facilities') or '').strip() or None

    if not name or not address or not city or not map_location:
        return None, "Name, address, city and map location are required."
    if not (mobile.isdigit() and len(mobile) == 10):
        return None, "Enter a valid 10-digit mobile number."
    if hostel_type not in ('Big', 'Small'):
        return None, "Type must be Big or Small."
    return (name, address, hostel_type, facilities, map_location, city, mobile), None


@app.route('/api/hostel', methods=['POST'])
def add_hostel():
    vals, err = _hostel_fields(request.get_json(silent=True) or {})
    if err:
        return {"success": False, "error": err}, 400
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO dbo.Hostel
               (Name, Address, HostelType, Facilities, MapLocation, City, Mobile)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            vals
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/hostel', methods=['GET'])
@requires_student_or_admin
def get_hostel():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """SELECT Id, Name, Address, HostelType, Facilities, MapLocation, City, Mobile
               FROM dbo.Hostel WHERE IsActive = 1 ORDER BY Id DESC"""
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        data = [{
            "id": r.Id, "name": r.Name, "address": r.Address,
            "hostel_type": r.HostelType, "facilities": r.Facilities or "",
            "map_location": r.MapLocation, "city": r.City, "mobile": r.Mobile or "",
        } for r in rows]
        return {"success": True, "data": data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/hostel/<int:hostel_id>', methods=['PUT'])
def update_hostel(hostel_id):
    vals, err = _hostel_fields(request.get_json(silent=True) or {})
    if err:
        return {"success": False, "error": err}, 400
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE dbo.Hostel
               SET Name = ?, Address = ?, HostelType = ?, Facilities = ?,
                   MapLocation = ?, City = ?, Mobile = ?
               WHERE Id = ?""",
            (*vals, hostel_id)
        )
        conn.commit()
        updated = cursor.rowcount
        cursor.close()
        conn.close()
        if updated == 0:
            return {"success": False, "error": "Hostel not found."}, 404
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/hostel/<int:hostel_id>', methods=['DELETE'])
def delete_hostel(hostel_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM dbo.Hostel WHERE Id = ?", (hostel_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()
        if deleted == 0:
            return {"success": False, "error": "Hostel not found."}, 404
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

# ---- Library Locator ----
def ensure_library_table():
    """Creates dbo.Library on startup if it doesn't exist."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Library' AND xtype='U')
            CREATE TABLE dbo.Library (
                Id INT IDENTITY(1,1) PRIMARY KEY,
                Name NVARCHAR(150) NOT NULL,
                Email NVARCHAR(150) NULL,
                Mobile NVARCHAR(15) NOT NULL,
                City NVARCHAR(100) NOT NULL,
                MapLocation NVARCHAR(500) NOT NULL,
                Capacity INT NOT NULL,
                IsActive BIT NOT NULL DEFAULT 1,
                CreatedOn DATETIME NOT NULL DEFAULT GETDATE()
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure Library table:", e)


ensure_library_table()


def _library_fields(data):
    """Returns (values, error). values = name, email, mobile, city, map, capacity."""
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip() or None
    mobile = (data.get('mobile') or '').strip()
    city = (data.get('city') or '').strip()
    map_location = (data.get('map_location') or '').strip()

    if not name or not city or not map_location:
        return None, "Name, city and map location are required."
    if not (mobile.isdigit() and len(mobile) == 10):
        return None, "Enter a valid 10-digit mobile number."
    try:
        capacity = int(data.get('capacity'))
        if capacity < 0:
            raise ValueError
    except (TypeError, ValueError):
        return None, "Capacity must be a whole number."
    return (name, email, mobile, city, map_location, capacity), None


@app.route('/api/library', methods=['POST'])
def add_library():
    vals, err = _library_fields(request.get_json(silent=True) or {})
    if err:
        return {"success": False, "error": err}, 400
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO dbo.Library
               (Name, Email, Mobile, City, MapLocation, Capacity)
               VALUES (?, ?, ?, ?, ?, ?)""",
            vals
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/library', methods=['GET'])
@requires_student_or_admin
def get_library():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """SELECT Id, Name, Email, Mobile, City, MapLocation, Capacity
               FROM dbo.Library WHERE IsActive = 1 ORDER BY Id DESC"""
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        data = [{
            "id": r.Id, "name": r.Name, "email": r.Email or "", "mobile": r.Mobile,
            "city": r.City, "map_location": r.MapLocation, "capacity": r.Capacity,
        } for r in rows]
        return {"success": True, "data": data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/library/<int:library_id>', methods=['PUT'])
def update_library(library_id):
    vals, err = _library_fields(request.get_json(silent=True) or {})
    if err:
        return {"success": False, "error": err}, 400
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE dbo.Library
               SET Name = ?, Email = ?, Mobile = ?, City = ?, MapLocation = ?, Capacity = ?
               WHERE Id = ?""",
            (*vals, library_id)
        )
        conn.commit()
        updated = cursor.rowcount
        cursor.close()
        conn.close()
        if updated == 0:
            return {"success": False, "error": "Library not found."}, 404
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/library/<int:library_id>', methods=['DELETE'])
def delete_library(library_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM dbo.Library WHERE Id = ?", (library_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()
        if deleted == 0:
            return {"success": False, "error": "Library not found."}, 404
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


# ---- Vehicle Rental ----
VEHICLE_TYPES = ('Cycle', 'Scooter', 'Bike', 'Car')


def ensure_vehicle_table():
    """Creates dbo.VehicleRental on startup if it doesn't exist."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='VehicleRental' AND xtype='U')
            CREATE TABLE dbo.VehicleRental (
                Id INT IDENTITY(1,1) PRIMARY KEY,
                Name NVARCHAR(150) NOT NULL,
                Email NVARCHAR(150) NULL,
                Mobile NVARCHAR(15) NOT NULL,
                VehicleTypes NVARCHAR(200) NOT NULL,
                RatePerHour DECIMAL(10,2) NOT NULL,
                City NVARCHAR(100) NOT NULL,
                MapLocation NVARCHAR(500) NOT NULL,
                IsActive BIT NOT NULL DEFAULT 1,
                CreatedOn DATETIME NOT NULL DEFAULT GETDATE()
            )
        """)
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print("Could not ensure VehicleRental table:", e)


ensure_vehicle_table()


def _vehicle_fields(data):
    """Returns (values, error). values = name, email, mobile, types, rate, city, map."""
    name = (data.get('name') or '').strip()
    email = (data.get('email') or '').strip() or None
    mobile = (data.get('mobile') or '').strip()
    city = (data.get('city') or '').strip()
    map_location = (data.get('map_location') or '').strip()
    raw_types = data.get('vehicle_types') or ''
    if isinstance(raw_types, list):
        raw_types = ','.join(raw_types)
    types = [t.strip().capitalize() for t in raw_types.split(',') if t.strip()]

    if not name or not city or not map_location:
        return None, "Name, city and map location are required."
    if not (mobile.isdigit() and len(mobile) == 10):
        return None, "Enter a valid 10-digit mobile number."
    if not types or any(t not in VEHICLE_TYPES for t in types):
        return None, "Choose at least one valid vehicle type."
    try:
        rate = float(data.get('rate_per_hour'))
        if rate < 0:
            raise ValueError
    except (TypeError, ValueError):
        return None, "Rate per hour must be a positive number."
    return (name, email, mobile, ", ".join(types), rate, city, map_location), None


@app.route('/api/vehicle', methods=['POST'])
def add_vehicle():
    vals, err = _vehicle_fields(request.get_json(silent=True) or {})
    if err:
        return {"success": False, "error": err}, 400
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO dbo.VehicleRental
               (Name, Email, Mobile, VehicleTypes, RatePerHour, City, MapLocation)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            vals
        )
        conn.commit()
        cursor.close()
        conn.close()
        return {"success": True}, 201
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/vehicle', methods=['GET'])
@requires_student_or_admin
def get_vehicle():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """SELECT Id, Name, Email, Mobile, VehicleTypes, RatePerHour, City, MapLocation
               FROM dbo.VehicleRental WHERE IsActive = 1 ORDER BY Id DESC"""
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        data = [{
            "id": r.Id, "name": r.Name, "email": r.Email or "", "mobile": r.Mobile,
            "vehicle_types": r.VehicleTypes, "rate_per_hour": float(r.RatePerHour),
            "city": r.City, "map_location": r.MapLocation,
        } for r in rows]
        return {"success": True, "data": data}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500


@app.route('/api/vehicle/<int:vehicle_id>', methods=['PUT'])
def update_vehicle(vehicle_id):
    vals, err = _vehicle_fields(request.get_json(silent=True) or {})
    if err:
        return {"success": False, "error": err}, 400
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """UPDATE dbo.VehicleRental
               SET Name = ?, Email = ?, Mobile = ?, VehicleTypes = ?, RatePerHour = ?,
                   City = ?, MapLocation = ?
               WHERE Id = ?""",
            (*vals, vehicle_id)
        )
        conn.commit()
        updated = cursor.rowcount
        cursor.close()
        conn.close()
        if updated == 0:
            return {"success": False, "error": "Vehicle rental not found."}, 404
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

@app.route('/api/vehicle/<int:vehicle_id>', methods=['DELETE'])
def delete_vehicle(vehicle_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM dbo.VehicleRental WHERE Id = ?", (vehicle_id,))
        conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        conn.close()
        if deleted == 0:
            return {"success": False, "error": "Vehicle rental not found."}, 404
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500

@app.route('/api/experts/<int:expert_id>', methods=['PUT'])
def update_expert(expert_id):
    """Edit an expert's details. Email is not changed (it is the login id)."""
    name = (request.form.get('name') or '').strip()
    mobile = (request.form.get('mobile') or '').strip()
    domain = request.form.get('domain_select')
    if domain == 'Other':
        domain = request.form.get('domain_other')
    linkedin = request.form.get('linkedin') or None
    city = request.form.get('city') or None
    role = request.form.get('role') or None
    about = request.form.get('about') or None
    plan_type = request.form.get('plan_type', 'Yearly')
    amount = request.form.get('amount', 1200)
    transaction_id = request.form.get('transaction_id') or None
    payment_date = request.form.get('payment_date') or None
    expiry_date = request.form.get('expiry_date') or None

    if not name or not mobile or not domain:
        return {"success": False, "error": "Name, mobile and domain are required."}, 400

    photo_filename = None
    photo = request.files.get('photo')
    if photo and photo.filename and allowed_file(photo.filename):
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        photo_filename = secure_filename(f"{mobile}_{photo.filename}")
        photo.save(os.path.join(UPLOAD_FOLDER, photo_filename))

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        # COALESCE keeps the old photo when no new one is uploaded
        cursor.execute(
            """UPDATE Expertdb
               SET Name = ?, Mobile = ?, Domain = ?, LinkedinURL = ?, City = ?,
                   Role = ?, About = ?, PlanType = ?, Amount = ?, TransactionID = ?,
                   PaymentDate = ?, ExpiryDate = ?, Photo = COALESCE(?, Photo)
               WHERE ID = ?""",
            (name, mobile, domain, linkedin, city, role, about, plan_type, amount,
             transaction_id, payment_date, expiry_date, photo_filename, expert_id)
        )
        conn.commit()
        updated = cursor.rowcount
        cursor.close()
        conn.close()
        if updated == 0:
            return {"success": False, "error": "Expert not found."}, 404
        return {"success": True}, 200
    except Exception as e:
        print("DB ERROR:", e)
        return {"success": False, "error": str(e)}, 500
    
if __name__ == '__main__':
    app.run(debug=True)