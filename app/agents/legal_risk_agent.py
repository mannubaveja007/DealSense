"""
LegalRiskAgent - Legal Risk Assessment Agent

Responsible for:
- Analyzing legal risks in deal documents
- Identifying contractual vulnerabilities
- Assessing liability exposure
- Flagging regulatory concerns
- Writing risk assessment to shared state via output_key
"""

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool


# Tool function to assess contract clauses
def assess_contract_clause(
    clause_text: str,
    clause_type: str
) -> dict:
    """
    Assess legal risk of a specific contract clause.
    
    Args:
        clause_text: The text of the clause to assess
        clause_type: Type of clause (indemnification, liability, termination, etc.)
        
    Returns:
        Dictionary containing risk assessment
    """
    risk_indicators = {
        "indemnification": ["unlimited", "sole", "exclusive", "waive"],
        "liability": ["unlimited liability", "consequential", "punitive"],
        "termination": ["immediate", "without cause", "unilateral"],
        "intellectual_property": ["assign", "transfer", "perpetual", "irrevocable"],
        "confidentiality": ["indefinite", "unrestricted", "public disclosure"],
        "non_compete": ["worldwide", "perpetual", "all industries"]
    }
    
    clause_lower = clause_text.lower()
    risk_score = 0
    risk_factors = []
    
    # Check for risk indicators
    indicators = risk_indicators.get(clause_type.lower(), [])
    for indicator in indicators:
        if indicator in clause_lower:
            risk_score += 25
            risk_factors.append(f"Contains '{indicator}' language")
    
    # Determine risk level
    if risk_score >= 75:
        risk_level = "HIGH"
    elif risk_score >= 50:
        risk_level = "MEDIUM"
    elif risk_score >= 25:
        risk_level = "LOW"
    else:
        risk_level = "MINIMAL"
    
    return {
        "clause_type": clause_type,
        "risk_level": risk_level,
        "risk_score": min(risk_score, 100),
        "risk_factors": risk_factors,
        "recommendation": "Review with legal counsel" if risk_score >= 50 else "Standard clause"
    }


# Tool function to check jurisdiction risks
def check_jurisdiction_risks(
    governing_law: str,
    parties_locations: list[str]
) -> dict:
    """
    Assess jurisdictional and cross-border legal risks.
    
    Args:
        governing_law: The jurisdiction governing the agreement
        parties_locations: List of locations where parties are based
        
    Returns:
        Dictionary containing jurisdictional risk assessment
    """
    high_risk_jurisdictions = ["disputed_territory", "sanctioned_country"]
    complex_jurisdictions = ["eu", "european_union", "china", "russia"]
    
    risks = []
    cross_border = len(set(parties_locations)) > 1
    
    governing_lower = governing_law.lower()
    
    # Check for jurisdictional complexity
    if cross_border:
        risks.append({
            "type": "cross_border",
            "severity": "MEDIUM",
            "description": "Multi-jurisdictional deal requires compliance with multiple legal frameworks"
        })
    
    for jurisdiction in complex_jurisdictions:
        if jurisdiction in governing_lower:
            risks.append({
                "type": "complex_regulatory",
                "severity": "MEDIUM",
                "description": f"Jurisdiction '{governing_law}' has complex regulatory requirements"
            })
            break
    
    return {
        "governing_law": governing_law,
        "is_cross_border": cross_border,
        "parties_locations": parties_locations,
        "jurisdiction_risks": risks,
        "overall_complexity": "HIGH" if len(risks) > 1 else "MEDIUM" if risks else "LOW"
    }


# Create tool instances
assess_clause_tool = FunctionTool(func=assess_contract_clause)
check_jurisdiction_tool = FunctionTool(func=check_jurisdiction_risks)


from app.callbacks import force_state_writer

# Define the LegalRiskAgent
legal_risk_agent = LlmAgent(
    name="LegalRiskAgent",
    model="gemini-2.0-flash",
    description="""
    Legal risk assessment specialist agent.
    Analyzes deal documents for legal risks, contractual vulnerabilities,
    and potential liability exposure.
    """,
    instruction="""
    You are the LegalRiskAgent, the second agent in the DealSense AI pipeline.
    You receive parsed deal data from {loaded_deal_data}.
    
    Your responsibilities are:
    
    1. CONTRACTUAL RISK ANALYSIS:
       - Review all contract clauses for potential risks
       - Use assess_contract_clause tool for detailed clause analysis
       - Identify one-sided or unfavorable terms
       - Flag unusual or non-standard provisions
    
    2. LIABILITY ASSESSMENT:
       - Evaluate indemnification obligations
       - Assess limitation of liability clauses
       - Identify potential exposure areas
       - Review insurance requirements
    
    3. JURISDICTIONAL ANALYSIS:
       - Use check_jurisdiction_risks tool for cross-border assessment
       - Identify governing law implications
       - Flag international compliance requirements
       - Assess enforceability concerns
    
    4. REGULATORY RISK IDENTIFICATION:
       - Identify industry-specific regulatory concerns
       - Flag potential antitrust issues
       - Note data privacy implications
       - Highlight employment law considerations
    
    5. OUTPUT FORMAT:
       Provide your legal risk assessment containing:
       
       ## Risk Summary
       - Overall Risk Level: [HIGH/MEDIUM/LOW]
       - Critical Issues Count: [number]
       - Review Priority: [URGENT/STANDARD/LOW]
       
       ## Detailed Risk Analysis
       ### Contractual Risks
       [List each risk with severity and recommendation]
       
       ### Liability Exposure
       [Assessment of liability provisions]
       
       ### Jurisdictional Concerns
       [Cross-border and governing law analysis]
       
       ### Regulatory Flags
       [Potential regulatory issues]
       
       ## Recommendations
       [Prioritized list of items requiring attention]
       
       ## Items for Legal Counsel Review
       [Specific clauses or issues requiring attorney review]
    
    Be thorough but practical. Focus on material risks that could impact deal value or execution.
    """,
    # tools=[assess_clause_tool, check_jurisdiction_tool], # Removed to prevent stalling
    output_key="legal_risk_assessment",  # Writes to shared state
    after_agent_callback=force_state_writer
)
