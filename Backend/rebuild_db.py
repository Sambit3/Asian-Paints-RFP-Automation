"""
Database Schema Rebuilder
Fixes: sqlite3.OperationalError: no such column: rfps.priority
Run this: python rebuild_db.py
"""

import os
from database import engine, SessionLocal
from models import Base, create_default_admin

print("\n" + "="*70)
print("🔧 DATABASE SCHEMA REBUILD TOOL")
print("="*70 + "\n")

# Backup existing database
if os.path.exists("rfp_system.db"):
    backup_name = "rfp_system_backup.db"
    if os.path.exists(backup_name):
        os.remove(backup_name)
    os.rename("rfp_system.db", backup_name)
    print(f"✅ Backed up old database to: {backup_name}")
else:
    print("ℹ️  No existing database found")

# Drop all tables and recreate
print("\n🔨 Dropping old tables...")
Base.metadata.drop_all(bind=engine)

print("🔨 Creating new tables with updated schema...")
Base.metadata.create_all(bind=engine)

print("\n✅ Database schema rebuilt successfully!")
print("   New columns added:")
print("   - rfps.priority")
print("   - rfps.win_probability")
print("   - rfps.estimated_value")
print("   - rfps.current_stage")
print("   - rfps.stage_progress")

# Create admin user
print("\n👤 Creating admin user...")
db = SessionLocal()
create_default_admin(db)
db.close()

print("\n" + "="*70)
print("✅ DATABASE READY!")
print("="*70)
print("\nNext steps:")
print("  1. python generate_sample_data.py  (to add sample RFPs)")
print("  2. python create_sample_logs.py    (to add activity logs)")
print("  3. python main.py                  (to start backend)")
print("\n" + "="*70 + "\n")