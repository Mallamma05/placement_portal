from database import get_db

try:
    db = get_db()
    print("MySQL Connected Successfully!")
    db.close()

except Exception as e:
    print("Connection Error:", e)