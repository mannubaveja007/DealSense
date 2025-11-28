# DealSense AI

A production-ready multi-agent enterprise system for comprehensive deal analysis, built with Google's Agent Development Kit (ADK) and Agent-to-Agent (A2A) Protocol.

## Architecture

DealSense AI uses a **SequentialAgent** orchestration pattern to process deals through a pipeline of specialized agents:

\`\`\`
┌─────────────────────────────────────────────────────────────────┐
│                      DealSense AI Pipeline                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │ LoaderAgent  │───▶│ LegalRisk    │───▶│ FinanceAgent │       │
│  │              │    │ Agent        │    │              │       │
│  │ output_key:  │    │ output_key:  │    │ output_key:  │       │
│  │ loaded_      │    │ legal_risk_  │    │ financial_   │       │
│  │ deal_data    │    │ assessment   │    │ analysis     │       │
│  └──────────────┘    └──────────────┘    └──────────────┘       │
│         │                   │                   │                │
│         ▼                   ▼                   ▼                │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │                    Shared Session State                   │   │
│  └──────────────────────────────────────────────────────────┘   │
│         │                   │                   │                │
│         ▼                   ▼                   ▼                │
│  ┌──────────────┐    ┌──────────────┐                           │
│  │ Compliance   │───▶│ SummaryAgent │                           │
│  │ Agent        │    │              │                           │
│  │ output_key:  │    │ output_key:  │                           │
│  │ compliance_  │    │ executive_   │                           │
│  │ assessment   │    │ summary      │                           │
│  └──────────────┘    └──────────────┘                           │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
\`\`\`

## Agents

### 1. LoaderAgent
- **Purpose**: Document loading and parsing
- **Output Key**: `loaded_deal_data`
- **Tools**: 
  - `extract_document_metadata`: Extract metadata from documents
  - `parse_deal_terms`: Parse and extract key deal terms

### 2. LegalRiskAgent
- **Purpose**: Legal risk assessment
- **Output Key**: `legal_risk_assessment`
- **Tools**:
  - `assess_contract_clause`: Analyze individual contract clauses
  - `check_jurisdiction_risks`: Evaluate jurisdictional risks

### 3. FinanceAgent
- **Purpose**: Financial analysis and valuation
- **Output Key**: `financial_analysis`
- **Tools**:
  - `analyze_deal_economics`: Evaluate payment structure
  - `perform_valuation_check`: Compare against industry benchmarks
  - `assess_financial_risks`: Identify financial risk factors

### 4. ComplianceAgent
- **Purpose**: Regulatory compliance assessment
- **Output Key**: `compliance_assessment`
- **Tools**:
  - `check_regulatory_requirements`: Identify filing obligations
  - `assess_antitrust_risk`: Evaluate competition concerns
  - `check_data_privacy_compliance`: Assess data protection requirements

### 5. SummaryAgent
- **Purpose**: Executive summary generation
- **Output Key**: `executive_summary`
- **Tools**:
  - `calculate_deal_score`: Generate overall deal assessment
  - `generate_action_items`: Create prioritized task list
  - `create_risk_matrix`: Consolidate all identified risks

## Installation

\`\`\`bash
pip install -r requirements.txt
\`\`\`

## Usage

\`\`\`python
import asyncio
from app.runner import analyze_deal

deal_description = """
Your deal details here...
"""

results = asyncio.run(analyze_deal(deal_description))
print(results["final_state"]["executive_summary"])
\`\`\`

## Key Features

- **Sequential Orchestration**: Ensures strict execution order with data dependencies
- **Shared State Communication**: Agents communicate via `output_key` and session state
- **Specialized Tools**: Each agent has domain-specific analysis tools
- **Executive Summarization**: Final agent synthesizes all findings into actionable insights
- **Production-Ready**: Includes configuration, error handling, and logging

## ADK Concepts Used

- `SequentialAgent`: Orchestrates agents in fixed order
- `LlmAgent`: Individual agents powered by Gemini models
- `FunctionTool`: Custom tools for domain-specific analysis
- `output_key`: Stores agent output in shared session state
- State injection: Uses `{state_key}` in instructions to read previous outputs

## License

MIT
