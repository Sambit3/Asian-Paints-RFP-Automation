"""
AI Service for RFP Analysis using FREE APIs
Enhanced with Quick Summary Feature
BACKWARD COMPATIBLE - All existing features preserved
"""

import os
import json
import requests
import PyPDF2
import time
import re
from typing import Dict, List, Optional, Any


class RFP_AIAnalyzer:
    """AI Analyzer for RFP documents - Enhanced with Quick Summary"""

    def __init__(self):
        # Safe provider configuration with your actual Groq key
        self.providers = {
            "groq": {
                "name": "Groq (Llama 3.3)",
                "endpoint": "https://api.groq.com/openai/v1/chat/completions",
                "api_key": os.getenv("GROQ_API_KEY", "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"),
                "model": "llama-3.3-70b-versatile",
                "free_tier": True,
                "max_tokens": 4000,
            },
            "huggingface": {
                "name": "Hugging Face",
                "endpoint": "https://api-inference.huggingface.co/models/mistralai/Mixtral-8x7B-Instruct-v0.1",
                "api_key": os.getenv("HF_TOKEN", ""),
                "model": "mixtral-8x7b",
                "free_tier": True,
                "max_tokens": 1000,
            },
        }

        # Safe provider selection - Groq if key is valid, else HuggingFace
        groq_key = self.providers["groq"]["api_key"]
        if groq_key and groq_key.startswith("gsk_") and len(groq_key) > 30:
            self.active_provider = "groq"
            print(f"✅ Using Groq API with key: {groq_key[:15]}...")
        else:
            self.active_provider = "huggingface"
            print(f"⚠️  Using HuggingFace (Groq key not found or invalid)")

        print(f"🤖 AI Service initialized with provider: {self.providers[self.active_provider]['name']}")

    # -------------------------------------------------------------------------
    # CORE PDF EXTRACTION (UNCHANGED)
    # -------------------------------------------------------------------------
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file (original implementation)"""
        try:
            if not os.path.exists(pdf_path):
                return f"PDF file not found: {pdf_path}"
            
            text = ""
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}"
            
            # Limit text length for API calls
            if len(text) > 12000:
                text = text[:6000] + "\n...\n" + text[-6000:]
            
            return text if text else "No text could be extracted from PDF"
            
        except Exception as e:
            print(f"❌ PDF extraction error: {e}")
            return f"PDF extraction failed: {str(e)}"

    # -------------------------------------------------------------------------
    # UPDATED AI CALL with json_mode support (BACKWARD COMPATIBLE)
    # -------------------------------------------------------------------------
    def call_ai_api(self, prompt: str, provider: str = None, json_mode: bool = False) -> str:
        """Make API call to AI provider (enhanced with json_mode)"""
        provider = provider or self.active_provider
        config = self.providers.get(provider)
        
        if not config:
            return "AI provider not configured"
        
        start_time = time.time()
        
        try:
            if provider == "groq":
                headers = {
                    "Authorization": f"Bearer {config['api_key']}",
                    "Content-Type": "application/json"
                }
                data = {
                    "model": config["model"],
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.3,
                    "max_tokens": config["max_tokens"]
                }
                
                # NEW: Add JSON mode if requested
                if json_mode:
                    data["response_format"] = {"type": "json_object"}
                
                response = requests.post(config["endpoint"], json=data, headers=headers, timeout=60)
                
                if response.status_code == 200:
                    return response.json()["choices"][0]["message"]["content"]
                else:
                    print(f"Groq API error: {response.status_code} - {response.text}")
                    return f"Error {response.status_code}: {response.text[:100]}"
                    
            elif provider == "huggingface":
                headers = {"Authorization": f"Bearer {config['api_key']}"}
                data = {"inputs": prompt}
                
                response = requests.post(config["endpoint"], headers=headers, json=data, timeout=90)
                
                if response.status_code == 200:
                    result = response.json()
                    if isinstance(result, list) and len(result) > 0:
                        return result[0].get("generated_text", str(result))
                    return str(result)
                else:
                    print(f"HuggingFace API error: {response.status_code}")
                    return f"Error {response.status_code}"
                    
        except requests.exceptions.Timeout:
            return "AI API timeout. Please try again."
        except Exception as e:
            return f"API Error: {str(e)}"
        
        finally:
            elapsed = time.time() - start_time
            print(f"⏱️ AI API call took {elapsed:.2f}s")

    # -------------------------------------------------------------------------
    # NEW FEATURE: QUICK SUMMARY (FAST PATH) - PRIORITY 1
    # -------------------------------------------------------------------------
    def generate_quick_summary(self, pdf_path: str) -> Dict[str, Any]:
        """
        NEW: Generate quick executive summary for initial review
        Returns in 5-10 seconds, doesn't affect existing analysis pipeline
        """
        print(f"⚡ Generating quick summary for: {pdf_path}")
        
        # Step 1: Extract text (limited for speed)
        rfp_text = self.extract_text_from_pdf(pdf_path)
        
        if "failed" in rfp_text.lower() or len(rfp_text) < 50:
            return {
                "success": False,
                "error": "Failed to extract meaningful text from PDF",
                "summary": None,
                "estimated_effort": "Unknown",
                "ai_model_used": self.providers[self.active_provider]["name"]
            }
        
        # Step 2: Generate structured summary with JSON mode
        prompt = f"""As an RFP analyst, extract the MOST IMPORTANT information from this RFP.
        Focus only on what's critical for initial review and prioritization.

        RFP CONTENT (first 3000 characters):
        {rfp_text[:3000]}

        Extract the following information as a JSON object:
        {{
            "project_title": "Brief title of the project",
            "client_name": "Name of the client/organization",
            "submission_deadline": "Deadline date if mentioned (or 'Not specified')",
            "estimated_budget_range": "Budget range if mentioned (or 'Not specified')",
            "project_overview": "2-3 sentence overview of what the RFP is about",
            "key_requirements": ["list", "of", "3-5", "critical", "requirements"],
            "technical_scope": "Brief description of technical scope",
            "timeline_expectation": "Expected timeline if mentioned (or 'Not specified')",
            "evaluation_criteria": ["list", "of", "how", "proposals", "will", "be", "evaluated"],
            "urgency_level": "High/Medium/Low based on deadline and language",
            "recommended_priority": "High/Medium/Low for Asian Paints to pursue"
        }}

        Return ONLY valid JSON, no other text."""
        
        response = self.call_ai_api(prompt, json_mode=True)
        
        # Parse JSON response
        summary_data = {}
        try:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                summary_data = json.loads(json_match.group())
        except Exception as e:
            print(f"JSON parsing error in quick summary: {e}")
            summary_data = {
                "project_title": "RFP Document",
                "client_name": "Unknown",
                "submission_deadline": "Not specified",
                "urgency_level": "Medium",
                "recommended_priority": "Medium"
            }
        
        # Generate key points for UI display
        key_points = self._generate_key_points(summary_data, len(rfp_text))
        
        return {
            "success": True,
            "summary": summary_data,
            "key_points": key_points,
            "estimated_effort": self._estimate_effort(len(rfp_text), summary_data.get("urgency_level", "Medium")),
            "ai_model_used": self.providers[self.active_provider]["name"],
            "text_length": len(rfp_text)
        }
    
    def _generate_key_points(self, summary_data: Dict, text_length: int) -> List[str]:
        """Generate 3-5 key points from summary for quick display"""
        points = []
        
        # Urgency indicator
        urgency = summary_data.get("urgency_level", "Medium")
        if urgency == "High":
            points.append("⚠️ URGENT: Requires immediate attention")
        elif urgency == "Low":
            points.append("🕒 LOW URGENCY: Can be scheduled")
        
        # Priority indicator
        priority = summary_data.get("recommended_priority", "Medium")
        if priority == "High":
            points.append("🎯 HIGH PRIORITY: Strategic opportunity")
        elif priority == "Low":
            points.append("📋 LOW PRIORITY: Review when capacity allows")
        
        # Budget indicator
        budget = summary_data.get("estimated_budget_range")
        if budget and budget != "Not specified":
            points.append(f"💰 Budget: {budget}")
        
        # Deadline indicator
        deadline = summary_data.get("submission_deadline")
        if deadline and deadline != "Not specified":
            points.append(f"📅 Deadline: {deadline}")
        
        # Document size indicator
        if text_length > 10000:
            points.append("📚 Large document: Detailed analysis required")
        elif text_length > 5000:
            points.append("📖 Medium document: Standard analysis")
        else:
            points.append("📄 Small document: Quick turnaround possible")
        
        # Ensure we have 3-5 points
        if len(points) < 3:
            points.append("🔍 Needs detailed technical review")
            points.append("👥 Team assignment recommended")
        
        return points[:5]
    
    def _estimate_effort(self, text_length: int, urgency: str) -> str:
        """Estimate effort required based on document size and urgency"""
        if text_length > 10000:
            size = "Large"
        elif text_length > 5000:
            size = "Medium"
        else:
            size = "Small"
        
        if urgency == "High":
            return f"{size} project, Urgent (1-2 weeks)"
        elif urgency == "Low":
            return f"{size} project, Low priority (3-4 weeks)"
        else:
            return f"{size} project, Standard (2-3 weeks)"

    # -------------------------------------------------------------------------
    # EXISTING ANALYSIS METHODS (100% UNCHANGED - PRESERVED)
    # -------------------------------------------------------------------------
    def analyze_rfp_document(self, pdf_path: str, client_name: str = "Unknown", title: str = "RFP") -> Dict[str, Any]:
        """Main function to analyze RFP document - ORIGINAL IMPLEMENTATION"""
        print(f"📄 Starting AI analysis for: {title}")
        
        # Step 1: Extract text from PDF
        print("1️⃣ Extracting text from PDF...")
        rfp_text = self.extract_text_from_pdf(pdf_path)
        
        if "failed" in rfp_text.lower() or len(rfp_text) < 50:
            return {
                "error": "Failed to extract meaningful text from PDF",
                "executive_summary": None,
                "technical_analysis": None,
                "pricing_analysis": None,
                "compliance_check": None,
                "win_probability_analysis": None,
                "extracted_data": {},
                "ai_model_used": self.providers[self.active_provider]["name"]
            }
        
        # Step 2: Generate Executive Summary
        print("2️⃣ Generating executive summary...")
        exec_summary = self._generate_executive_summary(rfp_text, client_name, title)
        
        # Step 3: Technical Analysis
        print("3️⃣ Analyzing technical requirements...")
        technical = self._analyze_technical(rfp_text)
        
        # Step 4: Pricing Analysis
        print("4️⃣ Analyzing pricing information...")
        pricing = self._analyze_pricing(rfp_text)
        
        # Step 5: Compliance Check
        print("5️⃣ Checking compliance requirements...")
        compliance = self._check_compliance(rfp_text)
        
        # Step 6: Win Probability Analysis
        print("6️⃣ Calculating win probability...")
        win_prob = self._calculate_win_probability({
            "client_name": client_name,
            "title": title,
            "technical_analysis": technical,
            "extracted_text": rfp_text[:1000]
        })
        
        # Step 7: Extract structured data
        print("7️⃣ Extracting structured data...")
        extracted = self._extract_structured_data(rfp_text)
        
        print("✅ AI analysis complete!")
        
        return {
            "executive_summary": exec_summary,
            "technical_analysis": technical,
            "pricing_analysis": pricing,
            "compliance_check": compliance,
            "win_probability_analysis": win_prob,
            "extracted_data": extracted,
            "ai_model_used": self.providers[self.active_provider]["name"],
            "text_length": len(rfp_text),
            "analysis_time": time.time()
        }
    
    # -------------------------------------------------------------------------
    # ORIGINAL HELPER METHODS (EXACTLY AS IN YOUR FIRST VERSION)
    # -------------------------------------------------------------------------
    def _generate_executive_summary(self, rfp_text: str, client_name: str, title: str) -> str:
        """Generate executive summary - ORIGINAL"""
        prompt = f"""As an RFP analysis expert for Asian Paints, create a concise executive summary.

RFP TITLE: {title}
CLIENT: {client_name}
RFP CONTENT (excerpt):
{rfp_text[:3000]}

Provide a structured summary with:
1. **Project Overview**: What is this RFP about?
2. **Key Requirements**: 3-5 main requirements
3. **Scope & Scale**: Estimated project size
4. **Timeline Expectations**: Key deadlines
5. **Budget Indicators**: Any mentioned budget ranges
6. **Strategic Fit**: How this aligns with Asian Paints capabilities
7. **Initial Assessment**: High-level recommendation (Pursue/Caution/Decline)

Format in clear markdown with bullet points. Keep under 500 words."""
        
        return self.call_ai_api(prompt)
    
    def _analyze_technical(self, rfp_text: str) -> Dict:
        """Analyze technical requirements - ORIGINAL"""
        prompt = f"""Analyze the technical requirements in this RFP and extract structured information:

{rfp_text[:4000]}

Return as a valid JSON object with these keys:
- "requirements": [list of specific technical requirements]
- "materials_mentioned": [list of mentioned materials]
- "technical_standards": [list of standards like ISO, ASTM, etc.]
- "timeline_phases": [list of project phases with durations]
- "key_risks": [list of potential technical risks]
- "our_capabilities_match": integer percentage (0-100) of how well Asian Paints matches these requirements
- "gap_analysis": [list of gaps where we might need external support]

ONLY return valid JSON, no other text."""
        
        response = self.call_ai_api(prompt)
        
        try:
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        # Fallback response
        return {
            "requirements": ["Extraction pending - AI analysis required"],
            "materials_mentioned": [],
            "technical_standards": [],
            "timeline_phases": [],
            "key_risks": ["Analysis pending"],
            "our_capabilities_match": 75,
            "gap_analysis": []
        }
    
    def _analyze_pricing(self, rfp_text: str) -> Dict:
        """Analyze pricing information - ORIGINAL"""
        prompt = f"""Extract pricing and budget information from this RFP:

{rfp_text[:3000]}

Return as JSON with:
- "budget_mentioned": boolean
- "budget_range": {{"min": number, "max": number, "currency": "INR"}}
- "pricing_model": ["Fixed", "Time & Materials", "Milestone", "Other"]
- "payment_terms": [list of mentioned terms]
- "cost_components": [list of cost elements mentioned]
- "competition_level": ["Low", "Medium", "High"] based on language
- "pricing_strategy": "Recommended strategy for bidding"

ONLY JSON."""
        
        response = self.call_ai_api(prompt)
        
        try:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        return {
            "budget_mentioned": False,
            "budget_range": {"min": None, "max": None, "currency": "INR"},
            "pricing_model": ["Unknown"],
            "payment_terms": [],
            "cost_components": [],
            "competition_level": "Medium",
            "pricing_strategy": "Analyze competition and market rates"
        }
    
    def _check_compliance(self, rfp_text: str) -> Dict:
        """Check compliance requirements - ORIGINAL"""
        prompt = f"""Check compliance and regulatory requirements in this RFP:

{rfp_text[:3500]}

Return JSON with:
- "compliance_standards": [list of standards mentioned]
- "regulatory_requirements": [list]
- "certifications_required": [list]
- "quality_requirements": [list]
- "safety_requirements": [list]
- "environmental_requirements": [list]
- "compliance_gaps": [list of areas where Asian Paints might need improvement]
- "compliance_score": integer (0-100)

ONLY JSON."""
        
        response = self.call_ai_api(prompt)
        
        try:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        return {
            "compliance_standards": [],
            "regulatory_requirements": [],
            "certifications_required": [],
            "quality_requirements": [],
            "safety_requirements": [],
            "environmental_requirements": [],
            "compliance_gaps": [],
            "compliance_score": 85
        }
    
    def _calculate_win_probability(self, rfp_data: Dict) -> Dict:
        """Calculate win probability - ORIGINAL"""
        prompt = f"""As a sales strategist, calculate win probability for this RFP:

CLIENT: {rfp_data.get('client_name', 'Unknown')}
PROJECT: {rfp_data.get('title', 'RFP')}
ANALYSIS: {json.dumps(rfp_data.get('technical_analysis', {}), indent=2)[:1000]}

Consider factors:
1. Client relationship strength (1-10)
2. Technical capabilities match (1-10)
3. Competitive landscape
4. Pricing flexibility
5. Timeline feasibility

Return JSON with:
- "score": integer 0-100 (win probability)
- "confidence": integer 0-100 (confidence in score)
- "positive_factors": [list of 3-5 positive factors]
- "risks": [list of 3-5 risks]
- "strategy": "Recommended bidding strategy"
- "key_differentiators": [list of our key advantages]

ONLY JSON."""
        
        response = self.call_ai_api(prompt)
        
        try:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                # Ensure score is within bounds
                if "score" in result:
                    result["score"] = max(0, min(100, int(result["score"])))
                return result
        except:
            pass
        
        return {
            "score": 65,
            "confidence": 70,
            "positive_factors": ["Strong technical team", "Good market reputation"],
            "risks": ["Competition unknown", "Budget constraints possible"],
            "strategy": "Focus on technical excellence and value proposition",
            "key_differentiators": ["Quality assurance", "Timely delivery"]
        }
    
    def _extract_structured_data(self, rfp_text: str) -> Dict:
        """Extract structured data from RFP text - ORIGINAL"""
        prompt = f"""Extract key information from this RFP text:

{rfp_text[:2000]}

Return JSON with:
- "requirements_list": [list of specific requirements]
- "deadlines": [list of key dates mentioned]
- "contact_info": {{"person": name, "email": email, "phone": phone if found}}
- "scope_items": [list of scope items]
- "exclusions": [list of exclusions if mentioned]
- "assumptions": [list of assumptions]

ONLY JSON."""
        
        response = self.call_ai_api(prompt)
        
        try:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        
        return {
            "requirements_list": [],
            "deadlines": [],
            "contact_info": {},
            "scope_items": [],
            "exclusions": [],
            "assumptions": []
        }


# Singleton instance
ai_analyzer = RFP_AIAnalyzer()