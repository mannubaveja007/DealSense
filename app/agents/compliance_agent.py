"""
ComplianceAgent - Regulatory Compliance Agent

Responsible for:
- Checking regulatory compliance requirements
- Identifying required approvals and filings
- Assessing antitrust implications
- Evaluating industry-specific regulations
- Writing compliance assessment to shared state via output_key
"""

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool


# Tool function to check regulatory requirements
def check_regulatory_requirements(
    deal_value: float,
    industry: str,
    jurisdictions: list[str],
    is_cross_border: bool = False
) -> dict:
    """
    Check regulatory filing and approval requirements.
    
    Args:
        deal_value: Total deal value in USD
        industry: Industry sector of the deal
        jurisdictions: List of relevant jurisdictions
        is_cross_border: Whether deal crosses international borders
        
    Returns:
        Dictionary containing regulatory requirements
    """
    requirements = []
    
    # HSR Act filing (US)
    if "us" in [j.lower() for j in jurisdictions] or "united states" in [j.lower() for j in jurisdictions]:
        if deal_value >= 119500000:  # 2024 HSR threshold
            requirements.append({
                "regulation": "Hart-Scott-Rodino (HSR) Act",
                "jurisdiction": "United States",
                "type": "FILING_REQUIRED",
                "threshold": "$119.5M",
                "timeline": "30-day waiting period",
                "description": "Pre-merger notification filing required with FTC and DOJ"
            })
    
    # EU Merger Regulation
    eu_jurisdictions = ["eu", "european union", "germany", "france", "netherlands", "spain", "italy"]
    if any(j.lower() in eu_jurisdictions for j in jurisdictions):
        if deal_value >= 250000000:
            requirements.append({
                "regulation": "EU Merger Regulation",
                "jurisdiction": "European Union",
                "type": "FILING_REQUIRED",
                "threshold": "€250M combined turnover",
                "timeline": "25 working days Phase I",
                "description": "Notification to European Commission may be required"
            })
    
    # Industry-specific requirements
    regulated_industries = {
        "financial_services": {
            "regulation": "Financial Services Regulatory Approval",
            "description": "Bank/insurance regulator approval may be required",
            "timeline": "60-120 days typical"
        },
        "healthcare": {
            "regulation": "Healthcare Regulatory Review",
            "description": "State licensing and certificate of need reviews",
            "timeline": "90-180 days typical"
        },
        "telecommunications": {
            "regulation": "FCC/Telecom Authority Approval",
            "description": "Communications regulator approval required",
            "timeline": "180+ days typical"
        },
        "defense": {
            "regulation": "CFIUS Review",
            "description": "National security review required for foreign investment",
            "timeline": "45-90 days"
        },
        "energy": {
            "regulation": "FERC/Energy Regulatory Approval",
            "description": "Energy regulator review and approval",
            "timeline": "120-180 days typical"
        }
    }
    
    industry_lower = industry.lower()
    if industry_lower in regulated_industries:
        reg = regulated_industries[industry_lower]
        requirements.append({
            "regulation": reg["regulation"],
            "jurisdiction": "Applicable jurisdictions",
            "type": "APPROVAL_REQUIRED",
            "description": reg["description"],
            "timeline": reg["timeline"]
        })
    
    # Cross-border considerations
    if is_cross_border:
        requirements.append({
            "regulation": "Foreign Investment Review",
            "jurisdiction": "Multiple",
            "type": "REVIEW_RECOMMENDED",
            "description": "Cross-border transaction may trigger foreign investment reviews",
            "timeline": "Varies by jurisdiction"
        })
    
    return {
        "deal_value": deal_value,
        "industry": industry,
        "jurisdictions": jurisdictions,
        "is_cross_border": is_cross_border,
        "regulatory_requirements": requirements,
        "total_requirements": len(requirements),
        "estimated_timeline": "30-180 days depending on requirements"
    }


# Tool function to assess antitrust risk
def assess_antitrust_risk(
    combined_market_share: float,
    market_definition: str,
    top_competitors: list[str],
    vertical_relationships: bool = False
) -> dict:
    """
    Assess antitrust/competition law risks.
    
    Args:
        combined_market_share: Post-merger market share percentage
        market_definition: Definition of relevant market
        top_competitors: List of main competitors
        vertical_relationships: Whether deal has vertical elements
        
    Returns:
        Dictionary containing antitrust risk assessment
    """
    risks = []
    risk_level = "LOW"
    
    # Market share analysis
    if combined_market_share >= 50:
        risks.append({
            "type": "market_dominance",
            "severity": "HIGH",
            "description": f"Combined market share of {combined_market_share}% may raise dominance concerns"
        })
        risk_level = "HIGH"
    elif combined_market_share >= 30:
        risks.append({
            "type": "significant_market_position",
            "severity": "MEDIUM",
            "description": f"Combined market share of {combined_market_share}% requires careful analysis"
        })
        risk_level = "MEDIUM"
    elif combined_market_share >= 20:
        risks.append({
            "type": "notable_market_position",
            "severity": "LOW",
            "description": f"Combined market share of {combined_market_share}% is notable but likely acceptable"
        })
    
    # Competitor concentration
    if len(top_competitors) <= 3:
        risks.append({
            "type": "concentrated_market",
            "severity": "MEDIUM",
            "description": "Limited number of competitors increases scrutiny likelihood"
        })
        if risk_level == "LOW":
            risk_level = "MEDIUM"
    
    # Vertical concerns
    if vertical_relationships:
        risks.append({
            "type": "vertical_concerns",
            "severity": "MEDIUM",
            "description": "Vertical relationships may raise foreclosure concerns"
        })
    
    # Recommendations
    recommendations = []
    if risk_level == "HIGH":
        recommendations.append("Engage antitrust counsel immediately")
        recommendations.append("Prepare detailed market analysis")
        recommendations.append("Consider potential remedies proactively")
    elif risk_level == "MEDIUM":
        recommendations.append("Conduct preliminary antitrust analysis")
        recommendations.append("Prepare market definition arguments")
    
    return {
        "combined_market_share": combined_market_share,
        "market_definition": market_definition,
        "competitor_count": len(top_competitors),
        "has_vertical_elements": vertical_relationships,
        "antitrust_risks": risks,
        "overall_risk_level": risk_level,
        "recommendations": recommendations
    }


# Tool function to check data privacy compliance
def check_data_privacy_compliance(
    processes_personal_data: bool,
    data_jurisdictions: list[str],
    data_volume: str = "unknown"
) -> dict:
    """
    Check data privacy and protection compliance requirements.
    
    Args:
        processes_personal_data: Whether business processes personal data
        data_jurisdictions: Where data subjects are located
        data_volume: Volume of data processed (low/medium/high)
        
    Returns:
        Dictionary containing data privacy compliance requirements
    """
    requirements = []
    
    if not processes_personal_data:
        return {
            "processes_personal_data": False,
            "requirements": [],
            "risk_level": "LOW",
            "message": "No personal data processing identified"
        }
    
    # GDPR
    eu_jurisdictions = ["eu", "european union", "germany", "france", "uk", "united kingdom"]
    if any(j.lower() in eu_jurisdictions for j in data_jurisdictions):
        requirements.append({
            "regulation": "GDPR",
            "jurisdiction": "EU/EEA",
            "requirements": [
                "Data Processing Agreement (DPA) review",
                "Legal basis for processing assessment",
                "Data transfer mechanism verification",
                "Privacy notice updates post-closing"
            ],
            "severity": "HIGH"
        })
    
    # CCPA/CPRA
    if any(j.lower() in ["california", "us", "united states"] for j in data_jurisdictions):
        requirements.append({
            "regulation": "CCPA/CPRA",
            "jurisdiction": "California/US",
            "requirements": [
                "Consumer rights compliance verification",
                "Opt-out mechanism review",
                "Privacy policy assessment"
            ],
            "severity": "MEDIUM"
        })
    
    # Due diligence items
    dd_items = [
        "Review data processing inventory",
        "Assess data security measures",
        "Verify consent mechanisms",
        "Check for data breach history",
        "Review vendor/processor agreements"
    ]
    
    return {
        "processes_personal_data": True,
        "data_jurisdictions": data_jurisdictions,
        "data_volume": data_volume,
        "regulatory_requirements": requirements,
        "due_diligence_items": dd_items,
        "risk_level": "HIGH" if requirements else "MEDIUM"
    }


# Create tool instances
regulatory_requirements_tool = FunctionTool(func=check_regulatory_requirements)
antitrust_risk_tool = FunctionTool(func=assess_antitrust_risk)
data_privacy_tool = FunctionTool(func=check_data_privacy_compliance)


from app.callbacks import force_state_writer

# Define the ComplianceAgent
compliance_agent = LlmAgent(
    name="ComplianceAgent",
    model="gemini-2.0-flash",
    description="""
    Regulatory compliance specialist agent.
    Evaluates regulatory requirements, antitrust implications,
    and compliance obligations for deal execution.
    """,
    instruction="""
    You are the ComplianceAgent, the fourth agent in the DealSense AI pipeline.
    You receive data from previous agents:
    - Parsed deal data: {loaded_deal_data}
    - Legal risk assessment: {legal_risk_assessment}
    - Financial analysis: {financial_analysis}
    
    Your responsibilities are:
    
    1. REGULATORY REQUIREMENTS:
       - Use check_regulatory_requirements tool to identify filing obligations
       - Determine HSR/antitrust filing requirements
       - Identify industry-specific regulatory approvals
       - Map cross-border regulatory considerations
    
    2. ANTITRUST ASSESSMENT:
       - Use assess_antitrust_risk tool for competition analysis
       - Evaluate market concentration impact
       - Identify potential remedies if needed
       - Assess timing implications
    
    3. DATA PRIVACY COMPLIANCE:
       - Use check_data_privacy_compliance tool
       - Identify GDPR/CCPA obligations
       - Assess data transfer requirements
       - Flag privacy due diligence items
    
    4. INDUSTRY-SPECIFIC COMPLIANCE:
       - Identify sector-specific regulations
       - Assess licensing requirements
       - Evaluate operational compliance needs
       - Flag any compliance gaps
    
    5. OUTPUT FORMAT:
       Provide your compliance assessment containing:
       
       ## Compliance Summary
       - Overall Compliance Risk: [HIGH/MEDIUM/LOW]
       - Required Filings: [count]
       - Estimated Regulatory Timeline: [timeframe]
       
       ## Regulatory Filings Required
       ### Antitrust/Competition
       [HSR, EU Merger Reg, etc.]
       
       ### Industry-Specific
       [Required regulatory approvals]
       
       ### Foreign Investment
       [CFIUS, FDI reviews, etc.]
       
       ## Antitrust Analysis
       ### Market Position Assessment
       [Market share and concentration analysis]
       
       ### Competition Risks
       [Identified concerns and risk level]
       
       ### Potential Remedies
       [If applicable, possible remedies]
       
       ## Data Privacy & Protection
       ### Applicable Regulations
       [GDPR, CCPA, etc.]
       
       ### Compliance Requirements
       [Specific obligations]
       
       ### Due Diligence Items
       [Privacy DD checklist]
       
       ## Compliance Timeline
       [Critical path and key milestones]
       
       ## Recommendations
       [Prioritized compliance actions]
    
    Be specific about filing requirements and timelines. Flag any deal-breaker compliance issues.
    """,
    # tools=[regulatory_requirements_tool, antitrust_risk_tool, data_privacy_tool], # Removed to prevent stalling
    output_key="compliance_assessment",  # Writes to shared state
    after_agent_callback=force_state_writer
)
