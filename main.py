"""
DealSense AI - Main Entry Point

Run this script to start the DealSense AI multi-agent system.
"""

import asyncio
import logging
from dotenv import load_dotenv
from app.runner import analyze_deal

# Configure logging to suppress verbose output
logging.basicConfig(level=logging.ERROR)
logging.getLogger("google.genai").setLevel(logging.ERROR)
logging.getLogger("google.adk").setLevel(logging.ERROR)

# Load environment variables
load_dotenv()


# Sample deal for demonstration
SAMPLE_DEAL = """
DEAL OVERVIEW:
- Transaction Type: Acquisition
- Target Company: TechCorp Solutions Inc.
- Acquirer: GlobalEnterprises Ltd.
- Deal Value: $150,000,000 USD
- Industry: Technology / SaaS

FINANCIAL DETAILS:
- Target Revenue: $45,000,000 (TTM)
- Target EBITDA: $12,000,000 (TTM)
- Payment Structure: 70% Cash, 30% Stock
- Earnout Provision: Yes, up to $20M based on 2-year revenue targets
- Escrow: $15,000,000 (10% of deal value) for 18 months

PARTIES:
- Buyer: GlobalEnterprises Ltd. (Delaware, USA)
- Seller: TechCorp Solutions Inc. (California, USA)
- Seller Shareholders: Private equity fund (60%), Founders (40%)

KEY TERMS:
- Governing Law: Delaware
- Working Capital Target: $5,000,000
- Working Capital Collar: +/- $500,000
- Debt at Close: $8,000,000 (to be repaid at closing)
- Employee Retention: Key employees must remain for 24 months

REGULATORY CONSIDERATIONS:
- HSR Filing: Required (deal value exceeds threshold)
- Industry: Technology/SaaS (no sector-specific approvals expected)
- Cross-border: No (both US companies)
- Data Privacy: Target processes customer data globally (GDPR, CCPA applicable)

MARKET POSITION:
- Combined Market Share: Approximately 25% in core market segment
- Top Competitors: 4 other major players
- Market Definition: Enterprise SaaS solutions for HR management

IDENTIFIED CONCERNS:
- Pending litigation: Customer dispute ($2M claimed damages)
- IP: 2 patents expiring in 18 months
- Concentration Risk: Top 3 customers represent 35% of revenue
"""


async def main():
    """Main entry point for DealSense AI demonstration."""
    print("=" * 60)
    print("DEALSENSE AI - Multi-Agent Enterprise System")
    print("Powered by Google ADK + A2A Protocol")
    print("=" * 60)
    print()
    print("Starting deal analysis pipeline...")
    print()
    print("Pipeline Stages:")
    print("  1. LoaderAgent    -> Document parsing and extraction")
    print("  2. LegalRiskAgent -> Legal risk assessment")
    print("  3. FinanceAgent   -> Financial analysis")
    print("  4. ComplianceAgent -> Regulatory compliance check")
    print("  5. SummaryAgent   -> Executive summary generation")
    print()
    print("-" * 60)
    
    try:
        # Run the analysis
        results = await analyze_deal(SAMPLE_DEAL)
        
        print("\n" + "=" * 60)
        print("ANALYSIS COMPLETE")
        print("=" * 60)
        
        # Print the executive summary
        if results["final_state"].get("executive_summary"):
            print("\n" + results["final_state"]["executive_summary"])
        else:
            print("\nExecutive summary not generated. Check individual agent outputs.")
            
            # Print available state
            for key, value in results["final_state"].items():
                if value:
                    print(f"\n--- {key} ---")
                    print(str(value)[:500] + "..." if len(str(value)) > 500 else value)
        
    except Exception as e:
        print(f"\nError during analysis: {e}")
        print("Make sure you have the Google ADK installed: pip install google-adk")
        raise


if __name__ == "__main__":
    asyncio.run(main())
