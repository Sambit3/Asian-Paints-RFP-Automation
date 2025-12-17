"""
Pydantic Schemas for API Data Validation
Enhanced with JWT authentication, AI analysis, and all schemas
INTEGRATED VERSION - Combines existing + DeepSeek updates
"""

from pydantic import BaseModel, Field, EmailStr, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

# ============================================================================
# ENUMS
# ============================================================================

class PriorityEnum(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class RejectionReasonEnum(str, Enum):
    TECHNICAL_MISMATCH = "technical_mismatch"
    PRICING_OUT_OF_RANGE = "pricing_out_of_range"
    TIMELINE_CONFLICT = "timeline_conflict"
    CAPACITY_UNAVAILABLE = "capacity_unavailable"
    QUALITY_CONCERNS = "quality_concerns"
    OTHER = "other"

class StatusEnum(str, Enum):
    """RFP Status Enum"""
    NEW = "New"
    AWAITING_APPROVAL = "Awaiting Sales Approval"
    IN_ANALYSIS = "In Analysis"
    COMPLETED = "Completed"
    REJECTED = "Rejected"
    ON_HOLD = "On Hold"

class StageEnum(str, Enum):
    """RFP Processing Stage Enum"""
    AI_SUMMARY = "AI_Summary"
    TECHNICAL_ANALYSIS = "Technical_Analysis"
    PRICING_ANALYSIS = "Pricing_Analysis"
    COMPLIANCE_CHECK = "Compliance_Check"
    REVIEW = "Review"
    SUBMISSION = "Submission"

# ============================================================================
# AUTHENTICATION SCHEMAS
# ============================================================================

class Token(BaseModel):
    """JWT Token response schema"""
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int
    user: Dict[str, Any]

class TokenData(BaseModel):
    """Token data schema"""
    username: Optional[str] = None
    user_id: Optional[int] = None

class UserCreate(BaseModel):
    """User creation schema"""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2, max_length=100)
    role: str = Field(default="user", pattern="^(admin|manager|user|viewer)$")
    department: Optional[str] = None
    designation: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None

class UserLogin(BaseModel):
    """User login schema"""
    username: str
    password: str

class UserUpdate(BaseModel):
    """User update schema"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    department: Optional[str] = None
    designation: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    password: Optional[str] = Field(None, min_length=8)

class UserResponse(BaseModel):
    """User response schema (excludes password)"""
    id: int
    username: str
    email: str
    full_name: str
    role: str
    department: Optional[str]
    designation: Optional[str]
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool
    created_at: Optional[datetime]
    last_login: Optional[datetime]

    class Config:
        from_attributes = True

# ============================================================================
# RFP SCHEMAS
# ============================================================================

class RFPBase(BaseModel):
    """Base RFP schema"""
    title: Optional[str] = None
    client_name: Optional[str] = None
    submission_deadline: Optional[datetime] = None
    priority: Optional[PriorityEnum] = PriorityEnum.MEDIUM
    estimated_value: Optional[float] = None
    description: Optional[str] = None
    requirements: Optional[List[str]] = None

class RFPCreate(RFPBase):
    """RFP creation schema"""
    pass

class RFPUpdate(BaseModel):
    """RFP update schema"""
    title: Optional[str] = None
    client_name: Optional[str] = None
    submission_deadline: Optional[datetime] = None
    status: Optional[str] = None
    priority: Optional[PriorityEnum] = None
    win_probability: Optional[float] = None
    estimated_value: Optional[float] = None
    current_stage: Optional[str] = None
    stage_progress: Optional[int] = None
    description: Optional[str] = None
    requirements: Optional[List[str]] = None
    tags: Optional[List[str]] = None

class RFP(RFPBase):
    """Complete RFP schema"""
    id: int
    file_path: str
    status: str
    uploaded_by: Optional[int]
    uploaded_at: datetime
    win_probability: Optional[float] = 50.0
    current_stage: str = "AI_Summary"
    stage_progress: int = 0
    is_deleted: bool = False
    days_to_completion: Optional[int] = None
    actual_win_status: Optional[bool] = None
    actual_win_amount: Optional[float] = None
    complexity_score: Optional[int] = None
    tags: Optional[List[str]] = None

    class Config:
        from_attributes = True

class RFPListItem(BaseModel):
    """Simplified RFP schema for list views"""
    id: int
    title: Optional[str]
    client_name: Optional[str]
    status: str
    priority: str
    win_probability: Optional[float]
    estimated_value: Optional[float]
    submission_deadline: Optional[datetime]
    uploaded_at: datetime
    current_stage: str
    stage_progress: int
    has_ai_analysis: bool = False
    comments_count: int = 0
    team_size: int = 0

    class Config:
        from_attributes = True

# ============================================================================
# REJECTION SCHEMAS
# ============================================================================

class RejectionCreate(BaseModel):
    """Rejection creation schema"""
    reason: str
    comment: Optional[str] = None
    alternate_solution: Optional[str] = None
    
    class Config:
        from_attributes = True

class RejectionResponse(BaseModel):
    """Rejection response schema"""
    id: int
    rfp_id: int
    reason: str
    comment: Optional[str]
    alternate_solution: Optional[str] = None
    rejected_by_user: Dict[str, Any]
    rejected_at: datetime
    
    class Config:
        from_attributes = True

# ============================================================================
# AI ANALYSIS SCHEMAS
# ============================================================================

class QuickSummaryResponse(BaseModel):
    """Quick AI summary response (Priority 1)"""
    success: bool
    rfp_id: Optional[int] = None
    summary: Dict[str, Any]
    key_points: List[str]
    estimated_effort: Optional[str] = None
    recommended_action: Optional[str] = None
    urgency_level: Optional[str] = None
    ai_model_used: Optional[str] = None
    generation_time_seconds: Optional[float] = None

class AIAnalysisResponse(BaseModel):
    """AI analysis response schema"""
    id: int
    rfp_id: int
    executive_summary: Optional[str] = None
    technical_analysis: Optional[Dict[str, Any]] = None
    pricing_analysis: Optional[Dict[str, Any]] = None
    compliance_check: Optional[Dict[str, Any]] = None
    win_probability_analysis: Optional[Dict[str, Any]] = None
    risk_assessment: Optional[Dict[str, Any]] = None
    competitor_analysis: Optional[Dict[str, Any]] = None
    extracted_text: Optional[str] = None
    extracted_requirements: Optional[List[str]] = None
    extracted_deadlines: Optional[List[str]] = None
    extracted_budget_range: Optional[Dict[str, Any]] = None
    extracted_contact_info: Optional[Dict[str, Any]] = None
    extracted_evaluation_criteria: Optional[List[str]] = None
    ai_model_used: Optional[str] = None
    confidence_score: Optional[float] = None
    analysis_time: Optional[float] = None
    generated_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class AIAnalysisRequest(BaseModel):
    """AI analysis request schema"""
    provider: Optional[str] = "groq"
    regenerate: Optional[bool] = False
    analysis_depth: Optional[str] = "standard"  # quick, standard, deep

class QuickAnalyzeRequest(BaseModel):
    """Quick analyze request schema"""
    file_url: Optional[str] = None
    analysis_type: Optional[str] = "summary"  # summary, full

# ============================================================================
# ACTIVITY & COMMENT SCHEMAS
# ============================================================================

class ActivityLogResponse(BaseModel):
    """Activity log response schema"""
    id: int
    action_type: str
    description: str
    timestamp: datetime
    user_id: Optional[int] = None
    rfp_id: Optional[int] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    event_data: Optional[Dict[str, Any]] = None
    severity: str = "info"
    user: Optional[Dict[str, Any]] = None
    rfp_title: Optional[str] = None

    class Config:
        from_attributes = True

class CommentCreate(BaseModel):
    """Comment creation schema"""
    content: str = Field(..., min_length=1, max_length=5000)
    comment_type: Optional[str] = "general"
    parent_comment_id: Optional[int] = None
    mentions: Optional[List[int]] = None  # User IDs mentioned

class CommentUpdate(BaseModel):
    """Comment update schema"""
    content: str = Field(..., min_length=1, max_length=5000)
    is_resolved: Optional[bool] = None

class CommentResponse(BaseModel):
    """Comment response schema"""
    id: int
    rfp_id: int
    user_id: int
    content: str
    comment_type: Optional[str] = "general"
    is_resolved: bool = False
    created_at: datetime
    updated_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[int] = None
    user: Optional[Dict[str, Any]] = None
    replies: List["CommentResponse"] = []
    reactions: Optional[Dict[str, int]] = None  # {emoji: count}

    class Config:
        from_attributes = True

# ============================================================================
# SEARCH & EXPORT SCHEMAS
# ============================================================================

class SearchFilters(BaseModel):
    """Advanced search filters"""
    query: Optional[str] = None
    status: Optional[List[str]] = None
    priority: Optional[List[str]] = None
    client: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    min_win_probability: Optional[float] = None
    max_win_probability: Optional[float] = None
    assigned_to: Optional[List[int]] = None
    has_ai_analysis: Optional[bool] = None
    tags: Optional[List[str]] = None
    sort_by: Optional[str] = "uploaded_at"
    sort_order: Optional[str] = "desc"

class SearchResultItem(BaseModel):
    """Search result item"""
    id: int
    title: str
    client_name: Optional[str]
    status: str
    priority: str
    uploaded_at: datetime
    submission_deadline: Optional[datetime]
    win_probability: Optional[float]
    estimated_value: Optional[float]
    relevance_score: Optional[float] = None
    highlight: Optional[str] = None

class SearchResponse(BaseModel):
    """Search response with pagination"""
    total: int
    skip: int
    limit: int
    results: List[SearchResultItem]
    facets: Optional[Dict[str, Any]] = None
    query_time_ms: Optional[float] = None

class SuggestionsResponse(BaseModel):
    """Auto-complete suggestions"""
    suggestions: List[str]
    category: Optional[str] = None

class ExportRequest(BaseModel):
    """Export request schema"""
    status: Optional[List[str]] = None
    priority: Optional[List[str]] = None
    client: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    format: str = Field(default="excel", pattern="^(excel|csv|pdf)$")
    include_ai_analysis: bool = False
    include_comments: bool = False
    include_team: bool = False

class ExportResponse(BaseModel):
    """Export response schema"""
    file_url: str
    file_name: str
    format: str
    size_bytes: int
    created_at: datetime
    expires_at: Optional[datetime] = None

# ============================================================================
# DASHBOARD & ANALYTICS SCHEMAS
# ============================================================================

class DashboardFilters(BaseModel):
    """Dashboard filters"""
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    team_id: Optional[int] = None
    priority: Optional[str] = None
    status: Optional[List[str]] = None
    department: Optional[str] = None

class AnalyticsFilters(BaseModel):
    """Analytics filters"""
    period: Optional[str] = "30d"
    compare_to_previous: Optional[bool] = False
    group_by: Optional[str] = "day"  # day, week, month
    metrics: Optional[List[str]] = None

class DashboardMetrics(BaseModel):
    """Dashboard metrics summary"""
    total_rfps: int
    active_rfps: int
    completed_rfps: int
    win_rate: float
    total_pipeline_value: float
    avg_win_probability: float
    rfps_this_month: int
    month_over_month_growth: float

class RFPFlashcardResponse(BaseModel):
    """RFP flashcard response schema (Priority 2)"""
    id: int
    title: Optional[str]
    client_name: Optional[str]
    submission_deadline: Optional[datetime]
    file_path: str
    status: str
    priority: str
    win_probability: Optional[float]
    estimated_value: Optional[float]
    current_stage: str
    stage_progress: int
    uploaded_at: datetime
    uploaded_by: Optional[int]
    complexity_score: Optional[int]
    
    # Team information
    assigned_team: List[Dict[str, Any]]
    team_leader: Optional[Dict[str, Any]] = None
    
    # AI Analysis
    ai_analysis: Optional[Dict[str, Any]]
    has_ai_analysis: bool
    quick_summary: Optional[Dict[str, Any]] = None
    
    # Comments & Collaboration
    comments: List[Dict[str, Any]]
    comments_count: int
    unresolved_comments: int = 0
    
    # Analytics
    days_in_system: Optional[int]
    days_until_deadline: Optional[int] = None
    next_milestone: Optional[str]
    bottlenecks: Optional[List[str]] = None
    
    # Files & Attachments
    attachments: List[Dict[str, Any]] = []
    version_history: List[Dict[str, Any]] = []
    
    class Config:
        from_attributes = True

# ============================================================================
# TEAM & COLLABORATION SCHEMAS
# ============================================================================

class AssignTeamRequest(BaseModel):
    """Assign team request"""
    user_ids: List[int] = Field(..., min_items=1)
    roles: Optional[Dict[int, str]] = None
    notify_users: bool = True
    message: Optional[str] = None

class TeamMemberResponse(BaseModel):
    """Team member response"""
    id: int
    user_id: int
    rfp_id: int
    role: str
    assigned_at: datetime
    assigned_by: Optional[int]
    user: UserResponse

    class Config:
        from_attributes = True

# ============================================================================
# REQUEST SCHEMAS FOR ENDPOINTS
# ============================================================================

class UpdateStatusRequest(BaseModel):
    """Update RFP status request"""
    new_status: str
    stage: Optional[str] = None
    progress: Optional[int] = Field(None, ge=0, le=100)
    notes: Optional[str] = None
    notify_team: bool = True

class RejectRequest(BaseModel):
    """Reject RFP request"""
    reason: str = Field(..., min_length=1)
    comment: Optional[str] = None
    alternate_solution: Optional[str] = None
    notify_team: bool = True

class ApproveRequest(BaseModel):
    """Approve RFP request"""
    notes: Optional[str] = None
    assign_to: Optional[List[int]] = None
    set_priority: Optional[PriorityEnum] = None
    notify_team: bool = True

# ============================================================================
# WEBSOCKET SCHEMAS
# ============================================================================

class WebSocketMessage(BaseModel):
    """WebSocket message schema"""
    type: str
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    user_id: Optional[int] = None
    rfp_id: Optional[int] = None

class NotificationPreferences(BaseModel):
    """User notification preferences"""
    email_enabled: bool = True
    websocket_enabled: bool = True
    desktop_enabled: bool = False
    notify_on_upload: bool = True
    notify_on_assignment: bool = True
    notify_on_comment: bool = True
    notify_on_mention: bool = True
    notify_on_status_change: bool = True
    notify_on_deadline: bool = True

# ============================================================================
# ADVANCED ANALYTICS SCHEMAS
# ============================================================================

class ConversionFunnelResponse(BaseModel):
    """Conversion funnel response"""
    stages: List[Dict[str, Any]]
    conversion_rates: Dict[str, float]
    total_identified: int
    total_won: int
    avg_time_per_stage: Dict[str, float]

class BottleneckAnalysis(BaseModel):
    """Bottleneck analysis response"""
    stage: str
    avg_hours: float
    count: int
    max_hours: float
    min_hours: float
    severity: str
    recommendations: List[str]

class TeamPerformance(BaseModel):
    """Team performance metrics"""
    user_id: int
    name: str
    department: Optional[str]
    assigned_rfps: int
    completed_rfps: int
    completion_rate: float
    avg_win_probability: float
    avg_turnaround_days: float
    efficiency_rating: str

class WinProbabilityCalibration(BaseModel):
    """Win probability calibration analysis"""
    predicted_range: str
    total_rfps: int
    won_rfps: int
    actual_win_rate: float
    avg_predicted: float
    calibration_gap: float
    avg_value_realized: float

# ============================================================================
# PRICING & ESTIMATION SCHEMAS
# ============================================================================

class PricingEstimateRequest(BaseModel):
    """Pricing estimate request"""
    rfp_id: int
    base_cost: float
    labor_hours: Optional[int] = None
    material_cost: Optional[float] = None
    overhead_percentage: Optional[float] = 20.0
    profit_margin: Optional[float] = 15.0
    risk_buffer: Optional[float] = 10.0

class PricingEstimateResponse(BaseModel):
    """Pricing estimate response"""
    total_estimate: float
    breakdown: Dict[str, float]
    confidence_level: str
    competitive_position: Optional[str] = None
    recommendations: List[str]

# ============================================================================
# BULK OPERATIONS SCHEMAS
# ============================================================================

class BulkUpdateRequest(BaseModel):
    """Bulk update request"""
    rfp_ids: List[int] = Field(..., min_items=1)
    updates: Dict[str, Any]
    notify_users: bool = False

class BulkDeleteRequest(BaseModel):
    """Bulk delete request"""
    rfp_ids: List[int] = Field(..., min_items=1)
    permanent: bool = False

class BulkAssignRequest(BaseModel):
    """Bulk assign request"""
    rfp_ids: List[int] = Field(..., min_items=1)
    user_ids: List[int] = Field(..., min_items=1)
    role: Optional[str] = "Team Member"

# ============================================================================
# SYSTEM HEALTH & MONITORING SCHEMAS
# ============================================================================

class HealthCheckResponse(BaseModel):
    """System health check response"""
    status: str
    service: str
    version: str
    ai_enabled: bool
    timestamp: datetime
    components: Dict[str, str]
    uptime_seconds: Optional[float] = None

class SystemMetrics(BaseModel):
    """System metrics"""
    total_users: int
    active_users: int
    total_rfps: int
    ai_analyses_today: int
    avg_response_time_ms: float
    error_rate: float
    disk_usage_percentage: float
    memory_usage_percentage: float

# ============================================================================
# VALIDATION SCHEMAS
# ============================================================================

class ValidationError(BaseModel):
    """Validation error response"""
    field: str
    message: str
    error_code: Optional[str] = None

class ValidationResponse(BaseModel):
    """Validation response"""
    valid: bool
    errors: List[ValidationError] = []

# ============================================================================
# FILE UPLOAD SCHEMAS
# ============================================================================

class FileUploadResponse(BaseModel):
    """File upload response"""
    file_id: str
    file_name: str
    file_size: int
    file_type: str
    upload_url: str
    uploaded_at: datetime

class AttachmentResponse(BaseModel):
    """Attachment response"""
    id: int
    rfp_id: int
    file_name: str
    file_size: int
    file_type: str
    uploaded_by: int
    uploaded_at: datetime
    download_url: str

# Enable forward references for recursive models
CommentResponse.model_rebuild()