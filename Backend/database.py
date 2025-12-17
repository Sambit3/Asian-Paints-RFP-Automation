"""
Database Connection and Setup Module
This module handles SQLite database configuration, connection management,
and table creation for the RFP processing application with activity tracking.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import os

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

# Database URL from environment or default
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./rfp_system.db")

# ============================================================================
# ENGINE CREATION
# ============================================================================

# Create the SQLAlchemy engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    
    # SQLite specific setting: allows multiple threads to use the same connection
    connect_args={"check_same_thread": False} if "sqlite" in SQLALCHEMY_DATABASE_URL else {},
    
    # Echo SQL statements to console (useful for debugging)
    echo=True
)

# ============================================================================
# SESSION FACTORY AND BASE
# ============================================================================

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for models
Base = declarative_base()

# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================

def create_db_and_tables():
    """
    Create all database tables defined in our models.
    """
    print("Creating database tables...")
    
    # Import models to ensure they're registered with Base
    from models import User, RFP, ActivityLog, RFP_AIAnalysis, Comment, RejectionDetail, AnalyticsSnapshot, BottleneckLog, PricingHistory, RFPAssignedTeam
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("Database tables created successfully!")

# ============================================================================
# DATABASE SESSION DEPENDENCY
# ============================================================================

def get_db():
    """
    Database session dependency for FastAPI.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ============================================================================
# UTILITY FUNCTIONS (KEEP ALL EXISTING)
# ============================================================================

def reset_database():
    """
    Drop all tables and recreate them.
    
    ⚠️ WARNING: This will DELETE ALL DATA in the database!
    Use only for development/testing purposes.
    """
    print("⚠️  WARNING: Dropping all tables...")
    
    # Import models
    from models import Base
    
    # Drop all existing tables
    Base.metadata.drop_all(bind=engine)
    
    print("Tables dropped. Recreating...")
    
    # Recreate all tables (empty)
    Base.metadata.create_all(bind=engine)
    
    print("✅ Database reset complete!")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    """
    When this file is run directly (not imported), 
    create the database tables.
    """
    print("=" * 60)
    print("RFP System Database Setup")
    print("=" * 60)
    
    create_db_and_tables()
    
    print("\n✅ Setup complete! Database ready to use.")
    print(f"📁 Database file: {SQLALCHEMY_DATABASE_URL}")
    print("=" * 60)