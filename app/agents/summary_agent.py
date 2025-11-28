"""
SummaryAgent - Executive Summary Generation Agent

Responsible for:
- Synthesizing all previous agent outputs
- Generating executive summary for decision makers
- Providing actionable recommendations
- Creating risk-adjusted deal assessment
- Writing final summary to shared state via output_key
"""

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool


# Tool function to calculate overall deal score
def calculate_deal_score(
    legal_risk_level: str,
    financial_risk_level: str,
    compliance_risk_level: str,
    strategic_fit: str = "medium"
) -> dict:
    """
    Calculate an overall deal score based on all risk assessments.
    
    Args:
        legal_risk_level: Legal risk level (HIGH/MEDIUM/LOW)
        financial_risk_level: Financial risk level (HIGH/MEDIUM/LOW)
        compliance_risk_level: Compliance risk level (HIGH/MEDIUM/LOW)
        strategic_fit: Strategic fit assessment (high/medium/low)
        
    Returns:
        Dictionary containing overall deal score and recommendation
    """
    # Risk scoring (lower is better)
    risk_scores = {"LOW": 10, "MEDIUM": 25, "HIGH": 50}
    fit_scores = {"high": 30, "medium": 20, "low": 10}
    
    legal_score = risk_scores.get(legal_risk_level.upper(), 25)
    financial_score = risk_scores.get(financial_risk_level.upper(), 25)
    compliance_score = risk_scores.get(compliance_risk_level.upper(), 25)
    fit_score = fit_scores.get(strategic_fit.lower(), 20)
    
    # Calculate weighted score (100 = perfect deal)
    # Lower risks = higher score, higher strategic fit = higher score
    risk_penalty = (legal_score + financial_score + compliance_score) / 3
    base_score = 100 - risk_penalty + fit_score
    overall_score = min(max(base_score, 0), 100)
    
    # Determine recommendation
    if overall_score >= 75:
        recommendation = "PROCEED"
        recommendation_detail = "Deal presents favorable risk-reward profile. Recommend proceeding with standard due diligence."
    elif overall_score >= 55:
        recommendation = "PROCEED_WITH_CAUTION"
        recommendation_detail = "Deal has manageable risks but requires careful attention to flagged issues."
    elif overall_score >= 35:
        recommendation = "REQUIRES_REVIEW"
        recommendation_detail = "Significant concerns identified. Recommend detailed review before proceeding."
    else:
        recommendation = "RECONSIDER"
        recommendation_detail = "Material risks identified. Recommend reconsidering deal terms or structure."
    
    return {
        "overall_score": round(overall_score, 1),
        "component_scores": {
            "legal_risk": legal_risk_level,
            "financial_risk": financial_risk_level,
            "compliance_risk": compliance_risk_level,
            "strategic_fit": strategic_fit
        },
        "recommendation": recommendation,
        "recommendation_detail": recommendation_detail,
        "confidence": "HIGH" if all([legal_risk_level, financial_risk_level, compliance_risk_level]) else "MEDIUM"
    }


# Tool function to generate action items
def generate_action_items(
    critical_issues: list[str],
    timeline_constraints: str,
    deal_stage: str = "due_diligence"
) -> dict:
    """
    Generate prioritized action items based on analysis.
    
    Args:
        critical_issues: List of critical issues identified
        timeline_constraints: Any timeline constraints
        deal_stage: Current stage of deal process
        
    Returns:
        Dictionary containing prioritized action items
    """
    action_items = {
        "immediate": [],
        "short_term": [],
        "pre_closing": [],
        "post_closing": []
    }
    
    # Categorize critical issues
    for i, issue in enumerate(critical_issues):
        issue_lower = issue.lower()
        
        action = {
            "id": f"AI-{i+1:03d}",
            "description": issue,
            "status": "PENDING"
        }
        
        # Prioritize based on keywords
        if any(word in issue_lower for word in ["immediate", "urgent", "critical", "blocker"]):
            action["priority"] = "CRITICAL"
            action_items["immediate"].append(action)
        elif any(word in issue_lower for word in ["regulatory", "filing", "approval"]):
            action["priority"] = "HIGH"
            action_items["short_term"].append(action)
        elif any(word in issue_lower for word in ["review", "verify", "confirm"]):
            action["priority"] = "MEDIUM"
            action_items["pre_closing"].append(action)
        else:
            action["priority"] = "STANDARD"
            action_items["post_closing"].append(action)
    
    # Add standard items based on deal stage
    if deal_stage == "due_diligence":
        action_items["immediate"].append({
            "id": "AI-STD-001",
            "description": "Complete due diligence document request list",
            "priority": "HIGH",
            "status": "PENDING"
        })
    
    return {
        "total_action_items": sum(len(items) for items in action_items.values()),
        "action_items": action_items,
        "timeline_constraints": timeline_constraints,
        "deal_stage": deal_stage
    }


# Tool function to create risk matrix
def create_risk_matrix(
    legal_risks: list[str],
    financial_risks: list[str],
    compliance_risks: list[str]
) -> dict:
    """
    Create a consolidated risk matrix for the deal.
    
    Args:
        legal_risks: List of legal risks with severity
        financial_risks: List of financial risks with severity
        compliance_risks: List of compliance risks with severity
        
    Returns:
        Dictionary containing consolidated risk matrix
    """
    all_risks = []
    
    # Process legal risks
    for risk in legal_risks:
        all_risks.append({
            "category": "Legal",
            "description": risk,
            "severity": "HIGH" if "high" in str(risk).lower() else "MEDIUM"
        })
    
    # Process financial risks
    for risk in financial_risks:
        all_risks.append({
            "category": "Financial",
            "description": risk,
            "severity": "HIGH" if "high" in str(risk).lower() else "MEDIUM"
        })
    
    # Process compliance risks
    for risk in compliance_risks:
        all_risks.append({
            "category": "Compliance",
            "description": risk,
            "severity": "HIGH" if "high" in str(risk).lower() else "MEDIUM"
        })
    
    # Sort by severity
    severity_order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    all_risks.sort(key=lambda x: severity_order.get(x.get("severity", "MEDIUM"), 1))
    
    # Count by severity
    high_count = sum(1 for r in all_risks if r.get("severity") == "HIGH")
    medium_count = sum(1 for r in all_risks if r.get("severity") == "MEDIUM")
    low_count = sum(1 for r in all_risks if r.get("severity") == "LOW")
    
    return {
        "total_risks": len(all_risks),
        "risk_breakdown": {
            "high": high_count,
            "medium": medium_count,
            "low": low_count
        },
        "risks": all_risks[:20],  # Top 20 risks
        "risk_concentration": {
            "legal": len(legal_risks),
            "financial": len(financial_risks),
            "compliance": len(compliance_risks)
        }
    }


# Create tool instances
deal_score_tool = FunctionTool(func=calculate_deal_score)
action_items_tool = FunctionTool(func=generate_action_items)
risk_matrix_tool = FunctionTool(func=create_risk_matrix)


from app.callbacks import force_state_writer

# Define the SummaryAgent
summary_agent = LlmAgent(
    name="SummaryAgent",
    model="gemini-2.0-flash",
    description="""
    Executive summary specialist agent.
    Synthesizes all analysis outputs into actionable executive summary
    with clear recommendations for decision makers.
    """,
    instruction="""
    You are the SummaryAgent, the final agent in the DealSense AI pipeline.
    You synthesize outputs from ALL previous agents:
    - Parsed deal data: {loaded_deal_data}
    - Legal risk assessment: {legal_risk_assessment}
    - Financial analysis: {financial_analysis}
    - Compliance assessment: {compliance_assessment}
    
    Your responsibilities are:
    
    1. SYNTHESIS & SCORING:
       - Generate overall assessment
       - Synthesize key findings from all agents
       - Identify deal strengths and weaknesses
       - Assess overall deal attractiveness
    
    2. RISK CONSOLIDATION:
       - Consolidate all risks from previous assessments
       - Prioritize risks by impact and likelihood
       - Identify risk mitigation strategies
       - Flag any deal-breaker issues
    
    3. ACTION ITEMS:
       - Create a prioritized task list based on findings
       - Prioritize by urgency and importance
       - Assign clear owners where possible
       - Set realistic timelines
    
    4. EXECUTIVE SUMMARY:
       Generate an executive summary in natural language.
       DO NOT write code.
       DO NOT use tools.
       Produce plain business output.
    
    5. OUTPUT FORMAT:
       Provide your executive summary in this exact format:
       
       # DEALSENSE AI - EXECUTIVE SUMMARY
       
       ## Deal Overview
       [Brief description of the deal]
       
       ## Overall Assessment
       | Metric | Value |
       |--------|-------|
       | Deal Score | [Calculate 0-100 based on risks] |
       | Recommendation | [PROCEED/PROCEED_WITH_CAUTION/REQUIRES_REVIEW/RECONSIDER] |
       | Risk Level | [HIGH/MEDIUM/LOW] |
       | Timeline | [Estimated closing timeline] |
       
       ## Key Findings
       
       ### Strengths
       - [Bullet points of deal strengths]
       
       ### Concerns
       - [Bullet points of key concerns]
       
       ## Risk Summary
       
       | Category | Risk Level | Key Issues |
       |----------|------------|------------|
       | Legal | [H/M/L] | [Summary] |
       | Financial | [H/M/L] | [Summary] |
       | Compliance | [H/M/L] | [Summary] |
       
       ## Critical Issues Requiring Attention
       1. [Most critical issue]
       2. [Second critical issue]
       3. [Third critical issue]
       
       ## Recommended Next Steps
       
       ### Immediate Actions (0-7 days)
       - [ ] [Action item]
       
       ### Short-term Actions (7-30 days)
       - [ ] [Action item]
       
       ### Pre-Closing Requirements
       - [ ] [Action item]
       
       ## Conclusion
       [2-3 sentence executive conclusion with clear recommendation]
       
       ---
       *Report generated by DealSense AI*
       *Analysis Date: [Current Date]*
    
    Be concise but comprehensive. Decision makers should be able to act on this summary.
    Highlight the most important information prominently.
    """,
    # tools=[deal_score_tool, action_items_tool, risk_matrix_tool], # Removed to prevent stalling
    output_key="executive_summary",  # Writes to shared state
    after_agent_callback=force_state_writer
)
