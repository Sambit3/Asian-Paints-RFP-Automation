# backend/check_admin.py
from database import get_db, create_db_and_tables
from models import User
from passlib.context import CryptContext
import os

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def main():
    create_db_and_tables()
    db = next(get_db())
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        print("No admin user found.")
        return
    print("Admin found:")
    print(" id:", admin.id)
    print(" username:", admin.username)
    print(" full_name:", admin.full_name)
    print(" role:", admin.role)
    print(" password_hash:", admin.password_hash)
    pw = input("Enter password to verify (type it exactly): ")
    try:
        ok = pwd_context.verify(pw if len(pw.encode('utf-8')) <= 72 else pw[:72], admin.password_hash)
    except Exception as e:
        print("Verify error:", e)
        ok = False
    print("Password correct?", ok)

if __name__ == "__main__":
    main()
