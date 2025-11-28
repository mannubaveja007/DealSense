"""
DealSense AI Configuration Module

Contains configuration settings and constants for the multi-agent system.
"""

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class DealSenseConfig:
    """Configuration settings for DealSense AI"""
    
    # Model Configuration
    default_model: str = "gemini-2.0-flash"
    temperature: float = 0.7
    max_tokens: int = 8192
    
    # Agent Configuration
    enable_verbose_logging: bool = True
    max_retries: int = 3
    timeout_seconds: int = 300
    
    # Output Configuration
    output_format: str = "markdown"
    include_timestamps: bool = True
    
    # State Keys (used for inter-agent communication)
    STATE_LOADED_DATA: str = "loaded_deal_data"
    STATE_LEGAL_ASSESSMENT: str = "legal_risk_assessment"
    STATE_FINANCIAL_ANALYSIS: str = "financial_analysis"
    STATE_COMPLIANCE_ASSESSMENT: str = "compliance_assessment"
    STATE_EXECUTIVE_SUMMARY: str = "executive_summary"
    
    @classmethod
    def from_env(cls) -> "DealSenseConfig":
        """Create configuration from environment variables"""
        return cls(
            default_model=os.getenv("DEALSENSE_MODEL", "gemini-2.0-flash"),
            temperature=float(os.getenv("DEALSENSE_TEMPERATURE", "0.7")),
            max_tokens=int(os.getenv("DEALSENSE_MAX_TOKENS", "8192")),
            enable_verbose_logging=os.getenv("DEALSENSE_VERBOSE", "true").lower() == "true",
            max_retries=int(os.getenv("DEALSENSE_MAX_RETRIES", "3")),
            timeout_seconds=int(os.getenv("DEALSENSE_TIMEOUT", "300")),
        )


# Default configuration instance
config = DealSenseConfig()


# Risk level constants
class RiskLevel:
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    MINIMAL = "MINIMAL"


# Recommendation constants
class Recommendation:
    PROCEED = "PROCEED"
    PROCEED_WITH_CAUTION = "PROCEED_WITH_CAUTION"
    REQUIRES_REVIEW = "REQUIRES_REVIEW"
    RECONSIDER = "RECONSIDER"


# Industry sector constants
class Industry:
    TECHNOLOGY = "technology"
    HEALTHCARE = "healthcare"
    FINANCIAL_SERVICES = "financial_services"
    MANUFACTURING = "manufacturing"
    RETAIL = "retail"
    TELECOMMUNICATIONS = "telecommunications"
    ENERGY = "energy"
    DEFENSE = "defense"
    GENERAL = "general"
