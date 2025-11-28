"""
FinanceAgent - Financial Analysis Agent

Responsible for:
- Analyzing financial terms and valuations
- Assessing deal economics
- Evaluating financial risks and returns
- Performing valuation sanity checks
- Writing financial analysis to shared state via output_key
"""

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool


# Tool function to analyze deal economics
def analyze_deal_economics(
    deal_value: float,
    payment_structure: str,
    earnout_provisions: bool = False,
    escrow_amount: float = 0.0
) -> dict:
    """
    Analyze the economic structure of a deal.
    
    Args:
        deal_value: Total deal value in USD
        payment_structure: Description of payment terms
        earnout_provisions: Whether deal includes earnout
        escrow_amount: Amount held in escrow
        
    Returns:
        Dictionary containing economic analysis
    """
    analysis = {
        "deal_value": deal_value,
        "payment_structure": payment_structure,
        "has_earnout": earnout_provisions,
        "escrow_percentage": (escrow_amount / deal_value * 100) if deal_value > 0 else 0,
        "risk_factors": [],
        "opportunities": []
    }
    
    # Analyze payment structure risks
    payment_lower = payment_structure.lower()
    
    if "deferred" in payment_lower:
        analysis["risk_factors"].append("Deferred payment creates counterparty risk")
    if "stock" in payment_lower or "equity" in payment_lower:
        analysis["risk_factors"].append("Stock consideration subject to market volatility")
    if earnout_provisions:
        analysis["risk_factors"].append("Earnout provisions may lead to disputes")
        analysis["opportunities"].append("Earnout aligns incentives with performance")
    
    # Escrow analysis
    if analysis["escrow_percentage"] > 15:
        analysis["risk_factors"].append("High escrow percentage (>15%) may indicate seller risk")
    elif analysis["escrow_percentage"] < 5 and deal_value > 1000000:
        analysis["risk_factors"].append("Low escrow may provide insufficient protection")
    
    # Overall assessment
    risk_count = len(analysis["risk_factors"])
    if risk_count >= 3:
        analysis["economic_risk_level"] = "HIGH"
    elif risk_count >= 1:
        analysis["economic_risk_level"] = "MEDIUM"
    else:
        analysis["economic_risk_level"] = "LOW"
    
    return analysis


# Tool function to perform valuation check
def perform_valuation_check(
    deal_value: float,
    revenue: float,
    ebitda: float,
    industry: str = "general"
) -> dict:
    """
    Perform valuation sanity check against industry benchmarks.
    
    Args:
        deal_value: Total deal value in USD
        revenue: Annual revenue of target
        ebitda: EBITDA of target
        industry: Industry sector
        
    Returns:
        Dictionary containing valuation analysis
    """
    # Industry multiple benchmarks (simplified)
    industry_multiples = {
        "technology": {"revenue": (3.0, 8.0), "ebitda": (12.0, 25.0)},
        "healthcare": {"revenue": (2.0, 5.0), "ebitda": (10.0, 18.0)},
        "manufacturing": {"revenue": (0.8, 2.0), "ebitda": (6.0, 10.0)},
        "retail": {"revenue": (0.5, 1.5), "ebitda": (5.0, 9.0)},
        "financial_services": {"revenue": (2.0, 4.0), "ebitda": (8.0, 15.0)},
        "general": {"revenue": (1.0, 3.0), "ebitda": (6.0, 12.0)}
    }
    
    benchmarks = industry_multiples.get(industry.lower(), industry_multiples["general"])
    
    # Calculate multiples
    revenue_multiple = deal_value / revenue if revenue > 0 else None
    ebitda_multiple = deal_value / ebitda if ebitda > 0 else None
    
    analysis = {
        "deal_value": deal_value,
        "revenue": revenue,
        "ebitda": ebitda,
        "industry": industry,
        "revenue_multiple": revenue_multiple,
        "ebitda_multiple": ebitda_multiple,
        "benchmark_revenue_range": benchmarks["revenue"],
        "benchmark_ebitda_range": benchmarks["ebitda"],
        "valuation_flags": []
    }
    
    # Check against benchmarks
    if revenue_multiple:
        if revenue_multiple < benchmarks["revenue"][0]:
            analysis["valuation_flags"].append(f"Revenue multiple ({revenue_multiple:.1f}x) below industry range")
            analysis["revenue_assessment"] = "POTENTIALLY_UNDERVALUED"
        elif revenue_multiple > benchmarks["revenue"][1]:
            analysis["valuation_flags"].append(f"Revenue multiple ({revenue_multiple:.1f}x) above industry range")
            analysis["revenue_assessment"] = "POTENTIALLY_OVERVALUED"
        else:
            analysis["revenue_assessment"] = "WITHIN_RANGE"
    
    if ebitda_multiple:
        if ebitda_multiple < benchmarks["ebitda"][0]:
            analysis["valuation_flags"].append(f"EBITDA multiple ({ebitda_multiple:.1f}x) below industry range")
            analysis["ebitda_assessment"] = "POTENTIALLY_UNDERVALUED"
        elif ebitda_multiple > benchmarks["ebitda"][1]:
            analysis["valuation_flags"].append(f"EBITDA multiple ({ebitda_multiple:.1f}x) above industry range")
            analysis["ebitda_assessment"] = "POTENTIALLY_OVERVALUED"
        else:
            analysis["ebitda_assessment"] = "WITHIN_RANGE"
    
    # Overall valuation assessment
    if len(analysis["valuation_flags"]) >= 2:
        analysis["overall_valuation"] = "REQUIRES_DETAILED_REVIEW"
    elif len(analysis["valuation_flags"]) == 1:
        analysis["overall_valuation"] = "MINOR_CONCERNS"
    else:
        analysis["overall_valuation"] = "REASONABLE"
    
    return analysis


# Tool function to assess financial risks
def assess_financial_risks(
    working_capital_adjustment: bool,
    debt_assumption: float,
    contingent_liabilities: list[str]
) -> dict:
    """
    Assess financial risks in the deal structure.
    
    Args:
        working_capital_adjustment: Whether deal has WC adjustment mechanism
        debt_assumption: Amount of debt being assumed
        contingent_liabilities: List of contingent liabilities
        
    Returns:
        Dictionary containing financial risk assessment
    """
    risks = []
    risk_score = 0
    
    if not working_capital_adjustment:
        risks.append({
            "type": "working_capital",
            "severity": "MEDIUM",
            "description": "No working capital adjustment mechanism - risk of value leakage"
        })
        risk_score += 20
    
    if debt_assumption > 0:
        risks.append({
            "type": "debt_assumption",
            "severity": "HIGH" if debt_assumption > 1000000 else "MEDIUM",
            "description": f"Assuming ${debt_assumption:,.0f} in debt",
            "recommendation": "Verify debt terms and covenants"
        })
        risk_score += 30 if debt_assumption > 1000000 else 15
    
    for liability in contingent_liabilities:
        risks.append({
            "type": "contingent_liability",
            "severity": "MEDIUM",
            "description": f"Contingent liability: {liability}",
            "recommendation": "Quantify potential exposure"
        })
        risk_score += 15
    
    return {
        "working_capital_protected": working_capital_adjustment,
        "debt_assumption": debt_assumption,
        "contingent_liabilities_count": len(contingent_liabilities),
        "identified_risks": risks,
        "total_risk_score": min(risk_score, 100),
        "risk_level": "HIGH" if risk_score >= 50 else "MEDIUM" if risk_score >= 25 else "LOW"
    }


# Create tool instances
analyze_economics_tool = FunctionTool(func=analyze_deal_economics)
valuation_check_tool = FunctionTool(func=perform_valuation_check)
financial_risks_tool = FunctionTool(func=assess_financial_risks)


from app.callbacks import force_state_writer

# Define the FinanceAgent
finance_agent = LlmAgent(
    name="FinanceAgent",
    model="gemini-2.0-flash",
    description="""
    Financial analysis specialist agent.
    Evaluates deal economics, valuations, and financial risks
    to ensure deal terms are financially sound.
    """,
    instruction="""
    You are the FinanceAgent, the third agent in the DealSense AI pipeline.
    You receive data from previous agents:
    - Parsed deal data: {loaded_deal_data}
    - Legal risk assessment: {legal_risk_assessment}
    
    Your responsibilities are:
    
    1. DEAL ECONOMICS ANALYSIS:
       - Use analyze_deal_economics tool to evaluate payment structure
       - Assess cash vs. stock consideration mix
       - Evaluate earnout and escrow provisions
       - Analyze closing conditions impact on value
    
    2. VALUATION ASSESSMENT:
       - Use perform_valuation_check tool against industry benchmarks
       - Calculate and verify key valuation multiples
       - Identify valuation risks or opportunities
       - Flag any valuation anomalies
    
    3. FINANCIAL RISK EVALUATION:
       - Use assess_financial_risks tool for comprehensive risk analysis
       - Evaluate working capital mechanisms
       - Assess debt and liability assumptions
       - Identify hidden financial exposures
    
    4. SYNERGY & VALUE CREATION:
       - Identify potential cost synergies
       - Evaluate revenue enhancement opportunities
       - Assess integration cost estimates
       - Calculate projected ROI
    
    5. OUTPUT FORMAT:
       Provide your financial analysis containing:
       
       ## Financial Summary
       - Deal Value: $[amount]
       - Implied Multiples: [revenue/EBITDA multiples]
       - Financial Risk Level: [HIGH/MEDIUM/LOW]
       
       ## Deal Economics
       ### Payment Structure Analysis
       [Detailed breakdown of consideration]
       
       ### Earnout & Escrow Assessment
       [Analysis of contingent payments]
       
       ## Valuation Analysis
       ### Multiple Comparison
       [Comparison to industry benchmarks]
       
       ### Valuation Flags
       [Any concerns or opportunities]
       
       ## Financial Risk Assessment
       ### Working Capital
       [Analysis of WC mechanisms]
       
       ### Debt & Liabilities
       [Assessment of assumed obligations]
       
       ### Contingent Liabilities
       [Identified contingent exposures]
       
       ## Value Creation Opportunities
       [Potential synergies and value drivers]
       
       ## Financial Recommendations
       [Prioritized financial considerations]
    
    Provide quantitative analysis where possible. Flag material financial risks clearly.
    """,
    # tools=[analyze_economics_tool, valuation_check_tool, financial_risks_tool], # Removed to prevent stalling
    output_key="financial_analysis",  # Writes to shared state
    after_agent_callback=force_state_writer
)
