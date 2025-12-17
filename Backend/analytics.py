"""
Analytics router for RFP system – Phase 1: ENHANCED ANALYTICS & INSIGHTS
Provides advanced KPIs and chart-ready datasets for the frontend.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta
from collections import Counter, defaultdict
from database import get_db
from models import RFP, User, PriorityEnum

router = APIRouter(prefix="/analytics", tags=["analytics"])


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def month_key(dt: datetime) -> str:
    """Convert datetime to YYYY-MM format"""
    return dt.strftime("%Y-%m")


def get_date_range(days: int = 30):
    """Get start and end dates for analysis period"""
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    return start_date, end_date


# ============================================================================
# ENHANCED DASHBOARD ENDPOINT
# ============================================================================

@router.get("/dashboard/enhanced")
def get_enhanced_dashboard(days: int = 30, db: Session = Depends(get_db)):
    """
    Enhanced analytics dashboard with KPIs, charts, and team metrics
    
    Args:
        days: Number of days to analyze (7, 30, 90, or 365)
    
    Returns:
        Complete analytics data structure with enhanced metrics
    """
    
    # Get date range
    start_date, end_date = get_date_range(days)
    prev_start_date = start_date - timedelta(days=days)
    
    # Fetch all non-deleted RFPs
    all_rfps = db.query(RFP).filter(RFP.is_deleted == False).all()
    
    # Filter RFPs for current period
    current_rfps = [r for r in all_rfps if r.uploaded_at and r.uploaded_at >= start_date]
    
    # Filter RFPs for previous period (for comparison)
    prev_rfps = [r for r in all_rfps if r.uploaded_at and prev_start_date <= r.uploaded_at < start_date]
    
    # ========================================================================
    # ENHANCED KPI CALCULATIONS
    # ========================================================================
    
    total_rfps = len(current_rfps)
    prev_total_rfps = len(prev_rfps)
    rfp_growth = round(((total_rfps - prev_total_rfps) / max(1, prev_total_rfps)) * 100, 1)
    
    # Status counters
    current_status_counter = Counter(r.status or "Unknown" for r in current_rfps)
    prev_status_counter = Counter(r.status or "Unknown" for r in prev_rfps)
    
    # Approval metrics
    completed_count = current_status_counter.get("Completed", 0)
    rejected_count = current_status_counter.get("Rejected", 0)
    total_processed = completed_count + rejected_count
    
    approval_rate = round((completed_count / max(1, total_processed)) * 100, 1)
    
    prev_completed = prev_status_counter.get("Completed", 0)
    prev_rejected = prev_status_counter.get("Rejected", 0)
    prev_total_processed = prev_completed + prev_rejected
    prev_approval_rate = round((prev_completed / max(1, prev_total_processed)) * 100, 1)
    approval_trend = round(approval_rate - prev_approval_rate, 1)
    
    # Processing time calculation
    processing_times = []
    for r in current_rfps:
        if r.uploaded_at and r.approved_at:
            diff = (r.approved_at - r.uploaded_at).total_seconds()
            if diff > 0:
                processing_times.append(diff / 3600)  # Convert to hours
    
    avg_processing_time = round(sum(processing_times) / len(processing_times), 1) if processing_times else 0
    
    # Previous period processing time
    prev_processing_times = []
    for r in prev_rfps:
        if r.uploaded_at and r.approved_at:
            diff = (r.approved_at - r.uploaded_at).total_seconds()
            if diff > 0:
                prev_processing_times.append(diff / 3600)
    
    prev_avg_processing = round(sum(prev_processing_times) / len(prev_processing_times), 1) if prev_processing_times else 0
    processing_trend = round(((avg_processing_time - prev_avg_processing) / max(1, prev_avg_processing)) * 100, 1)
    
    # Success rate (approved / total processed)
    success_rate = approval_rate  # Same as approval rate
    success_trend = approval_trend
    
    # ========================================================================
    # ENHANCED METRICS (NEW)
    # ========================================================================
    
    # Pipeline value
    estimated_pipeline_value = sum(r.estimated_value or 0 for r in current_rfps)
    prev_pipeline_value = sum(r.estimated_value or 0 for r in prev_rfps)
    pipeline_growth = round(((estimated_pipeline_value - prev_pipeline_value) / max(1, prev_pipeline_value)) * 100, 1)
    
    # Win probability
    win_probabilities = [r.win_probability or 0 for r in current_rfps if r.win_probability is not None]
    avg_win_probability = round(sum(win_probabilities) / len(win_probabilities), 1) if win_probabilities else 0
    
    # Priority distribution
    priority_count = {"high": 0, "medium": 0, "low": 0}
    for rfp in current_rfps:
        if rfp.priority:
            priority_count[rfp.priority.value] = priority_count.get(rfp.priority.value, 0) + 1
    
    # Team utilization
    users = db.query(User).filter(User.is_active == True).all()
    active_users = len(set(r.uploaded_by for r in current_rfps if r.uploaded_by))
    team_utilization = round((active_users / len(users)) * 100, 1) if users else 0
    
    # ========================================================================
    # ENHANCED CHART DATA GENERATION
    # ========================================================================
    
    # 1. RFPs Over Time (Daily trend)
    rfps_over_time = []
    current_date = start_date.date()
    while current_date <= end_date.date():
        count = sum(1 for r in all_rfps 
                   if r.uploaded_at and r.uploaded_at.date() == current_date and not r.is_deleted)
        rfps_over_time.append({
            "date": current_date.strftime("%m/%d"),
            "count": count
        })
        current_date += timedelta(days=1)
    
    # 2. Status Distribution (Pie chart)
    status_distribution = []
    status_map = {
        "New": "New",
        "Awaiting Sales Approval": "Pending Approval",
        "In Analysis": "In Analysis",
        "Completed": "Completed",
        "Rejected": "Rejected"
    }
    
    for status, count in current_status_counter.items():
        status_distribution.append({
            "name": status_map.get(status, status),
            "value": count
        })
    
    # 3. Priority Distribution
    priority_distribution = [
        {"name": "High", "value": priority_count.get("high", 0)},
        {"name": "Medium", "value": priority_count.get("medium", 0)},
        {"name": "Low", "value": priority_count.get("low", 0)}
    ]
    
    # 4. Win Probability Distribution
    win_probability_distribution = [
        {"range": "0-30%", "count": sum(1 for r in current_rfps if (r.win_probability or 0) <= 30)},
        {"range": "31-60%", "count": sum(1 for r in current_rfps if 30 < (r.win_probability or 0) <= 60)},
        {"range": "61-90%", "count": sum(1 for r in current_rfps if 60 < (r.win_probability or 0) <= 90)},
        {"range": "91-100%", "count": sum(1 for r in current_rfps if (r.win_probability or 0) > 90)}
    ]
    
    # 5. RFPs by Client (Top 10)
    client_counter = Counter(r.client_name or "Unknown" for r in current_rfps)
    rfps_by_client = [
        {"client": client[:20], "count": count}  # Truncate long names
        for client, count in client_counter.most_common(10)
    ]
    
    # 6. Processing Time Trend (Weekly averages)
    processing_time_trend = []
    week_start = start_date.date()
    while week_start <= end_date.date():
        week_end = week_start + timedelta(days=6)
        
        week_times = []
        for r in all_rfps:
            if (r.uploaded_at and r.approved_at and 
                week_start <= r.uploaded_at.date() <= week_end and 
                not r.is_deleted):
                diff = (r.approved_at - r.uploaded_at).total_seconds()
                if diff > 0:
                    week_times.append(diff / 3600)
        
        avg_hours = round(sum(week_times) / len(week_times), 1) if week_times else 0
        processing_time_trend.append({
            "date": week_start.strftime("%m/%d"),
            "avg_hours": avg_hours
        })
        
        week_start += timedelta(days=7)
    
    # 7. Approval Funnel
    total_submitted = len(current_rfps)
    awaiting_approval = current_status_counter.get("Awaiting Sales Approval", 0)
    in_analysis = current_status_counter.get("In Analysis", 0)
    completed = completed_count
    
    approval_funnel = [
        {"stage": "Submitted", "count": total_submitted},
        {"stage": "Awaiting Approval", "count": awaiting_approval},
        {"stage": "In Analysis", "count": in_analysis},
        {"stage": "Completed", "count": completed}
    ]
    
    # 8. Team Performance
    team_performance = []
    for user in users:
        user_rfps = [r for r in current_rfps if user.id in [u.id for u in r.assigned_team]]
        if user_rfps:
            completed = sum(1 for r in user_rfps if r.status == "Completed")
            total_assigned = len(user_rfps)
            completion_rate = (completed / total_assigned * 100) if total_assigned > 0 else 0
            
            team_performance.append({
                "user_id": user.id,
                "username": user.username,
                "full_name": user.full_name,
                "assigned_rfps": total_assigned,
                "completed": completed,
                "completion_rate": round(completion_rate, 1)
            })
    
    # Sort by completion rate
    team_performance = sorted(team_performance, key=lambda x: x["completion_rate"], reverse=True)[:10]
    
    # ========================================================================
    # DETAILED METRICS
    # ========================================================================
    
    # Rejection rate
    rejection_rate = round((rejected_count / max(1, total_rfps)) * 100, 1)
    prev_rejection_rate = round((prev_rejected / max(1, prev_total_rfps)) * 100, 1)
    rejection_trend = round(rejection_rate - prev_rejection_rate, 1)
    
    # AI accuracy (mock for now - can be calculated from your data)
    ai_accuracy = 85.0
    ai_accuracy_trend = 2.5
    
    prev_active_users = len(set(r.uploaded_by for r in prev_rfps if r.uploaded_by))
    user_growth = round(((active_users - prev_active_users) / max(1, prev_active_users)) * 100, 1)
    
    # ========================================================================
    # BUILD ENHANCED RESPONSE
    # ========================================================================
    
    response = {
        "kpis": {
            "total_rfps": total_rfps,
            "rfp_growth": rfp_growth,
            "approval_rate": approval_rate,
            "approval_trend": approval_trend,
            "avg_processing_time": avg_processing_time,
            "processing_trend": processing_trend,
            "success_rate": success_rate,
            "success_trend": success_trend,
            "estimated_pipeline_value": round(estimated_pipeline_value, 2),
            "pipeline_growth": pipeline_growth,
            "avg_win_probability": avg_win_probability,
            "high_priority_count": priority_count.get("high", 0),
            "team_utilization": team_utilization
        },
        "charts": {
            "rfps_over_time": rfps_over_time,
            "status_distribution": status_distribution,
            "priority_distribution": priority_distribution,
            "win_probability_distribution": win_probability_distribution,
            "rfps_by_client": rfps_by_client,
            "processing_time_trend": processing_time_trend,
            "approval_funnel": approval_funnel
        },
        "team_performance": team_performance,
        "metrics": {
            "avg_approval_time": avg_processing_time,
            "approval_time_trend": processing_trend,
            "rejection_rate": rejection_rate,
            "rejection_trend": rejection_trend,
            "ai_accuracy": ai_accuracy,
            "ai_accuracy_trend": ai_accuracy_trend,
            "active_users": active_users,
            "user_growth": user_growth,
            "total_pipeline_value": round(estimated_pipeline_value, 2),
            "avg_team_completion": round(sum(p["completion_rate"] for p in team_performance) / len(team_performance), 1) if team_performance else 0
        }
    }
    
    return response


# ============================================================================
# ORIGINAL DASHBOARD ENDPOINT (for backward compatibility)
# ============================================================================

@router.get("/dashboard")
def get_analytics_dashboard(days: int = 30, db: Session = Depends(get_db)):
    """
    Comprehensive analytics dashboard with KPIs, charts, and metrics
    
    Args:
        days: Number of days to analyze (7, 30, 90, or 365)
    
    Returns:
        Complete analytics data structure with KPIs and chart data
    """
    
    # Get enhanced data
    enhanced = get_enhanced_dashboard(days, db)
    
    # Return only the original structure
    return {
        "kpis": {
            "total_rfps": enhanced["kpis"]["total_rfps"],
            "rfp_growth": enhanced["kpis"]["rfp_growth"],
            "approval_rate": enhanced["kpis"]["approval_rate"],
            "approval_trend": enhanced["kpis"]["approval_trend"],
            "avg_processing_time": enhanced["kpis"]["avg_processing_time"],
            "processing_trend": enhanced["kpis"]["processing_trend"],
            "success_rate": enhanced["kpis"]["success_rate"],
            "success_trend": enhanced["kpis"]["success_trend"]
        },
        "charts": {
            "rfps_over_time": enhanced["charts"]["rfps_over_time"],
            "status_distribution": enhanced["charts"]["status_distribution"],
            "rfps_by_client": enhanced["charts"]["rfps_by_client"],
            "processing_time_trend": enhanced["charts"]["processing_time_trend"],
            "approval_funnel": enhanced["charts"]["approval_funnel"]
        },
        "metrics": {
            "avg_approval_time": enhanced["metrics"]["avg_approval_time"],
            "approval_time_trend": enhanced["metrics"]["approval_time_trend"],
            "rejection_rate": enhanced["metrics"]["rejection_rate"],
            "rejection_trend": enhanced["metrics"]["rejection_trend"],
            "ai_accuracy": enhanced["metrics"]["ai_accuracy"],
            "ai_accuracy_trend": enhanced["metrics"]["ai_accuracy_trend"],
            "active_users": enhanced["metrics"]["active_users"],
            "user_growth": enhanced["metrics"]["user_growth"]
        }
    }


# ============================================================================
# ADDITIONAL ANALYTICS ENDPOINTS (Optional)
# ============================================================================

@router.get("/summary")
def get_analytics_summary(db: Session = Depends(get_db)):
    """Quick summary stats for dashboard widgets"""
    
    all_rfps = db.query(RFP).filter(RFP.is_deleted == False).all()
    
    status_counter = Counter(r.status or "Unknown" for r in all_rfps)
    
    # Priority summary
    priority_counter = Counter(r.priority.value if r.priority else "medium" for r in all_rfps)
    
    return {
        "total": len(all_rfps),
        "completed": status_counter.get("Completed", 0),
        "pending": status_counter.get("Awaiting Sales Approval", 0),
        "rejected": status_counter.get("Rejected", 0),
        "in_analysis": status_counter.get("In Analysis", 0),
        "high_priority": priority_counter.get("high", 0),
        "medium_priority": priority_counter.get("medium", 0),
        "low_priority": priority_counter.get("low", 0)
    }