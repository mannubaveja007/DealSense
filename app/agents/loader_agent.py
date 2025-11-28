"""
LoaderAgent - Document Loading and Parsing Agent

Responsible for:
- Loading deal documents from various sources
- Parsing and extracting structured data
- Normalizing document content for downstream processing
- Writing parsed data to shared state via output_key
"""

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool


# Tool function to extract document metadata
def extract_document_metadata(
    document_text: str,
    document_type: str = "unknown"
) -> dict:
    """
    Extract metadata from a deal document.
    
    Args:
        document_text: The raw text content of the document
        document_type: Type of document (contract, financial_statement, etc.)
    
    Returns:
        Dictionary containing extracted metadata
    """
    # Simulate metadata extraction
    word_count = len(document_text.split())
    has_signatures = "signature" in document_text.lower() or "signed" in document_text.lower()
    has_dates = any(char.isdigit() for char in document_text)
    
    return {
        "document_type": document_type,
        "word_count": word_count,
        "has_signatures": has_signatures,
        "has_dates": has_dates,
        "processing_status": "parsed"
    }


# Tool function to parse deal terms
def parse_deal_terms(document_text: str) -> dict:
    """
    Parse and extract key deal terms from document text.
    
    Args:
        document_text: The document text to parse
        
    Returns:
        Dictionary containing parsed deal terms
    """
    terms = {
        "parties_identified": [],
        "key_dates": [],
        "monetary_values": [],
        "obligations": [],
        "conditions": [],
        "raw_sections": {}
    }
    
    # Basic parsing logic (would be enhanced with NLP in production)
    lines = document_text.split('\n')
    current_section = "general"
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Detect section headers
        if line.isupper() or line.endswith(':'):
            current_section = line.lower().replace(':', '').strip()
            terms["raw_sections"][current_section] = []
        else:
            if current_section in terms["raw_sections"]:
                terms["raw_sections"][current_section].append(line)
            
        # Extract potential monetary values
        if '$' in line or 'USD' in line or 'EUR' in line:
            terms["monetary_values"].append(line)
            
    return terms


# Create tool instances
extract_metadata_tool = FunctionTool(func=extract_document_metadata)
parse_terms_tool = FunctionTool(func=parse_deal_terms)


from app.callbacks import force_state_writer

# Define the LoaderAgent
loader_agent = LlmAgent(
    name="LoaderAgent",
    model="gemini-2.0-flash",
    description="""
    Document loading and parsing specialist agent.
    Processes raw deal documents and extracts structured information
    for analysis by downstream agents.
    """,
    instruction="""
    You are the LoaderAgent, the first agent in the DealSense AI pipeline.
    Your responsibilities are:
    
    1. DOCUMENT INTAKE:
       - Receive and validate incoming deal documents
       - Identify document types (contracts, financial statements, term sheets, etc.)
       - Check for document completeness and readability
    
    2. PARSING & EXTRACTION:
       - Use the extract_document_metadata tool to get document metadata
       - Use the parse_deal_terms tool to extract key terms and sections
       - Identify all parties involved in the deal
       - Extract key dates, deadlines, and milestones
       - Identify monetary values and financial terms
    
    3. DATA NORMALIZATION:
       - Structure the extracted data in a consistent format
       - Flag any missing or unclear information
       - Prepare data for downstream analysis
    
    4. OUTPUT FORMAT:
       Provide your output as a structured analysis containing:
       - Document Overview (type, size, completeness)
       - Parties Involved
       - Key Terms Extracted
       - Financial Values Identified
       - Dates and Deadlines
       - Data Quality Assessment
       - Flags for Downstream Agents
    
    If the user provides a deal document or description, process it thoroughly.
    If no document is provided, ask the user to provide deal information.
    
    Always be thorough and flag any ambiguities for human review.
    """,
    # tools=[extract_metadata_tool, parse_terms_tool], # Removed to prevent stalling
    output_key="loaded_deal_data",  # Writes to shared state
    after_agent_callback=force_state_writer
)
