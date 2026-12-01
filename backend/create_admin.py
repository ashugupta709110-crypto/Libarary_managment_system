from getpass import getpass
from werkzeug.security import generate_password_hash
from app import get_db

username = input("Username: ")
full_name = input("Full name: ")
email = input("Email (used for password reset OTP): ")
password = getpass("Password (hidden while typing): ")

db = get_db()
cur = db.cursor()
cur.execute(
    "INSERT INTO admins (username, password_hash, full_name, email) VALUES (%s,%s,%s,%s)",
    (username, generate_password_hash(password), full_name, email or None),
)
db.commit()
db.close()
print("Admin created!")