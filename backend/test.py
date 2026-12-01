from app import get_db

db = get_db()
print("MySQL connection OK")
db.close()