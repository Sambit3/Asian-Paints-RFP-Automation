"""
Sample Data Generator for Analytics Dashboard Testing
Run this to populate your database with realistic test data

Usage: python generate_sample_data.py
"""

from datetime import datetime, timedelta
import random
from database import SessionLocal
from models import RFP, User

def generate_sample_rfps(num_rfps=100):
    """Generate sample RFPs for testing analytics"""
    
    db = SessionLocal()
    
    # Get admin user
    admin = db.query(User).filter_by(username="admin").first()
    if not admin:
        print("❌ Admin user not found. Please create it first.")
        return
    
    # Sample data
    clients = [
        "Tata Steel", "Reliance Industries", "Larsen & Toubro",
        "Adani Group", "JSW Group", "Ultratech Cement",
        "Hindalco Industries", "Vedanta Limited", "BHEL",
        "NTPC Limited", "Power Grid Corporation", "GAIL India"
    ]
    
    statuses = ["New", "Awaiting Sales Approval", "In Analysis", "Completed", "Rejected"]
    
    project_types = [
        "Power Plant Construction", "Industrial Wiring", 
        "Commercial Building", "Infrastructure Development",
        "Residential Complex", "Manufacturing Unit"
    ]
    
    print(f"🎯 Generating {num_rfps} sample RFPs...")
    
    # Generate RFPs over the last 90 days
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=90)
    
    created_count = 0
    
    for i in range(num_rfps):
        # Random date within the last 90 days
        random_days = random.randint(0, 90)
        uploaded_at = end_date - timedelta(days=random_days)
        
        # Some RFPs are processed faster than others
        processing_hours = random.randint(2, 72)
        
        # Bias towards more recent RFPs being pending
        if random_days < 7:
            status = random.choices(
                statuses, 
                weights=[0.2, 0.4, 0.2, 0.1, 0.1]  # More pending for recent
            )[0]
        else:
            status = random.choices(
                statuses, 
                weights=[0.05, 0.1, 0.15, 0.5, 0.2]  # More completed for older
            )[0]
        
        # Set approval time based on status
        approved_at = None
        if status in ["Completed", "Rejected"]:
            approved_at = uploaded_at + timedelta(hours=processing_hours)
        
        # Set rejection data
        rejected_at = None
        rejected_by = None
        rejection_reason = None
        if status == "Rejected":
            rejected_at = approved_at
            rejected_by = admin.id
            rejection_reason = random.choice([
                "Budget constraints",
                "Timeline not feasible",
                "Specification mismatch",
                "Insufficient capacity"
            ])
        
        rfp = RFP(
            title=f"RFP_{i+1}_{random.choice(project_types).replace(' ', '_')}",
            file_path=f"./rfp_files/rfp_{i+1}.pdf",
            client_name=random.choice(clients),
            submission_deadline=uploaded_at + timedelta(days=random.randint(30, 90)),
            status=status,
            uploaded_by=admin.id,
            uploaded_at=uploaded_at,
            approved_by=admin.id if status == "Completed" else None,
            approved_at=approved_at,
            rejected_by=rejected_by,
            rejected_at=rejected_at,
            rejection_reason=rejection_reason,
            is_deleted=False
        )
        
        db.add(rfp)
        created_count += 1
        
        # Commit in batches
        if created_count % 20 == 0:
            db.commit()
            print(f"✅ Created {created_count} RFPs...")
    
    db.commit()
    db.close()
    
    print(f"🎉 Successfully created {created_count} sample RFPs!")
    print("\n📊 Data Distribution:")
    print(f"   Clients: {len(clients)}")
    print(f"   Date Range: {start_date.date()} to {end_date.date()}")
    print(f"   Statuses: New, Pending, In Analysis, Completed, Rejected")
    print("\n✨ Your analytics dashboard is ready to test!\n")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 ASIAN PAINTS RFP SYSTEM - Sample Data Generator")
    print("="*60 + "\n")
    
    choice = input("How many sample RFPs to generate? (default: 100): ").strip()
    num = int(choice) if choice.isdigit() else 100
    
    confirm = input(f"\n⚠️  This will create {num} RFPs in your database. Continue? (yes/no): ").lower()
    
    if confirm == "yes":
        generate_sample_rfps(num)
    else:
        print("❌ Cancelled. No data was generated.")
    
    print("\n" + "="*60 + "\n")