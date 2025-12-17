"""
Generate sample activity logs to populate the Activity Log view
Run this if your activity log is empty: python create_sample_logs.py
"""

from datetime import datetime, timedelta
import random
from database import SessionLocal
from models import ActivityLog, User, RFP

def create_sample_logs():
    """Create sample activity logs in database"""
    print("\n" + "="*70)
    print("📝 CREATING SAMPLE ACTIVITY LOGS")
    print("="*70 + "\n")
    
    db = SessionLocal()
    
    try:
        # Get admin user
        admin = db.query(User).filter_by(username="admin").first()
        if not admin:
            print("❌ Admin user not found!")
            print("   Run: python database.py to create admin user first")
            db.close()
            return
        
        print(f"✅ Found admin user: {admin.username} (ID: {admin.id})")
        
        # Get RFPs
        rfps = db.query(RFP).filter(RFP.is_deleted == False).all()
        if not rfps:
            print("⚠️  No RFPs found in database")
            print("   Upload some RFPs first, then run this script")
            db.close()
            return
        
        print(f"✅ Found {len(rfps)} RFPs in database")
        
        # Activity templates
        activities = [
            ("UPLOAD", "User uploaded RFP document"),
            ("WORKFLOW_STARTED", "AI workflow initiated for RFP analysis"),
            ("APPROVE", "User approved RFP for processing"),
            ("REJECT", "User rejected RFP submission"),
            ("VIEW", "User viewed RFP details"),
            ("UPDATE", "RFP status updated"),
            ("DELETE", "User deleted RFP"),
            ("RESTORE", "User restored RFP from recycle bin"),
        ]
        
        created = 0
        
        # Create 3-5 logs for each RFP
        for rfp in rfps[:20]:  # Limit to first 20 RFPs to avoid too many logs
            num_logs = random.randint(3, 5)
            
            for i in range(num_logs):
                action_type, desc_template = random.choice(activities)
                
                # Create timestamp (random time in last 30 days)
                days_ago = random.randint(0, 30)
                hours_ago = random.randint(0, 23)
                timestamp = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)
                
                # Create description
                if rfp.title:
                    description = f"{desc_template}: {rfp.title}"
                else:
                    description = f"{desc_template} for RFP #{rfp.id}"
                
                # Create log entry
                log = ActivityLog(
                    action_type=action_type,
                    description=description,
                    rfp_id=rfp.id,
                    user_id=admin.id,
                    timestamp=timestamp,
                    ip_address=f"192.168.1.{random.randint(1, 255)}",
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    event_data={
                        "sample": True,
                        "rfp_title": rfp.title,
                        "client": rfp.client_name
                    }
                )
                
                db.add(log)
                created += 1
                
                # Commit in batches
                if created % 20 == 0:
                    db.commit()
                    print(f"✅ Created {created} logs...")
        
        db.commit()
        print(f"\n🎉 Successfully created {created} sample activity logs!")
        print("✨ Your Activity Log view is now populated!")
        print("\n💡 To view logs:")
        print("   1. Go to http://localhost:3000")
        print("   2. Click 'Activity Log' button")
        print("   3. You should see all the logs!\n")
        
    except Exception as e:
        print(f"❌ Error creating logs: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🚀 ASIAN PAINTS RFP SYSTEM - Activity Log Generator")
    print("="*70)
    
    confirm = input("\nGenerate sample activity logs? (yes/no): ").lower()
    
    if confirm == "yes":
        create_sample_logs()
    else:
        print("❌ Cancelled.")
    
    print("\n" + "="*70 + "\n")