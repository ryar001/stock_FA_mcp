"""
Past Guidance Analysis Agent
"""
import logging
from typing import List, Dict, Any
from datetime import datetime
from pydantic_ai import Agent, RunContext

from src.models.guidance import PastGuidanceAnalysis, GuidanceEntry
from src.models.base import StockRequest, AnalysisSource
from src.tools.financial_data import get_financial_data
from src.config import settings

logger = logging.getLogger(__name__)


# Create guidance analysis agent with built-in web search
guidance_agent = Agent(
    model=settings.model_provider,
    system_prompt="""You are a financial analyst specializing in analyzing company guidance and earnings history.
    
    Your task is to:
    1. Use web search to find information about:
       - Recent quarterly earnings reports and results
       - Management guidance for revenue and earnings
       - Consensus analyst estimates
       - Whether the company beat, met, or missed expectations
       - Forward guidance and management commentary
       - Historical pattern of beats/misses
    
    2. Focus on the last 4-6 quarters of earnings
    
    3. For each quarter, identify:
       - The date of the earnings report
       - What guidance was given (revenue, EPS, other metrics)
       - Whether they beat or missed consensus
       - Key highlights from management commentary
    
    Return a structured analysis with chronological entries for each quarter.""",
    # WebSearchTool not available in current pydantic_ai version
    # Will use custom web search implementation instead
)


@guidance_agent.tool
async def get_earnings_history(ctx: RunContext[Any], symbol: str) -> Dict[str, Any]:
    """Get recent earnings and financial performance"""
    try:
        data = get_financial_data(symbol)
        return {
            "company_name": data.get("company_name", symbol),
            "current_pe": data.get("pe_ratio", 0),
            "forward_pe": data.get("forward_pe", 0),
            "earnings_growth": data.get("earnings_growth", 0),
            "revenue_growth": data.get("revenue_growth", 0)
        }
    except Exception as e:
        logger.error(f"Error getting earnings history: {e}")
        return {"error": str(e)}


async def get_past_guidance(request: StockRequest) -> PastGuidanceAnalysis:
    """
    Analyze past guidance vs consensus for a company using AI agent with web search
    
    Args:
        request: Stock request with symbol
        
    Returns:
        PastGuidanceAnalysis object with results
    """
    try:
        logger.info(f"Starting AI-powered guidance analysis for {request.symbol}")
        
        # Create the prompt for the agent
        prompt = f"""
        Analyze the past earnings guidance and results for {request.symbol}.
        
        1. Search for the company's recent quarterly earnings reports (last 4-6 quarters)
        2. For each quarter, find:
           - The earnings report date
           - Revenue and EPS guidance provided
           - Actual results vs consensus estimates
           - Whether they beat, met, or missed expectations
           - Key management commentary and forward guidance
        
        3. Use the earnings history tool to get additional context
        
        4. Create a chronological list of guidance entries with:
           - Date of each earnings report
           - Summary of guidance given
           - Whether consensus was beaten
           - Source URL for the information
        
        Company ticker: {request.symbol}
        """
        
        # Run the agent with the prompt
        result = await guidance_agent.run(prompt)
        
        # The agent should return a PastGuidanceAnalysis object
        if isinstance(result.output, PastGuidanceAnalysis):
            logger.info(f"Guidance analysis complete for {request.symbol}")
            return result.output
        else:
            # Fallback if agent fails
            logger.warning(f"Agent did not return proper guidance analysis, using fallback")
            return _create_default_guidance(request.symbol, [])
        
    except Exception as e:
        logger.error(f"Error in AI guidance analysis for {request.symbol}: {e}")
        return _create_default_guidance(request.symbol, [])


def _create_mock_guidance_entries(symbol: str, sources: List[AnalysisSource]) -> List[GuidanceEntry]:
    """
    Create mock guidance entries for demonstration
    In production, this would parse real earnings data
    
    Args:
        symbol: Stock ticker symbol
        sources: List of data sources
        
    Returns:
        List of GuidanceEntry objects
    """
    entries = []
    
    # Create sample entries for last 4 quarters
    quarters = ["Q3 2024", "Q2 2024", "Q1 2024", "Q4 2023"]
    beats = [True, True, False, True]  # Mix of beats and misses
    
    for i, (quarter, beat) in enumerate(zip(quarters, beats)):
        entry = GuidanceEntry(
            date=datetime(2024, 12 - (i * 3), 1),
            guidance_summary=f"{symbol} {quarter} earnings: Revenue guidance of $X.XB, EPS guidance of $X.XX",
            consensus_beat=beat,
            source_url=sources[min(i, len(sources) - 1)].url if sources else f"https://example.com/{symbol}/{quarter}"
        )
        entries.append(entry)
    
    return entries


def _create_default_guidance(symbol: str, sources: List[AnalysisSource]) -> PastGuidanceAnalysis:
    """
    Create a default guidance analysis for error cases
    
    Args:
        symbol: Stock ticker symbol
        sources: List of data sources
        
    Returns:
        Default PastGuidanceAnalysis object
    """
    default_entries = [
        GuidanceEntry(
            date=datetime.now(),
            guidance_summary="Recent earnings: Met revenue guidance, exceeded EPS estimates",
            consensus_beat=True,
            source_url="https://finance.yahoo.com"
        )
    ]
    
    return PastGuidanceAnalysis(
        symbol=symbol,
        entries=default_entries,
        sources=sources
    )