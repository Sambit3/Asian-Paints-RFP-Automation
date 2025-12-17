# backend/reset_admin_password.py
import getpass
from pathlib import Path
from datetime import datetime
from passlib.context import CryptContext
from database import create_db_and_tables, get_db
from models import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(plain: str) -> str:
    # bcrypt truncates at 72 bytes; we will truncate safely at 72 bytes of utf-8
    b = plain.encode("utf-8")
    if len(b) > 72:
        print("⚠️ Password longer than 72 bytes — it will be truncated for bcrypt hashing.")
        plain = b[:72].decode("utf-8", errors="ignore")
    return pwd_context.hash(plain)

def main():
    # Ensure DB and tables exist
    create_db_and_tables()

    db = next(get_db())
    admin = db.query(User).filter(User.username == "admin").first()
    if not admin:
        print("No admin user found in the DB. Create one first (or run your create_admin script).")
        return

    print(f"Resetting password for user: {admin.username} (id={admin.id})")
    # Prompt twice
    pw1 = getpass.getpass("Enter new password for admin: ")
    pw2 = getpass.getpass("Confirm new password: ")
    if pw1 != pw2:
        print("Passwords do not match. Aborting.")
        return
    if len(pw1.strip()) == 0:
        print("Password empty. Aborting.")
        return

    new_hash = hash_password(pw1)
    admin.password_hash = new_hash
    admin.last_login = datetime.utcnow()  # optional
    db.add(admin)
    db.commit()
    print("✅ Admin password updated successfully.")

    # Quick verify
    ok = pwd_context.verify(pw1 if len(pw1.encode("utf-8")) <= 72 else pw1[:72], admin.password_hash)
    print("Password verification after update:", ok)

if __name__ == "__main__":
    main()
