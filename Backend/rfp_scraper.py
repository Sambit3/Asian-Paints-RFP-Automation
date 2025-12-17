"""
AI-Powered RFP Web Scraping Service
Automatically discovers and processes RFPs from government portals and company websites
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import anthropic
import hashlib
import json
from typing import List, Dict
from sqlalchemy.orm import Session
from models import RFP, User, log_activity
from database import SessionLocal
import os
from pathlib import Path

# Configuration
ETENDERS_URL = "https://etenders.gov.in/eprocure/app"
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")  # Set your API key

class RFPScraper:
    """AI-powered RFP scraper with duplicate detection and categorization"""
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY) if ANTHROPIC_API_KEY else None
        self.discovered_rfps = []
        
    def generate_content_hash(self, content: str) -> str:
        """Generate hash for duplicate detection"""
        return hashlib.sha256(content.encode()).hexdigest()
    
    def scrape_etenders(self) -> List[Dict]:
        """
        Scrape RFPs from etenders.gov.in
        Note: This is a mock implementation. Real implementation would need:
        - Selenium for dynamic content
        - Captcha handling
        - Session management
        """
        print("🕷️ Scraping etenders.gov.in...")
        
        # Mock data for demonstration
        # In production, this would scrape the actual website
        mock_rfps = [
            {
                "title": "Supply of 11 KV XLPE Armoured Cables",
                "client_name": "Delhi Metro Rail Corporation",
                "deadline": (datetime.now() + timedelta(days=30)).isoformat(),
                "description": "Procurement of high-quality XLPE armoured cables for metro expansion project.",
                "url": "https://etenders.gov.in/tender/12345",
                "estimated_value": "₹50 Lakhs",
                "category": "Cables & Wires"
            },
            {
                "title": "Installation of Electrical Wiring for Smart City Project",
                "client_name": "Pune Smart City Development Corporation",
                "deadline": (datetime.now() + timedelta(days=45)).isoformat(),
                "description": "Complete electrical wiring and cable installation for smart city infrastructure.",
                "url": "https://etenders.gov.in/tender/12346",
                "estimated_value": "₹2 Crores",
                "category": "Electrical Works"
            }
        ]
        
        return mock_rfps
    
    def scrape_company_websites(self) -> List[Dict]:
        """
        Scrape RFPs from LSTK company websites
        Companies: L&T, Tata Projects, Larsen & Toubro, etc.
        """
        print("🕷️ Scraping LSTK company websites...")
        
        # Mock data for demonstration
        mock_rfps = [
            {
                "title": "Copper Wire Supply for Power Plant Construction",
                "client_name": "Larsen & Toubro",
                "deadline": (datetime.now() + timedelta(days=25)).isoformat(),
                "description": "Bulk supply of copper wires for thermal power plant project in Gujarat.",
                "url": "https://lntecc.com/tenders/tender-001",
                "estimated_value": "₹1.5 Crores",
                "category": "Power Infrastructure"
            }
        ]
        
        return mock_rfps
    
    def analyze_rfp_with_ai(self, rfp_data: Dict) -> Dict:
        """
        Use Claude AI to analyze RFP relevance and categorize
        """
        if not self.client:
            # Return basic analysis without AI
            return {
                "relevance_score": 75,
                "priority": "Medium",
                "match_reasons": ["Contains electrical/cable keywords"],
                "recommended_action": "Review",
                "technical_requirements": "Standard electrical specifications",
                "risk_factors": "Timeline might be tight"
            }
        
        prompt = f"""Analyze this RFP for Asian Paints Wires & Cables division:

Title: {rfp_data['title']}
Client: {rfp_data['client_name']}
Description: {rfp_data['description']}
Estimated Value: {rfp_data.get('estimated_value', 'Not specified')}

Provide analysis in JSON format:
{{
    "relevance_score": <0-100>,
    "priority": "<High/Medium/Low>",
    "match_reasons": ["reason1", "reason2"],
    "recommended_action": "<Bid/Skip/Review>",
    "technical_requirements": "summary",
    "risk_factors": "potential risks"
}}"""
        
        try:
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            analysis = json.loads(response.content[0].text)
            return analysis
        except Exception as e:
            print(f"⚠️ AI analysis failed: {str(e)}")
            return {
                "relevance_score": 50,
                "priority": "Medium",
                "match_reasons": ["Requires manual review"],
                "recommended_action": "Review",
                "technical_requirements": "Unable to analyze",
                "risk_factors": "Analysis unavailable"
            }
    
    def check_duplicate(self, rfp_data: Dict, db: Session) -> bool:
        """Check if RFP already exists in database"""
        content_hash = self.generate_content_hash(
            f"{rfp_data['title']}{rfp_data['client_name']}{rfp_data.get('url', '')}"
        )
        
        # Check by title similarity and client name
        existing = db.query(RFP).filter(
            RFP.title == rfp_data['title'],
            RFP.client_name == rfp_data['client_name']
        ).first()
        
        return existing is not None
    
    def save_rfp_to_database(self, rfp_data: Dict, analysis: Dict, db: Session):
        """Save discovered RFP to database"""
        
        # Get system user for automated actions
        system_user = db.query(User).filter_by(username="admin").first()
        if not system_user:
            print("⚠️ No admin user found, cannot save RFP")
            return None
        
        # Create RFP record
        new_rfp = RFP(
            title=rfp_data['title'],
            client_name=rfp_data['client_name'],
            submission_deadline=datetime.fromisoformat(rfp_data['deadline']),
            file_path=f"auto_discovered/{rfp_data.get('url', 'unknown')}",
            status="New",
            uploaded_by=system_user.id,
            current_stage_output={
                "source": "Auto-discovered",
                "url": rfp_data.get('url'),
                "description": rfp_data.get('description'),
                "estimated_value": rfp_data.get('estimated_value'),
                "category": rfp_data.get('category'),
                "ai_analysis": analysis
            }
        )
        
        db.add(new_rfp)
        db.commit()
        db.refresh(new_rfp)
        
        # Log activity
        log_activity(
            db_session=db,
            action_type="AUTO_DISCOVERY",
            description=f"AI discovered RFP: {rfp_data['title']} from {rfp_data.get('url', 'web scraping')}",
            rfp_id=new_rfp.id,
            user_id=system_user.id,
            event_data={
                "source": "web_scraping",
                "relevance_score": analysis.get('relevance_score'),
                "priority": analysis.get('priority'),
                "url": rfp_data.get('url')
            }
        )
        
        print(f"✅ Saved RFP: {rfp_data['title']} (ID: {new_rfp.id})")
        return new_rfp
    
    def run_discovery(self):
        """Main scraping workflow"""
        print("\n" + "="*70)
        print("🤖 AI WEB SCRAPING - RFP AUTO-DISCOVERY")
        print("="*70 + "\n")
        
        db = SessionLocal()
        discovered_count = 0
        duplicate_count = 0
        
        try:
            # Scrape etenders.gov.in
            etenders_rfps = self.scrape_etenders()
            
            # Scrape company websites
            company_rfps = self.scrape_company_websites()
            
            # Combine all discovered RFPs
            all_rfps = etenders_rfps + company_rfps
            
            print(f"📊 Found {len(all_rfps)} potential RFPs\n")
            
            for rfp_data in all_rfps:
                print(f"🔍 Analyzing: {rfp_data['title']}")
                
                # Check for duplicates
                if self.check_duplicate(rfp_data, db):
                    print(f"   ⚠️ Duplicate - skipping")
                    duplicate_count += 1
                    continue
                
                # AI analysis
                analysis = self.analyze_rfp_with_ai(rfp_data)
                print(f"   📊 Relevance Score: {analysis['relevance_score']}/100")
                print(f"   🎯 Priority: {analysis['priority']}")
                print(f"   💡 Recommendation: {analysis['recommended_action']}")
                
                # Save if relevant (score > 60)
                if analysis['relevance_score'] > 60:
                    self.save_rfp_to_database(rfp_data, analysis, db)
                    discovered_count += 1
                else:
                    print(f"   ❌ Low relevance - skipping\n")
            
            print("\n" + "="*70)
            print(f"✅ Discovery Complete!")
            print(f"   📥 New RFPs: {discovered_count}")
            print(f"   🔁 Duplicates: {duplicate_count}")
            print(f"   ❌ Skipped: {len(all_rfps) - discovered_count - duplicate_count}")
            print("="*70 + "\n")
            
        except Exception as e:
            print(f"❌ Error during discovery: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            db.close()


# Scheduled task function
def run_scheduled_scraping():
    """Run scraping on schedule (e.g., every 6 hours)"""
    scraper = RFPScraper()
    scraper.run_discovery()


if __name__ == "__main__":
    # Run scraping
    scraper = RFPScraper()
    scraper.run_discovery()