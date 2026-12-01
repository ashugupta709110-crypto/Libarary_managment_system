# import secrets
# import smtplib
# from email.message import EmailMessage
# from datetime import date, datetime, timedelta
# from flask import Flask, request, jsonify, g
# from flask_cors import CORS
# from werkzeug.security import check_password_hash, generate_password_hash
# from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
# import mysql.connector
# import os
# from flask import send_from_directory
# app = Flask(__name__)
# CORS(app)

# FINE_PER_DAY = 5  # rupees
# SECRET_KEY = "change-this-to-any-long-random-text-123xyz"
# serializer = URLSafeTimedSerializer(SECRET_KEY)

# # ----- OTP / email settings -----
# SMTP_USER = ""           # your Gmail address, e.g. "yourname@gmail.com"
# SMTP_APP_PASSWORD = ""   # the 16-character Gmail App Password
# OTP_MINUTES = 10         # how long an OTP stays valid
# MAX_OTP_ATTEMPTS = 5     # wrong tries allowed per OTP

# PUBLIC_PATHS = {"/api/login", "/api/forgot-password", "/api/reset-password"}


# def get_db():
#     return mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Kota@321",  
#         database="library_db",
#     )


# def fetch(sql, params=()):
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     cur.execute(sql, params)
#     rows = cur.fetchall()
#     db.close()
#     return rows


# def run(sql, params=()):
#     db = get_db()
#     cur = db.cursor()
#     cur.execute(sql, params)
#     db.commit()
#     new_id = cur.lastrowid
#     db.close()
#     return new_id


# def clean(v):
#     """Turn an empty string into None so MySQL stores NULL."""
#     return None if v in ("", None) else v


# def get_or_create_category(name):
#     """Return the category_id for a name, creating the category if it is new."""
#     name = (name or "").strip()
#     if not name:
#         return None
#     rows = fetch("SELECT category_id FROM categories WHERE name=%s", (name,))
#     if rows:
#         return rows[0]["category_id"]
#     return run("INSERT INTO categories (name) VALUES (%s)", (name,))


# def send_otp_email(to_email, otp):
#     # Demo mode: if no email settings are filled in, print the OTP in this terminal
#     if not SMTP_USER or not SMTP_APP_PASSWORD:
#         print(f"[DEMO MODE] OTP for {to_email}: {otp}")
#         return
#     msg = EmailMessage()
#     msg["Subject"] = "Library Management System - password reset code"
#     msg["From"] = SMTP_USER
#     msg["To"] = to_email
#     msg.set_content(
#         f"Your OTP is {otp}.\n"
#         f"It is valid for {OTP_MINUTES} minutes.\n"
#         "If you did not ask for this, you can ignore this email."
#     )
#     with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
#         server.starttls()
#         server.login(SMTP_USER, SMTP_APP_PASSWORD)
#         server.send_message(msg)


# def bad_otp():
#     return jsonify({"error": "Invalid or expired OTP"}), 400


# # ---------- Login ----------
# @app.before_request
# def require_login():
#     if request.method == "OPTIONS" or request.path in PUBLIC_PATHS:
#         return
#     token = request.headers.get("Authorization", "").replace("Bearer ", "")
#     try:
#         g.admin_id = serializer.loads(token, max_age=8 * 3600)  # valid for 8 hours
#     except (BadSignature, SignatureExpired):
#         return jsonify({"error": "Please log in first"}), 401


# @app.route("/api/login", methods=["POST"])
# def login():
#     d = request.json
#     rows = fetch("SELECT * FROM admins WHERE username=%s", (d.get("username"),))
#     if not rows or not check_password_hash(rows[0]["password_hash"], d.get("password", "")):
#         return jsonify({"error": "Incorrect username or password"}), 401
#     token = serializer.dumps(rows[0]["admin_id"])
#     return jsonify({"token": token, "name": rows[0]["full_name"] or rows[0]["username"]})


# # ---------- Forgot password (OTP) ----------
# @app.route("/api/forgot-password", methods=["POST"])
# def forgot_password():
#     ident = ((request.json or {}).get("identifier") or "").strip()
#     if not ident:
#         return jsonify({"error": "Enter your username or email"}), 400

#     rows = fetch("SELECT admin_id, email FROM admins WHERE username=%s OR email=%s", (ident, ident))
#     if rows and rows[0]["email"]:
#         admin = rows[0]
#         otp = f"{secrets.randbelow(1000000):06d}"
#         run("DELETE FROM password_resets WHERE admin_id=%s", (admin["admin_id"],))
#         run(
#             "INSERT INTO password_resets (admin_id, otp_hash, expires_at) VALUES (%s,%s,%s)",
#             (admin["admin_id"], generate_password_hash(otp), datetime.now() + timedelta(minutes=OTP_MINUTES)),
#         )
#         try:
#             send_otp_email(admin["email"], otp)
#         except Exception as e:
#             print("Could not send the OTP email:", e)

#     # Same reply whether or not the account exists, so nobody can test usernames
#     return jsonify({"message": "If this account exists and has an email, an OTP has been sent."})


# @app.route("/api/reset-password", methods=["POST"])
# def reset_password():
#     d = request.json or {}
#     ident = (d.get("identifier") or "").strip()
#     otp = (d.get("otp") or "").strip()
#     new_password = d.get("new_password") or ""

#     if len(new_password) < 6:
#         return jsonify({"error": "Password must be at least 6 characters"}), 400

#     rows = fetch("SELECT admin_id FROM admins WHERE username=%s OR email=%s", (ident, ident))
#     if not rows:
#         return bad_otp()
#     admin_id = rows[0]["admin_id"]

#     resets = fetch("SELECT * FROM password_resets WHERE admin_id=%s", (admin_id,))
#     if not resets:
#         return bad_otp()
#     r = resets[0]

#     if r["expires_at"] < datetime.now() or r["attempts"] >= MAX_OTP_ATTEMPTS:
#         run("DELETE FROM password_resets WHERE admin_id=%s", (admin_id,))
#         return bad_otp()

#     if not check_password_hash(r["otp_hash"], otp):
#         run("UPDATE password_resets SET attempts = attempts + 1 WHERE reset_id=%s", (r["reset_id"],))
#         return bad_otp()

#     run("UPDATE admins SET password_hash=%s WHERE admin_id=%s", (generate_password_hash(new_password), admin_id))
#     run("DELETE FROM password_resets WHERE admin_id=%s", (admin_id,))
#     return jsonify({"message": "Password changed. You can sign in now."})


# # ---------- Admins ----------
# @app.route("/api/admins", methods=["GET"])
# def get_admins():
#     # The password column is never sent in full, only the start of the hash
#     rows = fetch(
#         """SELECT admin_id, username, full_name, email, created_at,
#                   CONCAT(LEFT(password_hash, 22), '...') AS password_hash
#            FROM admins ORDER BY admin_id"""
#     )
#     return jsonify(rows)


# @app.route("/api/admins", methods=["POST"])
# def add_admin():
#     d = request.json
#     username = (d.get("username") or "").strip()
#     password = d.get("password") or ""
#     if not username or not password:
#         return jsonify({"error": "Username and password are required"}), 400
#     try:
#         run(
#             "INSERT INTO admins (username, password_hash, full_name, email) VALUES (%s,%s,%s,%s)",
#             (username, generate_password_hash(password), clean((d.get("full_name") or "").strip()),
#              clean((d.get("email") or "").strip())),
#         )
#     except mysql.connector.Error:
#         return jsonify({"error": "This username or email already exists"}), 400
#     return jsonify({"message": "Admin added"}), 201


# @app.route("/api/admins/<int:admin_id>", methods=["DELETE"])
# def delete_admin(admin_id):
#     if admin_id == g.admin_id:
#         return jsonify({"error": "You cannot delete the account you are logged in with"}), 400
#     try:
#         run("DELETE FROM admins WHERE admin_id=%s", (admin_id,))
#     except mysql.connector.Error:
#         return jsonify({"error": "This admin has issued books, so the account cannot be deleted"}), 400
#     return jsonify({"message": "Admin deleted"})


# # ---------- Categories ----------
# @app.route("/api/categories", methods=["GET"])
# def categories():
#     rows = fetch(
#         """SELECT c.category_id, c.name, COUNT(b.book_id) AS books
#            FROM categories c LEFT JOIN books b ON b.category_id = c.category_id
#            GROUP BY c.category_id, c.name
#            ORDER BY c.name"""
#     )
#     return jsonify(rows)


# @app.route("/api/categories", methods=["POST"])
# def add_category():
#     name = ((request.json or {}).get("name") or "").strip()
#     if not name:
#         return jsonify({"error": "Category name is required"}), 400
#     try:
#         run("INSERT INTO categories (name) VALUES (%s)", (name,))
#     except mysql.connector.Error:
#         return jsonify({"error": "This category already exists"}), 400
#     return jsonify({"message": "Category added"}), 201


# @app.route("/api/categories/<int:category_id>", methods=["DELETE"])
# def delete_category(category_id):
#     try:
#         run("DELETE FROM categories WHERE category_id=%s", (category_id,))
#     except mysql.connector.Error:
#         return jsonify({"error": "Books are using this category, so it cannot be deleted"}), 400
#     return jsonify({"message": "Category deleted"})


# # ---------- Books ----------
# @app.route("/api/books", methods=["GET"])
# def get_books():
#     s = "%" + request.args.get("search", "") + "%"
#     rows = fetch(
#         """SELECT b.*, c.name AS category
#            FROM books b LEFT JOIN categories c ON c.category_id = b.category_id
#            WHERE b.title LIKE %s OR b.author LIKE %s OR c.name LIKE %s
#            ORDER BY b.title""",
#         (s, s, s),
#     )
#     return jsonify(rows)


# @app.route("/api/books", methods=["POST"])
# def add_book():
#     d = request.json
#     copies = int(d.get("copies", 1))
#     try:
#         category_id = get_or_create_category(d.get("category"))
#         run(
#             """INSERT INTO books (title, author, publisher, isbn, category_id,
#                publish_year, shelf_location, price, total_copies, copies_available)
#                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
#             (d["title"], d["author"], clean(d.get("publisher")), clean(d.get("isbn")),
#              category_id, clean(d.get("publish_year")),
#              clean(d.get("shelf_location")), clean(d.get("price")), copies, copies),
#         )
#     except mysql.connector.Error as e:
#         return jsonify({"error": str(e)}), 400
#     return jsonify({"message": "Book added"}), 201


# @app.route("/api/books/<int:book_id>", methods=["DELETE"])
# def delete_book(book_id):
#     try:
#         run("DELETE FROM books WHERE book_id=%s", (book_id,))
#     except mysql.connector.Error:
#         return jsonify({"error": "This book has issue records, so it cannot be deleted"}), 400
#     return jsonify({"message": "Book deleted"})


# # ---------- Members ----------
# @app.route("/api/members", methods=["GET"])
# def get_members():
#     return jsonify(fetch("SELECT * FROM members ORDER BY name"))


# @app.route("/api/members", methods=["POST"])
# def add_member():
#     d = request.json
#     try:
#         run(
#             """INSERT INTO members (name, email, phone, address, member_type, expiry_date)
#                VALUES (%s,%s,%s,%s,%s,%s)""",
#             (d["name"], clean(d.get("email")), clean(d.get("phone")), clean(d.get("address")),
#              d.get("member_type", "student"), clean(d.get("expiry_date"))),
#         )
#     except mysql.connector.Error as e:
#         return jsonify({"error": str(e)}), 400
#     return jsonify({"message": "Member added"}), 201


# @app.route("/api/members/<int:member_id>", methods=["DELETE"])
# def delete_member(member_id):
#     try:
#         run("DELETE FROM members WHERE member_id=%s", (member_id,))
#     except mysql.connector.Error:
#         return jsonify({"error": "This member has issue records, so they cannot be deleted"}), 400
#     return jsonify({"message": "Member deleted"})


# # ---------- Issue / Return ----------
# @app.route("/api/issues", methods=["GET"])
# def get_issues():
#     rows = fetch(
#         """SELECT i.*, b.title, m.name AS member_name
#            FROM issues i
#            JOIN books b ON b.book_id = i.book_id
#            JOIN members m ON m.member_id = i.member_id
#            ORDER BY i.issue_id DESC"""
#     )
#     return jsonify(rows)


# @app.route("/api/issue", methods=["POST"])
# def issue_book():
#     d = request.json
#     book_id, member_id = d["book_id"], d["member_id"]
#     days = int(d.get("days", 14))

#     db = get_db()
#     cur = db.cursor(dictionary=True)

#     cur.execute("SELECT status, expiry_date FROM members WHERE member_id=%s", (member_id,))
#     m = cur.fetchone()
#     if not m:
#         db.close()
#         return jsonify({"error": "Member not found"}), 404
#     if m["status"] == "blocked":
#         db.close()
#         return jsonify({"error": "This member is blocked"}), 400
#     if m["expiry_date"] and m["expiry_date"] < date.today():
#         db.close()
#         return jsonify({"error": "This member's membership has expired"}), 400

#     cur.execute("SELECT copies_available FROM books WHERE book_id=%s", (book_id,))
#     b = cur.fetchone()
#     if not b or b["copies_available"] < 1:
#         db.close()
#         return jsonify({"error": "This book is not available"}), 400

#     today = date.today()
#     cur.execute(
#         "INSERT INTO issues (book_id, member_id, issued_by, issue_date, due_date) VALUES (%s,%s,%s,%s,%s)",
#         (book_id, member_id, g.admin_id, today, today + timedelta(days=days)),
#     )
#     cur.execute("UPDATE books SET copies_available = copies_available - 1 WHERE book_id=%s", (book_id,))
#     db.commit()
#     db.close()
#     return jsonify({"message": "Book issued"}), 201


# @app.route("/api/return/<int:issue_id>", methods=["POST"])
# def return_book(issue_id):
#     db = get_db()
#     cur = db.cursor(dictionary=True)
#     cur.execute("SELECT * FROM issues WHERE issue_id=%s AND status='issued'", (issue_id,))
#     row = cur.fetchone()
#     if not row:
#         db.close()
#         return jsonify({"error": "No active issue found"}), 404

#     days_late = max(0, (date.today() - row["due_date"]).days)
#     fine = days_late * FINE_PER_DAY

#     cur.execute(
#         "UPDATE issues SET return_date=%s, status='returned', fine=%s WHERE issue_id=%s",
#         (date.today(), fine, issue_id),
#     )
#     cur.execute("UPDATE books SET copies_available = copies_available + 1 WHERE book_id=%s", (row["book_id"],))
#     db.commit()
#     db.close()
#     return jsonify({"message": "Book returned", "days_late": days_late, "fine": fine})


# # ---------- Dashboard ----------
# @app.route("/api/dashboard")
# def dashboard():
#     one = lambda sql: list(fetch(sql)[0].values())[0]
#     return jsonify({
#         "total_books": one("SELECT COUNT(*) FROM books"),
#         "total_copies": one("SELECT COALESCE(SUM(total_copies),0) FROM books"),
#         "total_members": one("SELECT COUNT(*) FROM members"),
#         "issued_now": one("SELECT COUNT(*) FROM issues WHERE status='issued'"),
#         "overdue": one("SELECT COUNT(*) FROM issues WHERE status='issued' AND due_date < CURDATE()"),
#     })

# FRONTEND_DIST = os.path.abspath(
#     os.path.join(os.path.dirname(__file__), "../frontend/dist")
# )

# @app.route("/", defaults={"path": ""})
# @app.route("/<path:path>")
# def serve_frontend(path):
#     if path and os.path.isfile(os.path.join(FRONTEND_DIST, path)):
#         return send_from_directory(FRONTEND_DIST, path)

#     return send_from_directory(FRONTEND_DIST, "index.html")
# if __name__ == "__main__":
#     app.run(debug=True)





















import secrets
import smtplib
from email.message import EmailMessage
from datetime import date, datetime, timedelta
from flask import Flask, request, jsonify, g
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
import mysql.connector
import os
from flask import send_from_directory
app = Flask(__name__)
CORS(app)

FINE_PER_DAY = 5  # rupees
SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY environment variable is not configured")
serializer = URLSafeTimedSerializer(SECRET_KEY)

# ----- OTP / email settings -----
SMTP_USER = os.environ.get("SMTP_USER", "")
SMTP_APP_PASSWORD = os.environ.get("SMTP_APP_PASSWORD", "")
OTP_MINUTES = 10         # how long an OTP stays valid
MAX_OTP_ATTEMPTS = 5     # wrong tries allowed per OTP

PUBLIC_PATHS = {"/api/login", "/api/forgot-password", "/api/reset-password"}


def get_db():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST"),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD"),
        database=os.environ.get("DB_NAME", "library_db"),
        port=int(os.environ.get("DB_PORT", "3306")),
        connection_timeout=15,
    )


def fetch(sql, params=()):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    db.close()
    return rows


def run(sql, params=()):
    db = get_db()
    cur = db.cursor()
    cur.execute(sql, params)
    db.commit()
    new_id = cur.lastrowid
    db.close()
    return new_id


def clean(v):
    """Turn an empty string into None so MySQL stores NULL."""
    return None if v in ("", None) else v


def get_or_create_category(name):
    """Return the category_id for a name, creating the category if it is new."""
    name = (name or "").strip()
    if not name:
        return None
    rows = fetch("SELECT category_id FROM categories WHERE name=%s", (name,))
    if rows:
        return rows[0]["category_id"]
    return run("INSERT INTO categories (name) VALUES (%s)", (name,))


def send_otp_email(to_email, otp):
    # Demo mode: if no email settings are filled in, print the OTP in this terminal
    if not SMTP_USER or not SMTP_APP_PASSWORD:
        print(f"[DEMO MODE] OTP for {to_email}: {otp}")
        return
    msg = EmailMessage()
    msg["Subject"] = "Library Management System - password reset code"
    msg["From"] = SMTP_USER
    msg["To"] = to_email
    msg.set_content(
        f"Your OTP is {otp}.\n"
        f"It is valid for {OTP_MINUTES} minutes.\n"
        "If you did not ask for this, you can ignore this email."
    )
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_APP_PASSWORD)
        server.send_message(msg)


def bad_otp():
    return jsonify({"error": "Invalid or expired OTP"}), 400


# ---------- Login ----------
@app.before_request
def require_login():
    # Allow the React frontend, its JS/CSS assets, and browser preflight requests.
    # Authentication is required only for protected API endpoints.
    if request.method == "OPTIONS":
        return

    if not request.path.startswith("/api/"):
        return

    if request.path in PUBLIC_PATHS:
        return

    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    try:
        g.admin_id = serializer.loads(token, max_age=8 * 3600)  # valid for 8 hours
    except (BadSignature, SignatureExpired):
        return jsonify({"error": "Please log in first"}), 401


@app.route("/api/login", methods=["POST"])
def login():
    d = request.json
    rows = fetch("SELECT * FROM admins WHERE username=%s", (d.get("username"),))
    if not rows or not check_password_hash(rows[0]["password_hash"], d.get("password", "")):
        return jsonify({"error": "Incorrect username or password"}), 401
    token = serializer.dumps(rows[0]["admin_id"])
    return jsonify({"token": token, "name": rows[0]["full_name"] or rows[0]["username"]})


# ---------- Forgot password (OTP) ----------
@app.route("/api/forgot-password", methods=["POST"])
def forgot_password():
    ident = ((request.json or {}).get("identifier") or "").strip()
    if not ident:
        return jsonify({"error": "Enter your username or email"}), 400

    rows = fetch("SELECT admin_id, email FROM admins WHERE username=%s OR email=%s", (ident, ident))
    if rows and rows[0]["email"]:
        admin = rows[0]
        otp = f"{secrets.randbelow(1000000):06d}"
        run("DELETE FROM password_resets WHERE admin_id=%s", (admin["admin_id"],))
        run(
            "INSERT INTO password_resets (admin_id, otp_hash, expires_at) VALUES (%s,%s,%s)",
            (admin["admin_id"], generate_password_hash(otp), datetime.now() + timedelta(minutes=OTP_MINUTES)),
        )
        try:
            send_otp_email(admin["email"], otp)
        except Exception as e:
            print("Could not send the OTP email:", e)

    # Same reply whether or not the account exists, so nobody can test usernames
    return jsonify({"message": "If this account exists and has an email, an OTP has been sent."})


@app.route("/api/reset-password", methods=["POST"])
def reset_password():
    d = request.json or {}
    ident = (d.get("identifier") or "").strip()
    otp = (d.get("otp") or "").strip()
    new_password = d.get("new_password") or ""

    if len(new_password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    rows = fetch("SELECT admin_id FROM admins WHERE username=%s OR email=%s", (ident, ident))
    if not rows:
        return bad_otp()
    admin_id = rows[0]["admin_id"]

    resets = fetch("SELECT * FROM password_resets WHERE admin_id=%s", (admin_id,))
    if not resets:
        return bad_otp()
    r = resets[0]

    if r["expires_at"] < datetime.now() or r["attempts"] >= MAX_OTP_ATTEMPTS:
        run("DELETE FROM password_resets WHERE admin_id=%s", (admin_id,))
        return bad_otp()

    if not check_password_hash(r["otp_hash"], otp):
        run("UPDATE password_resets SET attempts = attempts + 1 WHERE reset_id=%s", (r["reset_id"],))
        return bad_otp()

    run("UPDATE admins SET password_hash=%s WHERE admin_id=%s", (generate_password_hash(new_password), admin_id))
    run("DELETE FROM password_resets WHERE admin_id=%s", (admin_id,))
    return jsonify({"message": "Password changed. You can sign in now."})


# ---------- Admins ----------
@app.route("/api/admins", methods=["GET"])
def get_admins():
    # The password column is never sent in full, only the start of the hash
    rows = fetch(
        """SELECT admin_id, username, full_name, email, created_at,
                  CONCAT(LEFT(password_hash, 22), '...') AS password_hash
           FROM admins ORDER BY admin_id"""
    )
    return jsonify(rows)


@app.route("/api/admins", methods=["POST"])
def add_admin():
    d = request.json
    username = (d.get("username") or "").strip()
    password = d.get("password") or ""
    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400
    try:
        run(
            "INSERT INTO admins (username, password_hash, full_name, email) VALUES (%s,%s,%s,%s)",
            (username, generate_password_hash(password), clean((d.get("full_name") or "").strip()),
             clean((d.get("email") or "").strip())),
        )
    except mysql.connector.Error:
        return jsonify({"error": "This username or email already exists"}), 400
    return jsonify({"message": "Admin added"}), 201


@app.route("/api/admins/<int:admin_id>", methods=["DELETE"])
def delete_admin(admin_id):
    if admin_id == g.admin_id:
        return jsonify({"error": "You cannot delete the account you are logged in with"}), 400
    try:
        run("DELETE FROM admins WHERE admin_id=%s", (admin_id,))
    except mysql.connector.Error:
        return jsonify({"error": "This admin has issued books, so the account cannot be deleted"}), 400
    return jsonify({"message": "Admin deleted"})


# ---------- Categories ----------
@app.route("/api/categories", methods=["GET"])
def categories():
    rows = fetch(
        """SELECT c.category_id, c.name, COUNT(b.book_id) AS books
           FROM categories c LEFT JOIN books b ON b.category_id = c.category_id
           GROUP BY c.category_id, c.name
           ORDER BY c.name"""
    )
    return jsonify(rows)


@app.route("/api/categories", methods=["POST"])
def add_category():
    name = ((request.json or {}).get("name") or "").strip()
    if not name:
        return jsonify({"error": "Category name is required"}), 400
    try:
        run("INSERT INTO categories (name) VALUES (%s)", (name,))
    except mysql.connector.Error:
        return jsonify({"error": "This category already exists"}), 400
    return jsonify({"message": "Category added"}), 201


@app.route("/api/categories/<int:category_id>", methods=["DELETE"])
def delete_category(category_id):
    try:
        run("DELETE FROM categories WHERE category_id=%s", (category_id,))
    except mysql.connector.Error:
        return jsonify({"error": "Books are using this category, so it cannot be deleted"}), 400
    return jsonify({"message": "Category deleted"})


# ---------- Books ----------
@app.route("/api/books", methods=["GET"])
def get_books():
    s = "%" + request.args.get("search", "") + "%"
    rows = fetch(
        """SELECT b.*, c.name AS category
           FROM books b LEFT JOIN categories c ON c.category_id = b.category_id
           WHERE b.title LIKE %s OR b.author LIKE %s OR c.name LIKE %s
           ORDER BY b.title""",
        (s, s, s),
    )
    return jsonify(rows)


@app.route("/api/books", methods=["POST"])
def add_book():
    d = request.json
    copies = int(d.get("copies", 1))
    try:
        category_id = get_or_create_category(d.get("category"))
        run(
            """INSERT INTO books (title, author, publisher, isbn, category_id,
               publish_year, shelf_location, price, total_copies, copies_available)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (d["title"], d["author"], clean(d.get("publisher")), clean(d.get("isbn")),
             category_id, clean(d.get("publish_year")),
             clean(d.get("shelf_location")), clean(d.get("price")), copies, copies),
        )
    except mysql.connector.Error as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"message": "Book added"}), 201


@app.route("/api/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    try:
        run("DELETE FROM books WHERE book_id=%s", (book_id,))
    except mysql.connector.Error:
        return jsonify({"error": "This book has issue records, so it cannot be deleted"}), 400
    return jsonify({"message": "Book deleted"})


# ---------- Members ----------
@app.route("/api/members", methods=["GET"])
def get_members():
    return jsonify(fetch("SELECT * FROM members ORDER BY name"))


@app.route("/api/members", methods=["POST"])
def add_member():
    d = request.json
    try:
        run(
            """INSERT INTO members (name, email, phone, address, member_type, expiry_date)
               VALUES (%s,%s,%s,%s,%s,%s)""",
            (d["name"], clean(d.get("email")), clean(d.get("phone")), clean(d.get("address")),
             d.get("member_type", "student"), clean(d.get("expiry_date"))),
        )
    except mysql.connector.Error as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"message": "Member added"}), 201


@app.route("/api/members/<int:member_id>", methods=["DELETE"])
def delete_member(member_id):
    try:
        run("DELETE FROM members WHERE member_id=%s", (member_id,))
    except mysql.connector.Error:
        return jsonify({"error": "This member has issue records, so they cannot be deleted"}), 400
    return jsonify({"message": "Member deleted"})


# ---------- Issue / Return ----------
@app.route("/api/issues", methods=["GET"])
def get_issues():
    rows = fetch(
        """SELECT i.*, b.title, m.name AS member_name
           FROM issues i
           JOIN books b ON b.book_id = i.book_id
           JOIN members m ON m.member_id = i.member_id
           ORDER BY i.issue_id DESC"""
    )
    return jsonify(rows)


@app.route("/api/issue", methods=["POST"])
def issue_book():
    d = request.json
    book_id, member_id = d["book_id"], d["member_id"]
    days = int(d.get("days", 14))

    db = get_db()
    cur = db.cursor(dictionary=True)

    cur.execute("SELECT status, expiry_date FROM members WHERE member_id=%s", (member_id,))
    m = cur.fetchone()
    if not m:
        db.close()
        return jsonify({"error": "Member not found"}), 404
    if m["status"] == "blocked":
        db.close()
        return jsonify({"error": "This member is blocked"}), 400
    if m["expiry_date"] and m["expiry_date"] < date.today():
        db.close()
        return jsonify({"error": "This member's membership has expired"}), 400

    cur.execute("SELECT copies_available FROM books WHERE book_id=%s", (book_id,))
    b = cur.fetchone()
    if not b or b["copies_available"] < 1:
        db.close()
        return jsonify({"error": "This book is not available"}), 400

    today = date.today()
    cur.execute(
        "INSERT INTO issues (book_id, member_id, issued_by, issue_date, due_date) VALUES (%s,%s,%s,%s,%s)",
        (book_id, member_id, g.admin_id, today, today + timedelta(days=days)),
    )
    cur.execute("UPDATE books SET copies_available = copies_available - 1 WHERE book_id=%s", (book_id,))
    db.commit()
    db.close()
    return jsonify({"message": "Book issued"}), 201


@app.route("/api/return/<int:issue_id>", methods=["POST"])
def return_book(issue_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM issues WHERE issue_id=%s AND status='issued'", (issue_id,))
    row = cur.fetchone()
    if not row:
        db.close()
        return jsonify({"error": "No active issue found"}), 404

    days_late = max(0, (date.today() - row["due_date"]).days)
    fine = days_late * FINE_PER_DAY

    cur.execute(
        "UPDATE issues SET return_date=%s, status='returned', fine=%s WHERE issue_id=%s",
        (date.today(), fine, issue_id),
    )
    cur.execute("UPDATE books SET copies_available = copies_available + 1 WHERE book_id=%s", (row["book_id"],))
    db.commit()
    db.close()
    return jsonify({"message": "Book returned", "days_late": days_late, "fine": fine})


# ---------- Dashboard ----------
@app.route("/api/dashboard")
def dashboard():
    one = lambda sql: list(fetch(sql)[0].values())[0]
    return jsonify({
        "total_books": one("SELECT COUNT(*) FROM books"),
        "total_copies": one("SELECT COALESCE(SUM(total_copies),0) FROM books"),
        "total_members": one("SELECT COUNT(*) FROM members"),
        "issued_now": one("SELECT COUNT(*) FROM issues WHERE status='issued'"),
        "overdue": one("SELECT COUNT(*) FROM issues WHERE status='issued' AND due_date < CURDATE()"),
    })

FRONTEND_DIST = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../frontend/dist")
)

@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    if path and os.path.isfile(os.path.join(FRONTEND_DIST, path)):
        return send_from_directory(FRONTEND_DIST, path)

    return send_from_directory(FRONTEND_DIST, "index.html")
if __name__ == "__main__":
    # Local development only. Render runs this app with Gunicorn.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=False)