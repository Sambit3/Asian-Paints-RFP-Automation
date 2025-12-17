# backend/create_admin.py
"""
Create an admin user in the users table.
Prompts for username/email/full_name/password and inserts a bcrypt-hashed password.
Safe for local/dev use.
"""

from getpass import getpass
from datetime import datetime
from passlib.context import CryptContext
from database import create_db_and_tables, get_db
from models import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(plain: str) -> str:
    b = plain.encode("utf-8")
    if len(b) > 72:
        # bcrypt truncates; warn and truncate to 72 bytes
        print("⚠️ Password longer than 72 bytes — truncating for bcrypt hashing.")
        plain = b[:72].decode("utf-8", errors="ignore")
    return pwd_context.hash(plain)

def main():
    create_db_and_tables()
    db = next(get_db())

    print("Create admin user (existing admin with same username will be overwritten).")
    username = input("Username [admin]: ").strip() or "admin"
    email = input("Email [admin@example.com]: ").strip() or "admin@example.com"
    full_name = input("Full name [Administrator]: ").strip() or "Administrator"

    # prompt password twice
    while True:
        pw1 = getpass("Password: ")
        pw2 = getpass("Confirm password: ")
        if pw1 != pw2:
            print("Passwords do not match. Try again.")
            continue
        if len(pw1.strip()) == 0:
            print("Password cannot be empty. Try again.")
            continue
        break

    hashed = hash_password(pw1)

    # Remove existing admin with same username (optional)
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        print(f"User '{username}' already exists — it will be updated with new password and details.")
        existing.email = email
        existing.full_name = full_name
        existing.password_hash = hashed
        existing.role = "admin"
        existing.is_active = True
        db.add(existing)
        db.commit()
        print(f"✅ Admin updated: id={existing.id} username={existing.username}")
        ok = pwd_context.verify(pw1 if len(pw1.encode('utf-8')) <= 72 else pw1[:72], existing.password_hash)
        print("Password verification:", ok)
        return

    # create new user row
    new_user = User(
        username=username,
        email=email,
        password_hash=hashed,
        full_name=full_name,
        role="admin",
        is_active=True,
        created_at=datetime.utcnow(),
        last_login=None
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    print(f"✅ Admin created: id={new_user.id} username={new_user.username}")
    ok = pwd_context.verify(pw1 if len(pw1.encode('utf-8')) <= 72 else pw1[:72], new_user.password_hash)
    print("Password verification:", ok)

if __name__ == "__main__":
    main()
