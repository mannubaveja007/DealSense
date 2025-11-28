"""
DealSense AI - Main Agent Orchestration Module

This module defines the main SequentialAgent that orchestrates all sub-agents
for comprehensive deal analysis including document loading, legal risk assessment,
financial analysis, compliance checking, and summary generation.
"""

from google.adk.agents import SequentialAgent
from .agents.loader_agent import loader_agent
from .agents.legal_risk_agent import legal_risk_agent
from .agents.finance_agent import finance_agent
from .agents.compliance_agent import compliance_agent
from .agents.summary_agent import summary_agent


# Define the main DealSense AI orchestration agent
# Uses SequentialAgent to ensure strict execution order:
# 1. LoaderAgent -> 2. LegalRiskAgent -> 3. FinanceAgent -> 4. ComplianceAgent -> 5. SummaryAgent

# Define a local class to ensure the agent is loaded from the app
# This fixes the "app name mismatch" error by making the agent local
class DealSenseAgent(SequentialAgent):
    pass

dealsense_agent = DealSenseAgent(
    name="DealSenseAI",
    description="""
    Enterprise-grade multi-agent system for comprehensive deal analysis.
    Processes deal documents through a sequential pipeline of specialized agents
    to provide thorough legal, financial, and compliance assessments.
    """,
    sub_agents=[
        loader_agent,        # Step 1: Load and parse deal documents
        legal_risk_agent,    # Step 2: Analyze legal risks
        finance_agent,       # Step 3: Perform financial analysis
        compliance_agent,    # Step 4: Check regulatory compliance
        summary_agent,       # Step 5: Generate executive summary
    ]
)

# Export the main agent as the root agent for the application
root_agent = dealsense_agent
