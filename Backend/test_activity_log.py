"""
Generate test activity logs to populate the Activity Log view
Run this if your activity log is empty
"""

from datetime import datetime, timedelta
import random
from database import SessionLocal
from models import ActivityLog, User, RFP

def generate_test_activity_logs():
    """Generate sample activity logs for testing"""
    
    db = SessionLocal()
    
    # Get admin user
    admin = db.query(User).filter_by(username="admin").first()
    if not admin:
        print("❌ Admin user not found. Please create it first.")
        return
    
    # Get some RFPs
    rfps = db.query(RFP).filter(RFP.is_deleted == False).limit(20).all()
    if not rfps:
        print("❌ No RFPs found. Please upload some RFPs first.")
        return
    
    print(f"🎯 Generating activity logs for {len(rfps)} RFPs...")
    
    # Activity types and descriptions
    activities = [
        ('UPLOAD', 'User uploaded RFP: {}', {}),
        ('WORKFLOW_STARTED', 'AI workflow initiated for RFP: {}', {'ai_status': 'started'}),
        ('APPROVE', 'User approved RFP: {}', {'decision': 'approved', 'confidence': 'high'}),
        ('REJECT', 'User rejected RFP: {}', {'reason': 'Budget constraints', 'decision': 'rejected'}),
        ('VIEW', 'User viewed RFP details: {}', {'view_duration': '2m 30s'}),
        ('UPDATE', 'RFP status updated: {}', {'old_status': 'New', 'new_status': 'In Analysis'}),
    ]
    
    created_count = 0
    
    # Generate logs for each RFP
    for rfp in rfps:
        # Generate 2-5 activities per RFP
        num_activities = random.randint(2, 5)
        
        for i in range(num_activities):
            action_type, desc_template, metadata = random.choice(activities)
            
            # Calculate timestamp (within last 30 days)
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            timestamp = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)
            
            log_entry = ActivityLog(
                action_type=action_type,
                description=desc_template.format(rfp.title or f"RFP #{rfp.id}"),
                rfp_id=rfp.id,
                user_id=admin.id,
                timestamp=timestamp,
                ip_address=f"192.168.1.{random.randint(1, 255)}",
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                event_data=metadata
            )
            
            db.add(log_entry)
            created_count += 1
            
            # Commit in batches
            if created_count % 20 == 0:
                db.commit()
                print(f"✅ Created {created_count} activity logs...")
    
    db.commit()
    db.close()
    
    print(f"🎉 Successfully created {created_count} activity logs!")
    print("\n✨ Your Activity Log view is now populated!\n")
    print("🌐 Navigate to Activity Log in your app to see the data.\n")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 ASIAN PAINTS RFP SYSTEM - Activity Log Generator")
    print("="*60 + "\n")
    
    confirm = input("Generate test activity logs? (yes/no): ").lower()
    
    if confirm == "yes":
        generate_test_activity_logs()
    else:
        print("❌ Cancelled.")
    
    print("\n" + "="*60 + "\n")