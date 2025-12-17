"""
AI Orchestration Workflow using LangGraph - ENHANCED WITH AI SERVICE
Now integrates with actual AI service for intelligent RFP processing
"""

from langgraph.graph import StateGraph, END, START
from typing import TypedDict, Dict, Any
import os
import sys

# Add parent directory to path to import tools and services
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import tools (now enhanced with AI)
try:
    from tools import (
        tool_extract_metadata_from_pdf,
        tool_run_technical_analysis,
        tool_run_pricing_analysis,
        tool_generate_ai_summary
    )
    TOOLS_AVAILABLE = True
    print("✅ Tools module loaded successfully")
except ImportError as e:
    print(f"⚠️ Tools import error: {e}")
    TOOLS_AVAILABLE = False

# Try to import AI service for direct integration
try:
    from services.ai_service import ai_analyzer
    AI_ENABLED = True
    print("✅ AI Service available for direct integration")
except ImportError:
    print("⚠️ AI service not found in agent_workflow. Using tools only.")
    AI_ENABLED = False


# ============================================================================
# STATE DEFINITION (Enhanced)
# ============================================================================

class AgentState(TypedDict):
    """
    Enhanced state schema for the RFP processing workflow
    Now includes AI-generated data and quick summary
    """
    rfp_id: int
    file_path: str
    rfp_text: str
    summary: dict
    technical_analysis_result: str
    pricing_analysis_result: str
    final_response: str
    ai_summary: Dict[str, Any]  # NEW: Store AI-generated quick summary
    ai_metadata: Dict[str, Any]  # NEW: Store AI-extracted metadata


# ============================================================================
# ENHANCED WORKFLOW NODES (With AI Integration)
# ============================================================================

def start_and_summarize_node(state: AgentState) -> dict:
    """
    STEP 1: Extract metadata and create initial summary USING AI SERVICE
    Enhanced to use both tools and direct AI service
    """
    print("\n" + "=" * 70)
    print(f"🚀 STARTING ENHANCED RFP WORKFLOW - ID: {state['rfp_id']}")
    print("=" * 70)
    
    print(f"\n📄 Processing file: {state['file_path']}")
    
    ai_summary_data = None
    ai_metadata = None
    
    # Option 1: Use AI service directly for best results
    if AI_ENABLED:
        try:
            print("🤖 Using direct AI service for intelligent analysis...")
            
            # Get quick summary from AI service
            ai_summary_data = ai_analyzer.generate_quick_summary(state['file_path'])
            
            # Also extract text for later analysis
            rfp_text = ai_analyzer.extract_text_from_pdf(state['file_path'])
            
            if ai_summary_data.get("success"):
                summary_data = ai_summary_data["summary"]
                
                # Create enhanced metadata
                enhanced_metadata = {
                    "title": summary_data.get("project_title", "RFP Document"),
                    "client_name": summary_data.get("client_name", "Unknown"),
                    "submission_deadline": summary_data.get("submission_deadline", "Not specified"),
                    "estimated_budget_range": summary_data.get("estimated_budget_range", "Not specified"),
                    "project_overview": summary_data.get("project_overview", "No overview available"),
                    "urgency_level": summary_data.get("urgency_level", "Medium"),
                    "recommended_priority": summary_data.get("recommended_priority", "Medium"),
                    "key_requirements": summary_data.get("key_requirements", []),
                    "technical_scope": summary_data.get("technical_scope", "Not specified"),
                    "timeline_expectation": summary_data.get("timeline_expectation", "Not specified"),
                    "evaluation_criteria": summary_data.get("evaluation_criteria", []),
                    "ai_generated": True,
                    "ai_model_used": ai_summary_data.get("ai_model_used", "Unknown"),
                    "estimated_effort": ai_summary_data.get("estimated_effort", "Unknown")
                }
                
                print(f"\n✅ AI Summary created for: {enhanced_metadata['title']}")
                print(f"   Client: {enhanced_metadata['client_name']}")
                print(f"   Deadline: {enhanced_metadata['submission_deadline']}")
                print(f"   Priority: {enhanced_metadata['recommended_priority']} ({enhanced_metadata['urgency_level']} urgency)")
                print(f"   Estimated Effort: {enhanced_metadata['estimated_effort']}")
                
                # Store AI metadata separately
                ai_metadata = enhanced_metadata.copy()
                
                return {
                    "summary": enhanced_metadata,
                    "rfp_text": rfp_text,
                    "ai_summary": ai_summary_data,
                    "ai_metadata": ai_metadata
                }
            else:
                print(f"⚠️ AI summary failed: {ai_summary_data.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"⚠️ Direct AI service error: {e}")
    
    # Option 2: Use enhanced tools (which may use AI internally)
    if TOOLS_AVAILABLE:
        try:
            print("🔧 Using enhanced tools for metadata extraction...")
            
            # Get metadata from enhanced tool
            metadata = tool_extract_metadata_from_pdf(state['file_path'])
            
            # Try to get AI summary from tool
            ai_summary_data = tool_generate_ai_summary(state['file_path'])
            
            print(f"\n✅ Tool-based summary created for: {metadata.get('title', 'Unknown')}")
            print(f"   Client: {metadata.get('client_name', 'Unknown')}")
            
            return {
                "summary": metadata,
                "rfp_text": f"Text extracted from {state['file_path']}",
                "ai_summary": ai_summary_data,
                "ai_metadata": metadata if metadata.get('ai_extracted', False) else None
            }
            
        except Exception as e:
            print(f"⚠️ Tool error: {e}")
    
    # Option 3: Fallback to basic extraction
    print("⚠️ Using basic fallback metadata...")
    
    basic_metadata = {
        "title": f"RFP {state['rfp_id']}",
        "client_name": "Unknown",
        "submission_deadline": "Not specified",
        "ai_generated": False
    }
    
    print(f"\n📋 Basic summary created")
    
    print("\n⏸️  WORKFLOW PAUSED - Awaiting human approval...")
    print("=" * 70)
    
    return {
        "summary": basic_metadata,
        "rfp_text": f"Placeholder text for RFP {state['rfp_id']}",
        "ai_summary": {"success": False, "error": "No AI service available"},
        "ai_metadata": None
    }


def technical_analysis_node(state: AgentState) -> dict:
    """
    STEP 2A: Technical compliance analysis WITH AI ENHANCEMENT
    """
    print("\n" + "-" * 70)
    print("🔧 TECHNICAL ANALYSIS AGENT (AI-Enhanced)")
    print("-" * 70)
    
    rfp_text = state.get('rfp_text', '')
    
    # Try AI service first for technical analysis
    if AI_ENABLED and rfp_text and len(rfp_text) > 100:
        try:
            print("🤖 Using AI service for technical analysis...")
            
            # Use AI service's technical analysis
            ai_technical_result = ai_analyzer._analyze_technical(rfp_text[:4000])
            
            if isinstance(ai_technical_result, dict):
                # Format AI result into readable markdown
                technical_result = "## 🔧 Technical Compliance Analysis (AI-Powered)\n\n"
                
                # Add capabilities match if available
                if "our_capabilities_match" in ai_technical_result:
                    match_score = ai_technical_result["our_capabilities_match"]
                    technical_result += f"### Capability Match Score: {match_score}%\n\n"
                    
                    if match_score >= 80:
                        technical_result += "✅ **Excellent Match**: Most requirements align with our capabilities\n\n"
                    elif match_score >= 60:
                        technical_result += "⚠️ **Good Match**: Some gaps may need addressing\n\n"
                    else:
                        technical_result += "❌ **Poor Match**: Significant gaps identified\n\n"
                
                # Add requirements
                if "requirements" in ai_technical_result and ai_technical_result["requirements"]:
                    technical_result += "### Key Requirements Identified:\n"
                    for i, req in enumerate(ai_technical_result["requirements"][:8], 1):
                        technical_result += f"{i}. {req}\n"
                    technical_result += "\n"
                
                # Add standards
                if "technical_standards" in ai_technical_result and ai_technical_result["technical_standards"]:
                    technical_result += "### Technical Standards:\n"
                    for std in ai_technical_result["technical_standards"][:5]:
                        technical_result += f"- 📋 {std}\n"
                    technical_result += "\n"
                
                # Add risks
                if "key_risks" in ai_technical_result and ai_technical_result["key_risks"]:
                    technical_result += "### Risk Assessment:\n"
                    for risk in ai_technical_result["key_risks"][:5]:
                        technical_result += f"- ⚠️ {risk}\n"
                    technical_result += "\n"
                
                # Add gap analysis
                if "gap_analysis" in ai_technical_result and ai_technical_result["gap_analysis"]:
                    technical_result += "### Gap Analysis:\n"
                    for gap in ai_technical_result["gap_analysis"][:5]:
                        technical_result += f"- 🔍 {gap}\n"
                
                print("✅ AI-powered technical analysis completed")
                print("-" * 70)
                
                return {
                    "technical_analysis_result": technical_result
                }
                
        except Exception as e:
            print(f"⚠️ AI technical analysis failed: {e}")
    
    # Fallback to tool-based analysis
    if TOOLS_AVAILABLE:
        try:
            print("🔧 Using tool for technical analysis...")
            technical_result = tool_run_technical_analysis(rfp_text)
            
            print("✅ Tool-based technical analysis completed")
            print("-" * 70)
            
            return {
                "technical_analysis_result": technical_result
            }
        except Exception as e:
            print(f"⚠️ Tool technical analysis failed: {e}")
    
    # Ultimate fallback
    print("⚠️ Using basic technical analysis fallback...")
    
    basic_technical = """
## Technical Analysis

**Status**: Manual review required

### Next Steps:
1. Assign technical team for detailed review
2. Map requirements to our product catalog
3. Identify capability gaps
4. Develop mitigation strategies

*Note: AI analysis was not available for this document*
"""
    
    print("✅ Basic technical analysis completed")
    print("-" * 70)
    
    return {
        "technical_analysis_result": basic_technical
    }


def pricing_analysis_node(state: AgentState) -> dict:
    """
    STEP 2B: Pricing analysis WITH AI ENHANCEMENT
    """
    print("\n" + "-" * 70)
    print("💰 PRICING ANALYSIS AGENT (AI-Enhanced)")
    print("-" * 70)
    
    rfp_text = state.get('rfp_text', '')
    
    # Try to extract pricing info with AI
    if AI_ENABLED and rfp_text and len(rfp_text) > 100:
        try:
            print("🤖 Using AI for pricing insights...")
            
            # Use AI service's pricing analysis
            ai_pricing_result = ai_analyzer._analyze_pricing(rfp_text[:3000])
            
            if isinstance(ai_pricing_result, dict):
                # Create AI-enhanced pricing analysis
                pricing_insights = "## 💰 Pricing Analysis (AI-Enhanced)\n\n"
                
                # Add budget information
                if "budget_mentioned" in ai_pricing_result and ai_pricing_result["budget_mentioned"]:
                    budget_range = ai_pricing_result.get("budget_range", {})
                    if budget_range.get("min") and budget_range.get("max"):
                        pricing_insights += f"### Client Budget Range: ₹{budget_range['min']:,.0f} - ₹{budget_range['max']:,.0f}\n\n"
                
                # Add competition level
                if "competition_level" in ai_pricing_result:
                    comp_level = ai_pricing_result["competition_level"]
                    pricing_insights += f"### Competition Level: {comp_level}\n\n"
                    
                    if comp_level == "High":
                        pricing_insights += "⚠️ **High Competition**: Consider aggressive pricing or value differentiation\n\n"
                    elif comp_level == "Medium":
                        pricing_insights += "⚖️ **Moderate Competition**: Balanced pricing strategy recommended\n\n"
                    else:
                        pricing_insights += "✅ **Low Competition**: Opportunity for premium pricing\n\n"
                
                # Add pricing strategy
                if "pricing_strategy" in ai_pricing_result:
                    pricing_insights += f"### AI Recommended Strategy:\n{ai_pricing_result['pricing_strategy']}\n\n"
                
                print("✅ AI pricing insights added")
                
        except Exception as e:
            print(f"⚠️ AI pricing insights failed: {e}")
    
    # Use tool for pricing analysis (mock SKU list for now)
    if TOOLS_AVAILABLE:
        try:
            print("🔧 Using tool for pricing analysis...")
            
            # Mock SKU list - in production, this would be extracted from the RFP
            mock_sku_list = ["CU-001", "CU-002", "CU-003"]
            mock_test_requirements = "ISO compliance testing required"
            
            pricing_result = tool_run_pricing_analysis(
                mock_sku_list,
                mock_test_requirements
            )
            
            print("✅ Pricing analysis completed")
            print("-" * 70)
            
            return {
                "pricing_analysis_result": pricing_result
            }
        except Exception as e:
            print(f"⚠️ Tool pricing analysis failed: {e}")
    
    # Fallback pricing
    print("⚠️ Using basic pricing analysis fallback...")
    
    basic_pricing = """
## Pricing Analysis

**Status**: Manual pricing required

### Estimated Cost Components:
1. Product Costs: To be determined
2. Testing & Certification: To be determined
3. Services & Support: To be determined
4. Logistics & Delivery: To be determined

### Next Steps:
1. Query ERP system for current pricing
2. Calculate volume discounts
3. Factor in testing requirements
4. Prepare competitive quote

*Note: AI analysis was not available for this document*
"""
    
    print("✅ Basic pricing analysis completed")
    print("-" * 70)
    
    return {
        "pricing_analysis_result": basic_pricing
    }


def consolidate_response_node(state: AgentState) -> dict:
    """
    STEP 3: Consolidate all analyses into AI-ENHANCED final response
    """
    print("\n" + "-" * 70)
    print("📝 CONSOLIDATION AGENT (AI-Enhanced)")
    print("-" * 70)
    
    print("Combining technical and pricing analyses with AI insights...")
    
    # Extract information from state
    summary = state['summary']
    technical = state['technical_analysis_result']
    pricing = state['pricing_analysis_result']
    ai_summary = state.get('ai_summary', {})
    ai_metadata = state.get('ai_metadata', {})
    
    # Determine if we have AI-enhanced data
    has_ai_data = (ai_summary.get('success') or 
                   (ai_metadata and ai_metadata.get('ai_generated', False)))
    
    if has_ai_data:
        # Use AI-enhanced summary data
        if ai_summary.get('success'):
            ai_data = ai_summary['summary']
            key_points = ai_summary.get('key_points', [])
        else:
            ai_data = ai_metadata
            key_points = []
        
        # Build AI-enhanced document
        enhanced_document = f"""
# 📄 RFP Response Document - AI Enhanced Analysis

**Client:** {ai_data.get('client_name', summary.get('client_name', 'N/A'))}
**Project:** {ai_data.get('project_title', summary.get('title', 'N/A'))}
**Submission Deadline:** {ai_data.get('submission_deadline', summary.get('submission_deadline', 'N/A'))}
**AI Priority Assessment:** {ai_data.get('recommended_priority', 'Medium')} ({ai_data.get('urgency_level', 'Medium')} urgency)

---

## 🎯 AI-Generated Executive Summary

{ai_data.get('project_overview', 'No overview available')}

### Key Points Identified:
"""
        for point in key_points[:5]:
            enhanced_document += f"\n- {point}"
        
        # Add budget if available
        budget = ai_data.get('estimated_budget_range')
        if budget and budget != "Not specified":
            enhanced_document += f"\n\n### 💰 Budget Indicators:\n{budget}"
        
        # Add effort estimate if available
        effort = ai_summary.get('estimated_effort') if ai_summary.get('success') else ai_data.get('estimated_effort')
        if effort:
            enhanced_document += f"\n\n### ⏱️ Estimated Effort:\n{effort}"
        
        enhanced_document += f"""

---

## 🔧 Technical Analysis

{technical}

---

## 💰 Pricing Analysis

{pricing}

---

## 🚀 AI-Driven Action Plan

Based on AI analysis, we recommend the following strategy:

### 1. Priority & Timeline
- **Priority Level:** {ai_data.get('recommended_priority', 'Medium')}
- **Urgency:** {ai_data.get('urgency_level', 'Medium')}
- **Recommended Response Time:** {effort if effort else '2-3 weeks'}

### 2. Key Focus Areas
"""
        
        # Add key requirements if available
        if ai_data.get('key_requirements'):
            for i, req in enumerate(ai_data['key_requirements'][:3], 1):
                enhanced_document += f"\n- **{i}.** {req}"
        
        enhanced_document += f"""

### 3. Success Probability
- **Technical Match:** {ai_data.get('technical_match_score', 'To be assessed')}%
- **Strategic Fit:** {ai_data.get('strategic_fit', 'Good')}
- **Recommended Bid Strategy:** {ai_data.get('bid_strategy', 'Competitive')}

---

## Conclusion

This AI-enhanced proposal provides data-driven insights for optimal RFP response strategy.
The analysis combines natural language processing with domain expertise for accurate
requirement mapping and strategic positioning.

**AI Model Used:** {ai_summary.get('ai_model_used', ai_metadata.get('ai_model_used', 'Unknown'))}
**Analysis Timestamp:** {time.strftime('%Y-%m-%d %H:%M:%S')}

---
*Document generated by AI-Powered RFP Response System v3.0*
*Asian Paints RFP Automation Platform*
"""
        
        print("✅ AI-enhanced final response generated")
        print("-" * 70)
        
        return {
            "final_response": enhanced_document
        }
    
    # Original consolidation (fallback without AI)
    basic_document = f"""
# RFP Response Document

**Client:** {summary.get('client_name', 'N/A')}
**Project:** {summary.get('title', 'N/A')}
**Submission Deadline:** {summary.get('submission_deadline', 'N/A')}

---

## Executive Summary

We are pleased to submit our comprehensive response to your Request for Proposal. 
Our solution combines technical excellence with competitive pricing, backed by 
our proven track record in the industry.

---

{technical}

---

{pricing}

---

## Conclusion

We are confident in our ability to meet and exceed all requirements outlined 
in this RFP. Our team is ready to begin work immediately upon contract award.

Thank you for considering our proposal. We look forward to the opportunity 
to serve your needs.

---
*Document generated by RFP Response System*
"""
    
    print("✅ Basic final response document generated")
    print("-" * 70)
    
    return {
        "final_response": basic_document
    }


# ============================================================================
# LANGGRAPH WORKFLOW CONSTRUCTION (Same structure)
# ============================================================================

workflow = StateGraph(AgentState)

# Add all nodes to the graph
workflow.add_node("start_and_summarize", start_and_summarize_node)
workflow.add_node("technical_analysis", technical_analysis_node)
workflow.add_node("pricing_analysis", pricing_analysis_node)
workflow.add_node("consolidate_response", consolidate_response_node)

# Define workflow edges
workflow.set_entry_point("start_and_summarize")
workflow.add_edge("start_and_summarize", END)  # HITL Pause

# Edges for when workflow is resumed
workflow.add_edge("start_and_summarize", "technical_analysis")
workflow.add_edge("start_and_summarize", "pricing_analysis")
workflow.add_edge("technical_analysis", "consolidate_response")
workflow.add_edge("pricing_analysis", "consolidate_response")
workflow.add_edge("consolidate_response", END)

# Compile the graph
app = workflow.compile()


# ============================================================================
# WORKFLOW EXECUTION FUNCTIONS (Enhanced)
# ============================================================================

def run_rfp_workflow(rfp_id: int, file_path: str) -> dict:
    """
    Execute the RFP workflow until the human approval checkpoint
    Enhanced with AI service integration
    """
    print("\n" + "🌟" * 35)
    print("INITIALIZING ENHANCED RFP WORKFLOW WITH AI")
    print("🌟" * 35)
    
    # Initialize the workflow state
    initial_state = {
        "rfp_id": rfp_id,
        "file_path": file_path,
        "rfp_text": "",
        "summary": {},
        "technical_analysis_result": "",
        "pricing_analysis_result": "",
        "final_response": "",
        "ai_summary": {},
        "ai_metadata": {}
    }
    
    # Run the workflow
    result = app.invoke(initial_state)
    
    print("\n✅ Workflow paused successfully at approval checkpoint")
    print("📋 AI-enhanced summary ready for human review")
    
    # Log the type of analysis performed
    if result.get('ai_summary', {}).get('success'):
        print(f"🤖 AI Analysis: {result['ai_summary'].get('ai_model_used', 'Unknown')}")
    elif result.get('ai_metadata', {}).get('ai_generated'):
        print(f"🔧 AI-Enhanced Tool Analysis")
    else:
        print(f"⚠️ Basic Analysis (AI not available)")
    
    return result


def resume_rfp_workflow(current_state: dict) -> dict:
    """
    Resume the workflow after human approval
    Enhanced with parallel processing simulation
    """
    print("\n" + "🔄" * 35)
    print("RESUMING ENHANCED RFP WORKFLOW AFTER APPROVAL")
    print("🔄" * 35)
    
    # Import time for timing
    import time
    start_time = time.time()
    
    print("\n🔀 Running parallel analysis branches...")
    
    # Run technical analysis
    print("   🔧 Starting technical analysis...")
    current_state.update(technical_analysis_node(current_state))
    
    # Run pricing analysis
    print("   💰 Starting pricing analysis...")
    current_state.update(pricing_analysis_node(current_state))
    
    # Consolidate results
    print("   📝 Consolidating final response...")
    current_state.update(consolidate_response_node(current_state))
    
    elapsed = time.time() - start_time
    
    print("\n" + "=" * 70)
    print(f"✅ ENHANCED RFP WORKFLOW COMPLETED IN {elapsed:.1f}s")
    print("=" * 70)
    print(f"📄 Final AI-enhanced response generated for RFP ID: {current_state['rfp_id']}")
    print(f"📏 Response length: {len(current_state['final_response'])} characters")
    
    # Check if AI was used
    if current_state.get('ai_summary', {}).get('success'):
        print(f"🤖 AI Model Used: {current_state['ai_summary'].get('ai_model_used', 'Unknown')}")
    elif current_state.get('ai_metadata', {}).get('ai_generated'):
        print(f"🔧 AI-Enhanced Analysis: Yes")
    
    print("=" * 70 + "\n")
    
    return current_state


# ============================================================================
# TESTING THE ENHANCED WORKFLOW
# ============================================================================

if __name__ == "__main__":
    """
    Test the enhanced workflow with AI integration
    """
    
    print("\n" + "🧪" * 35)
    print("TESTING ENHANCED RFP WORKFLOW WITH AI INTEGRATION")
    print("🧪" * 35 + "\n")
    
    # Test the workflow
    test_rfp_id = 999
    test_file_path = "./test_rfp.pdf"  # Create a dummy PDF for testing
    
    # Create test PDF if it doesn't exist
    try:
        from fpdf import FPDF
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=12)
        pdf.cell(200, 10, txt="Test RFP Document for AI Workflow", ln=1, align="C")
        pdf.cell(200, 10, txt="Client: Test Client Corporation", ln=2, align="C")
        pdf.cell(200, 10, txt="Deadline: 2024-12-31", ln=3, align="C")
        pdf.cell(200, 10, txt="Budget: ₹50-70 lakhs", ln=4, align="C")
        pdf.cell(200, 10, txt="Requirements: ISO certification, 30-day delivery, technical support", ln=5, align="C")
        pdf.output(test_file_path)
        print(f"📄 Created test PDF: {test_file_path}")
    except:
        print(f"⚠️ Could not create test PDF, using mock path")
    
    # Phase 1: Run until approval checkpoint
    print("\nPHASE 1: Running workflow until approval checkpoint...")
    state_at_pause = run_rfp_workflow(test_rfp_id, test_file_path)
    
    print("\n" + "⏸️" * 35)
    print("SIMULATING HUMAN APPROVAL DECISION...")
    print("⏸️" * 35)
    
    # Show AI summary if available
    if state_at_pause.get('ai_summary', {}).get('success'):
        ai_data = state_at_pause['ai_summary']['summary']
        print(f"\n🤖 AI RECOMMENDATION:")
        print(f"   Project: {ai_data.get('project_title', 'Unknown')}")
        print(f"   Priority: {ai_data.get('recommended_priority', 'Medium')}")
        print(f"   Urgency: {ai_data.get('urgency_level', 'Medium')}")
        print(f"   Effort: {state_at_pause['ai_summary'].get('estimated_effort', 'Unknown')}")
    
    input("\nPress Enter to simulate APPROVAL and continue workflow...")
    
    # Phase 2: Resume after approval
    print("\nPHASE 2: Resuming workflow after approval...")
    final_state = resume_rfp_workflow(state_at_pause)
    
    # Display the final response preview
    print("\n" + "📄" * 35)
    print("FINAL RFP RESPONSE PREVIEW")
    print("📄" * 35)
    
    response = final_state['final_response']
    preview_length = min(800, len(response))
    print(response[:preview_length] + "..." if len(response) > preview_length else response)
    
    print("\n" + "✅" * 35)
    print("ENHANCED WORKFLOW TEST COMPLETE!")
    print("✅" * 35 + "\n")
    
    # Clean up test file
    import os
    if os.path.exists(test_file_path):
        os.remove(test_file_path)
        print(f"🧹 Cleaned up test file: {test_file_path}")