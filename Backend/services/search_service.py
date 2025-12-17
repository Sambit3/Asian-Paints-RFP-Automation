from sqlalchemy import or_, and_
from sqlalchemy.orm import Session
from models import RFP, User
from datetime import datetime
from typing import List, Tuple

class SearchService:
    def __init__(self, db: Session):
        self.db = db

    def advanced_search(
        self,
        query: str = '',
        client_name: str = None,
        status: str = None,
        owner_id: int = None,
        date_from: datetime = None,
        date_to: datetime = None,
        skip: int = 0,
        limit: int = 20
    ) -> Tuple[List[RFP], int]:
        """Perform advanced search with filters"""
        
        q = self.db.query(RFP).filter(RFP.is_deleted == False)
        
        # Full-text search
        if query and query.strip():
            search_term = f"%{query.strip()}%"
            q = q.filter(
                or_(
                    RFP.title.ilike(search_term),
                    RFP.client_name.ilike(search_term),
                    RFP.current_stage_output.contains(query)  # JSON search
                )
            )
        
        # Filter by client
        if client_name:
            q = q.filter(RFP.client_name.ilike(f"%{client_name}%"))
        
        # Filter by status
        if status:
            q = q.filter(RFP.status == status)
        
        # Filter by owner
        if owner_id:
            q = q.filter(RFP.uploaded_by == owner_id)
        
        # Date range
        if date_from:
            q = q.filter(RFP.uploaded_at >= date_from)
        if date_to:
            q = q.filter(RFP.uploaded_at <= date_to)
        
        total_count = q.count()
        results = q.order_by(RFP.uploaded_at.desc()).offset(skip).limit(limit).all()
        
        return results, total_count

    def get_search_filters(self):
        """Get available filter options"""
        statuses = self.db.query(RFP.status).distinct().filter(
            RFP.is_deleted == False
        ).all()
        
        users = self.db.query(User.id, User.full_name).filter(
            User.is_active == True
        ).all()
        
        return {
            "statuses": [s[0] for s in statuses if s[0]],
            "users": [{"id": u[0], "name": u[1]} for u in users]
        }
    
    def get_suggestions(self, query: str, limit: int = 5) -> List[str]:
        """Get autocomplete suggestions"""
        if len(query.strip()) < 2:
            return []
        
        suggestions = self.db.query(RFP.title).filter(
            RFP.title.ilike(f"%{query}%"),
            RFP.is_deleted == False
        ).distinct().limit(limit).all()
        
        return [s[0] for s in suggestions]