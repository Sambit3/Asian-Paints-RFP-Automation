"""
Database Models for RFP Processing Application with Activity Tracking
Enhanced with Rejection Details for comprehensive audit trail
Updated with AI Analysis Models AND JWT authentication support
"""

from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey, Text, Boolean, Enum, Index, Float
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import enum

Base = declarative_base()

# ============================================================================
# ENUMS
# ============================================================================

class RejectionReasonEnum(str, enum.Enum):
    TECHNICAL_MISMATCH = "technical_mismatch"
    PRICING_OUT_OF_RANGE = "pricing_out_of_range"
    TIMELINE_CONFLICT = "timeline_conflict"
    CAPACITY_UNAVAILABLE = "capacity_unavailable"
    QUALITY_CONCERNS = "quality_concerns"
    OTHER = "other"


class PriorityEnum(str, enum.Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class StageEnum(str, enum.Enum):
    AI_SUMMARY = "AI_Summary"
    TECHNICAL_ANALYSIS = "Technical_Analysis"
    PRICING_ANALYSIS = "Pricing_Analysis"
    COMPLIANCE_CHECK = "Compliance_Check"
    REVIEW = "Review"
    SUBMISSION = "Submission"
    COMPLETED = "Completed"


# ============================================================================
# USER MODEL (UPDATED FOR JWT AUTHENTICATION)
# ============================================================================

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(String, nullable=False, default="User")
    department = Column(String, nullable=True)
    designation = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    uploaded_rfps = relationship("RFP", back_populates="uploaded_by_user", foreign_keys="RFP.uploaded_by")
    activities = relationship("ActivityLog", back_populates="user")
    rejection_details = relationship("RejectionDetail", back_populates="rejected_by_user")
    assigned_rfps = relationship("RFP", secondary="rfp_assigned_team", back_populates="assigned_team")
    comments = relationship("Comment", back_populates="user")
    
    # NEW FOR JWT: Convert user to dictionary (excludes sensitive data)
    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "role": self.role,
            "department": self.department,
            "designation": self.designation,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None
        }
    
    # NEW FOR JWT: Password verification placeholder (actual implementation in auth.py)
    def verify_password(self, plain_password: str) -> bool:
        """Verify password - actual implementation in auth.py"""
        return True
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"


# ============================================================================
# RFP ASSIGNED TEAM ASSOCIATION TABLE
# ============================================================================

class RFPAssignedTeam(Base):
    __tablename__ = "rfp_assigned_team"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)  # Added id for better relationship management
    rfp_id = Column(Integer, ForeignKey("rfps.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    assigned_at = Column(DateTime, default=datetime.utcnow)
    role = Column(String, default="Team Member")
    
    __table_args__ = (
        Index('idx_rfp_user', 'rfp_id', 'user_id'),
    )


# ============================================================================
# RFP AI ANALYSIS MODEL
# ============================================================================

class RFP_AIAnalysis(Base):
    """AI Analysis results for RFP - NEW for Priority 2,3,4"""
    __tablename__ = "rfp_ai_analysis"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    rfp_id = Column(Integer, ForeignKey("rfps.id"), nullable=False, unique=True, index=True)
    
    # AI-Generated Content
    executive_summary = Column(Text, nullable=True)
    technical_analysis = Column(JSON, nullable=True)  # {requirements: [], risks: [], capabilities_match: int}
    pricing_analysis = Column(JSON, nullable=True)    # {breakdown: [], total_estimated: float, competitors: []}
    compliance_check = Column(JSON, nullable=True)    # {standards: [], gaps: [], recommendations: []}
    win_probability_analysis = Column(JSON, nullable=True)  # {score: float, factors: [], strategy: str}
    
    # Extracted Data from PDF
    extracted_text = Column(Text, nullable=True)
    extracted_requirements = Column(JSON, nullable=True)
    extracted_deadlines = Column(JSON, nullable=True)
    extracted_budget_range = Column(JSON, nullable=True)  # {min: float, max: float, currency: str}
    extracted_contact_info = Column(JSON, nullable=True)
    
    # Metadata
    ai_model_used = Column(String, nullable=True)
    analysis_time = Column(Float, nullable=True)  # seconds
    confidence_score = Column(Float, nullable=True)
    generated_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    rfp = relationship("RFP", back_populates="ai_analysis")
    
    __table_args__ = (
        Index('idx_ai_analysis_rfp', 'rfp_id'),
        Index('idx_ai_analysis_created', 'generated_at'),
    )
    
    def __repr__(self):
        return f"<RFP_AIAnalysis(id={self.id}, rfp_id={self.rfp_id}, confidence={self.confidence_score})>"


# ============================================================================
# RFP MODEL (ENHANCED WITH AI)
# ============================================================================

class RFP(Base):
    __tablename__ = "rfps"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String, nullable=True)
    client_name = Column(String, nullable=True, index=True)
    submission_deadline = Column(DateTime, nullable=True)
    file_path = Column(String, nullable=False)
    status = Column(String, default="New", index=True)
    current_stage_output = Column(JSON, nullable=True)
    
    # NEW FIELDS FOR KANBAN ENHANCEMENT
    priority = Column(Enum(PriorityEnum), default=PriorityEnum.MEDIUM, nullable=False)
    win_probability = Column(Float, nullable=True)
    estimated_value = Column(Float, nullable=True)
    current_stage = Column(String, default="AI_Summary")
    stage_progress = Column(Integer, default=0)
    
    # AI Analysis Fields (cached from RFP_AIAnalysis for quick access)
    ai_summary_cached = Column(Text, nullable=True)
    technical_summary_cached = Column(Text, nullable=True)
    pricing_summary_cached = Column(Text, nullable=True)
    
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    
    rejected_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    rejected_at = Column(DateTime, nullable=True)
    rejection_reason = Column(Text, nullable=True)
    
    # Soft Delete Fields
    is_deleted = Column(Boolean, default=False, index=True)
    deleted_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    deleted_at = Column(DateTime, nullable=True)
    
    # Enhanced Analytics Fields
    actual_win_status = Column(Boolean, nullable=True)  # True = Won, False = Lost, None = Pending
    actual_win_amount = Column(Float, nullable=True)
    days_to_completion = Column(Integer, nullable=True)
    complexity_score = Column(Integer, nullable=True)  # 1-10
    satisfaction_score = Column(Integer, nullable=True)  # 1-5
    
    uploaded_by_user = relationship("User", back_populates="uploaded_rfps", foreign_keys=[uploaded_by])
    activity_logs = relationship("ActivityLog", back_populates="rfp", cascade="all, delete-orphan")
    rejection_details = relationship("RejectionDetail", back_populates="rfp", cascade="all, delete-orphan")
    assigned_team = relationship("User", secondary="rfp_assigned_team", back_populates="assigned_rfps")
    comments = relationship("Comment", back_populates="rfp", cascade="all, delete-orphan")
    ai_analysis = relationship("RFP_AIAnalysis", back_populates="rfp", uselist=False, cascade="all, delete-orphan")
    
    # NEW: Missing relationships from your code
    bottlenecks = relationship("BottleneckLog", back_populates="rfp", cascade="all, delete-orphan")
    pricing_history = relationship("PricingHistory", back_populates="rfp", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_rfp_status', 'status'),
        Index('idx_rfp_client', 'client_name'),
        Index('idx_rfp_uploaded_at', 'uploaded_at'),
        Index('idx_rfp_deleted', 'is_deleted'),
        Index('idx_rfp_priority', 'priority'),
        Index('idx_rfp_win_probability', 'win_probability'),
        Index('idx_rfp_estimated_value', 'estimated_value'),
        Index('idx_rfp_complexity', 'complexity_score'),
    )
    
    def __repr__(self):
        return f"<RFP(id={self.id}, title='{self.title}', status='{self.status}')>"


# ============================================================================
# REJECTION DETAIL MODEL
# ============================================================================

class RejectionDetail(Base):
    __tablename__ = "rejection_details"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    rfp_id = Column(Integer, ForeignKey("rfps.id"), nullable=False, index=True)
    rejected_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason = Column(String, nullable=False)
    comment = Column(Text, nullable=True)
    rejected_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    rfp = relationship("RFP", back_populates="rejection_details")
    rejected_by_user = relationship("User", back_populates="rejection_details")
    
    __table_args__ = (
        Index('idx_rejection_rfp', 'rfp_id'),
        Index('idx_rejection_user', 'rejected_by'),
        Index('idx_rejection_date', 'rejected_at'),
    )
    
    def __repr__(self):
        return f"<RejectionDetail(id={self.id}, rfp_id={self.rfp_id}, reason='{self.reason}')>"


# ============================================================================
# ACTIVITY LOG MODEL (UPDATED WITH SEVERITY FIELD)
# ============================================================================

class ActivityLog(Base):
    __tablename__ = "activity_logs"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    action_type = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    
    rfp_id = Column(Integer, ForeignKey("rfps.id"), nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    event_data = Column(JSON, nullable=True)
    
    # NEW: Severity field for better logging
    severity = Column(String, default="info")  # info, warning, error, success
    
    rfp = relationship("RFP", back_populates="activity_logs")
    user = relationship("User", back_populates="activities")
    
    __table_args__ = (
        Index('idx_activity_action', 'action_type'),
        Index('idx_activity_rfp', 'rfp_id'),
        Index('idx_activity_user', 'user_id'),
        Index('idx_activity_timestamp', 'timestamp'),
    )
    
    def __repr__(self):
        return f"<ActivityLog(id={self.id}, action='{self.action_type}', user_id={self.user_id})>"


# ============================================================================
# COMMENT MODEL (FOR COLLABORATION - Priority 2)
# ============================================================================

class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    rfp_id = Column(Integer, ForeignKey("rfps.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    
    # Comment types for filtering
    comment_type = Column(String, default="general")  # general, technical, pricing, question
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    
    # For threaded comments
    parent_comment_id = Column(Integer, ForeignKey("comments.id"), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    rfp = relationship("RFP", back_populates="comments")
    user = relationship("User", back_populates="comments")
    replies = relationship("Comment", backref="parent", remote_side=[id], cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_comment_rfp', 'rfp_id'),
        Index('idx_comment_user', 'user_id'),
        Index('idx_comment_created', 'created_at'),
        Index('idx_comment_type', 'comment_type'),
    )
    
    def __repr__(self):
        return f"<Comment(id={self.id}, rfp_id={self.rfp_id}, user_id={self.user_id})>"


# ============================================================================
# ANALYTICS SNAPSHOT MODEL (FOR Priority 3,4)
# ============================================================================

class AnalyticsSnapshot(Base):
    __tablename__ = "analytics_snapshots"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    snapshot_date = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Daily/Monthly KPIs
    total_rfps = Column(Integer, default=0)
    pending_approval = Column(Integer, default=0)
    in_progress = Column(Integer, default=0)
    completed = Column(Integer, default=0)
    won = Column(Integer, default=0)
    lost = Column(Integer, default=0)
    
    # Financial Metrics
    total_pipeline_value = Column(Float, default=0.0)
    won_value = Column(Float, default=0.0)
    avg_win_probability = Column(Float, default=0.0)
    
    # Conversion Rates
    win_rate = Column(Float, default=0.0)
    conversion_rate = Column(Float, default=0.0)
    
    # AI Metrics
    ai_analyzed_count = Column(Integer, default=0)
    avg_ai_confidence = Column(Float, default=0.0)
    
    # Team Performance
    avg_days_to_completion = Column(Float, default=0.0)
    avg_satisfaction_score = Column(Float, default=0.0)
    
    # Historical Data (as JSON)
    historical_data = Column(JSON, nullable=True)
    
    __table_args__ = (
        Index('idx_snapshot_date', 'snapshot_date'),
    )
    
    def __repr__(self):
        return f"<AnalyticsSnapshot(id={self.id}, date={self.snapshot_date}, win_rate={self.win_rate}%)>"


# ============================================================================
# BOTTLENECK LOG MODEL (FOR Priority 4)
# ============================================================================

class BottleneckLog(Base):
    __tablename__ = "bottleneck_logs"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    rfp_id = Column(Integer, ForeignKey("rfps.id"), nullable=False, index=True)
    stage = Column(String, nullable=False)
    entry_time = Column(DateTime, nullable=False)
    exit_time = Column(DateTime, nullable=True)
    duration_hours = Column(Float, nullable=True)
    
    # Bottleneck factors
    waiting_for = Column(String, nullable=True)  # approval, resources, information, etc.
    responsible_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    notes = Column(Text, nullable=True)
    
    # FIXED: Added back_populates for proper relationship
    rfp = relationship("RFP", back_populates="bottlenecks")
    responsible_user = relationship("User")
    
    __table_args__ = (
        Index('idx_bottleneck_rfp', 'rfp_id'),
        Index('idx_bottleneck_stage', 'stage'),
        Index('idx_bottleneck_entry', 'entry_time'),
    )
    
    def __repr__(self):
        return f"<BottleneckLog(id={self.id}, rfp_id={self.rfp_id}, stage='{self.stage}')>"


# ============================================================================
# PRICING HISTORY MODEL (INTEGRATION WITH pricing_engine.py)
# ============================================================================

class PricingHistory(Base):
    __tablename__ = "pricing_history"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    rfp_id = Column(Integer, ForeignKey("rfps.id"), nullable=True, index=True)
    
    # Price Data
    metal_type = Column(String, nullable=False)  # copper, aluminum, steel, etc.
    price_per_kg = Column(Float, nullable=False)
    currency = Column(String, default="INR")
    
    # Market Data
    source = Column(String, nullable=True)  # LME, MCX, scrap market, etc.
    location = Column(String, nullable=True)
    
    # Timestamps
    price_date = Column(DateTime, nullable=False, index=True)
    recorded_at = Column(DateTime, default=datetime.utcnow)
    
    # FIXED: Added back_populates for proper relationship
    rfp = relationship("RFP", back_populates="pricing_history")
    
    __table_args__ = (
        Index('idx_pricing_metal', 'metal_type'),
        Index('idx_pricing_date', 'price_date'),
        Index('idx_pricing_rfp', 'rfp_id'),
    )
    
    def __repr__(self):
        return f"<PricingHistory(id={self.id}, metal='{self.metal_type}', price={self.price_per_kg})>"


# ============================================================================
# HELPER FUNCTIONS (UPDATED FOR JWT)
# ============================================================================

def create_default_admin(db_session):
    """Create default admin user if not exists - UPDATED for JWT"""
    try:
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        existing_admin = db_session.query(User).filter_by(username="admin").first()
        if existing_admin:
            print("⚠️ Admin user already exists")
            return
            
        admin_user = User(
            username="admin",
            email="admin@asianpaints.com",
            password_hash=pwd_context.hash("admin123"),
            full_name="System Administrator",
            role="Admin",
            department="IT",
            designation="System Admin",
            is_active=True
        )
        
        db_session.add(admin_user)
        db_session.commit()
        
        print("✅ Default admin user created!")
        print("   Username: admin")
        print("   Password: admin123")
        print("   ⚠️ IMPORTANT: Change this password immediately in production!")
        
    except ImportError:
        # Fallback to SHA256 if passlib not installed
        from hashlib import sha256
        
        existing_admin = db_session.query(User).filter_by(username="admin").first()
        if existing_admin:
            print("⚠️ Admin user already exists")
            return
            
        admin_password = "admin123"
        password_hash = sha256(admin_password.encode()).hexdigest()
        
        admin_user = User(
            username="admin",
            email="admin@asianpaints.com",
            password_hash=password_hash,
            full_name="System Administrator",
            role="Admin",
            department="IT",
            designation="System Admin",
            is_active=True
        )
        
        db_session.add(admin_user)
        db_session.commit()
        
        print("⚠️ Using SHA256 for password hashing (install passlib for bcrypt)")
        print("✅ Default admin user created!")
        print("   Username: admin")
        print("   Password: admin123")
        print("   ⚠️ IMPORTANT: Change this password immediately in production!")


def log_activity(
    db_session,
    action_type: str,
    description: str,
    rfp_id: int = None,
    user_id: int = None,
    ip_address: str = None,
    user_agent: str = None,
    event_data: dict = None,
    severity: str = "info"  # NEW: Added severity parameter
):
    """Log activity for audit trail - UPDATED with severity"""
    log_entry = ActivityLog(
        action_type=action_type,
        description=description,
        rfp_id=rfp_id,
        user_id=user_id,
        ip_address=ip_address,
        user_agent=user_agent,
        event_data=event_data,
        severity=severity
    )
    
    db_session.add(log_entry)
    db_session.commit()
    
    print(f"📝 Activity logged: {action_type} - {description}")
    
    return log_entry


def create_sample_team_members(db_session):
    """Create sample team members for testing"""
    try:
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        
        sample_users = [
            {
                "username": "sales_manager",
                "email": "sales@asianpaints.com",
                "full_name": "Sales Manager",
                "role": "Sales",
                "department": "Sales",
                "designation": "Manager",
                "password": "sales123"
            },
            {
                "username": "technical_lead",
                "email": "technical@asianpaints.com",
                "full_name": "Technical Lead",
                "role": "Technical",
                "department": "Engineering",
                "designation": "Lead Engineer",
                "password": "tech123"
            },
            {
                "username": "pricing_analyst",
                "email": "pricing@asianpaints.com",
                "full_name": "Pricing Analyst",
                "role": "Pricing",
                "department": "Finance",
                "designation": "Analyst",
                "password": "price123"
            },
            {
                "username": "project_manager",
                "email": "pm@asianpaints.com",
                "full_name": "Project Manager",
                "role": "Management",
                "department": "Operations",
                "designation": "Project Manager",
                "password": "pm123"
            }
        ]
        
        for user_data in sample_users:
            existing_user = db_session.query(User).filter_by(username=user_data["username"]).first()
            if not existing_user:
                user = User(
                    username=user_data["username"],
                    email=user_data["email"],
                    password_hash=pwd_context.hash(user_data["password"]),
                    full_name=user_data["full_name"],
                    role=user_data["role"],
                    department=user_data["department"],
                    designation=user_data["designation"],
                    is_active=True
                )
                db_session.add(user)
        
        db_session.commit()
        print("✅ Sample team members created!")
        
    except ImportError:
        print("⚠️ Install 'passlib' to create sample team members with proper password hashing")


def create_analytics_snapshot(db_session):
    """Create daily analytics snapshot"""
    from sqlalchemy import func, case
    
    # Calculate current KPIs
    total_rfps = db_session.query(RFP).filter(RFP.is_deleted == False).count()
    pending_approval = db_session.query(RFP).filter(
        RFP.status == "Awaiting Sales Approval",
        RFP.is_deleted == False
    ).count()
    
    in_progress = db_session.query(RFP).filter(
        RFP.status.in_(["In Analysis", "Review"]),
        RFP.is_deleted == False
    ).count()
    
    completed = db_session.query(RFP).filter(
        RFP.status == "Completed",
        RFP.is_deleted == False
    ).count()
    
    # Win/Loss stats
    won = db_session.query(RFP).filter(
        RFP.actual_win_status == True,
        RFP.is_deleted == False
    ).count()
    
    lost = db_session.query(RFP).filter(
        RFP.actual_win_status == False,
        RFP.is_deleted == False
    ).count()
    
    # Financial metrics
    total_pipeline = db_session.query(func.sum(RFP.estimated_value)).filter(
        RFP.is_deleted == False,
        RFP.estimated_value != None
    ).scalar() or 0.0
    
    won_value = db_session.query(func.sum(RFP.actual_win_amount)).filter(
        RFP.actual_win_status == True,
        RFP.actual_win_amount != None
    ).scalar() or 0.0
    
    avg_win_prob = db_session.query(func.avg(RFP.win_probability)).filter(
        RFP.win_probability != None
    ).scalar() or 0.0
    
    # AI metrics
    ai_analyzed = db_session.query(RFP_AIAnalysis).count()
    avg_ai_conf = db_session.query(func.avg(RFP_AIAnalysis.confidence_score)).filter(
        RFP_AIAnalysis.confidence_score != None
    ).scalar() or 0.0
    
    # Create snapshot
    snapshot = AnalyticsSnapshot(
        total_rfps=total_rfps,
        pending_approval=pending_approval,
        in_progress=in_progress,
        completed=completed,
        won=won,
        lost=lost,
        total_pipeline_value=float(total_pipeline),
        won_value=float(won_value),
        avg_win_probability=float(avg_win_prob),
        win_rate=float((won / completed * 100) if completed > 0 else 0),
        conversion_rate=float((completed / total_rfps * 100) if total_rfps > 0 else 0),
        ai_analyzed_count=ai_analyzed,
        avg_ai_confidence=float(avg_ai_conf)
    )
    
    db_session.add(snapshot)
    db_session.commit()
    
    print(f"📊 Analytics snapshot created for {datetime.utcnow().date()}")
    return snapshot