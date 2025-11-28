"""
DealSense AI Runner Module

Provides utilities for running the DealSense AI agent system.
"""

import asyncio
from typing import Optional, Dict, Any
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from .agent import dealsense_agent
from google.genai import types
from .config import config


class DealSenseRunner:
    """
    Runner class for executing DealSense AI analysis.
    
    Provides a high-level interface for running deal analysis
    with proper session management and result extraction.
    """
    
    def __init__(self, app_name: str = "DealSenseAI"):
        """
        Initialize the DealSense runner.
        
        Args:
            app_name: Name of the application for session tracking
        """
        self.app_name = app_name
        self.session_service = InMemorySessionService()
        self.runner = Runner(
            agent=dealsense_agent,
            app_name=app_name,
            session_service=self.session_service
        )
    
    async def analyze_deal(
        self,
        deal_description: str,
        user_id: str = "default_user",
        session_id: Optional[str] = None,
        initial_state: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Run a complete deal analysis.
        
        Args:
            deal_description: Description of the deal to analyze
            user_id: User identifier for session tracking
            session_id: Optional session ID for continuity
            initial_state: Optional initial state values
            
        Returns:
            Dictionary containing all agent outputs and final summary
        """
        # Create or get session
        if session_id is None:
            session_id = f"deal_analysis_{asyncio.get_event_loop().time()}"
        
        # Initialize session
        session = await self.session_service.create_session(
            app_name=self.app_name,
            user_id=user_id,
            session_id=session_id
        )
        
        results = {
            "events": [],
            "final_state": {}
        }
        
        # Construct the new message
        new_message = types.UserContent(parts=[types.Part(text=deal_description)])

        async for event in self.runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=new_message
        ):
            # Handle content safely to avoid warnings about non-text parts
            content_str = None
            if event.content:
                if hasattr(event.content, 'parts'):
                    # Concatenate text parts
                    parts_text = []
                    for part in event.content.parts:
                        if hasattr(part, 'text') and part.text:
                            parts_text.append(part.text)
                    if parts_text:
                        content_str = "".join(parts_text)
                else:
                    content_str = str(event.content)

            results["events"].append({
                "author": event.author,
                "content": content_str
            })
        
        # Re-fetch session to get updated state from the service
        # This ensures we see changes made by callbacks during execution
        try:
            session = await self.session_service.get_session(
                app_name=self.app_name,
                user_id=user_id,
                session_id=session_id
            )
        except Exception:
            # Fallback to existing session (which might be stale)
            pass

        # Extract final state
        # The callback writes to {AGENTNAME}_OUTPUT
        results["final_state"] = {
            "loaded_deal_data": session.state.get("LOADERAGENT_OUTPUT"),
            "legal_risk_assessment": session.state.get("LEGALRISKAGENT_OUTPUT"),
            "financial_analysis": session.state.get("FINANCEAGENT_OUTPUT"),
            "compliance_assessment": session.state.get("COMPLIANCEAGENT_OUTPUT"),
            "executive_summary": session.state.get("SUMMARYAGENT_OUTPUT")
        }
        
        # Print the Executive Summary cleanly
        print("\n" + "="*60)
        print("EXECUTIVE SUMMARY")
        print("="*60 + "\n")
        
        summary = results.get("final_state", {}).get("executive_summary")
        if summary:
            print(summary)
        else:
            print("Executive summary not generated.")
            
        print("\n" + "="*60 + "\n")
        
        return results


def create_runner() -> DealSenseRunner:
    """Factory function to create a DealSense runner instance."""
    return DealSenseRunner()


# Convenience function for simple analysis
async def analyze_deal(deal_description: str) -> Dict[str, Any]:
    """
    Convenience function to run a deal analysis.
    
    Args:
        deal_description: Description of the deal to analyze
        
    Returns:
        Dictionary containing analysis results
    """
    runner = create_runner()
    return await runner.analyze_deal(deal_description)
