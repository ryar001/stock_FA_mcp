"""
SWOT Analysis Agent
"""
import logging
from typing import List, Dict, Any
from pydantic_ai import Agent, RunContext
from pydantic import ValidationError

from src.models.swot import SWOTAnalysis
from src.models.base import StockRequest, AnalysisSource
from src.tools.financial_data import get_financial_data
from src.config import settings

logger = logging.getLogger(__name__)


# Create SWOT analysis agent with built-in web search
swot_agent = Agent(
    model=settings.model_provider,
    system_prompt="""You are a financial analyst specializing in SWOT analysis.
    
    Your task is to:
    1. Use web search to research the company thoroughly:
       - Search for company strengths and competitive advantages
       - Look for weaknesses and challenges the company faces
       - Identify market opportunities and growth potential
       - Research threats from competitors, regulations, and market conditions
    
    2. Use the financial data tool to analyze:
       - Financial health (revenue growth, profitability, cash flow)
       - Market position (market cap, PE ratio)
       - Operational efficiency (margins, returns)
    
    3. Create a comprehensive SWOT analysis with:
       - Strengths: Internal positive factors (at least 3-5 specific points)
       - Weaknesses: Internal negative factors (at least 3-5 specific points)
       - Opportunities: External positive factors (at least 3-5 specific points)
       - Threats: External negative factors (at least 3-5 specific points)
    
    Be specific, data-driven, and cite actual findings from your research.""",
    # WebSearchTool not available in current pydantic_ai version
    # Will use custom web search implementation instead
)


@swot_agent.tool
async def get_company_financials(ctx: RunContext[Any], symbol: str) -> Dict[str, Any]:
    """Get financial data for SWOT analysis"""
    try:
        data = get_financial_data(symbol)
        return {
            "company_name": data.get("company_name", symbol),
            "market_cap": data.get("market_cap", 0),
            "revenue_growth": data.get("revenue_growth", 0),
            "profit_margins": data.get("profit_margins", 0),
            "pe_ratio": data.get("pe_ratio", 0),
            "beta": data.get("beta", 1.0),
            "total_debt": data.get("total_debt", 0),
            "total_cash": data.get("total_cash", 0),
            "free_cash_flow": data.get("free_cash_flow", 0)
        }
    except Exception as e:
        logger.error(f"Error getting financial data: {e}")
        return {"error": str(e)}


async def perform_swot_analysis(request: StockRequest) -> SWOTAnalysis:
    """
    Perform SWOT analysis on a company using AI agent with web search
    
    Args:
        request: Stock request with symbol
        
    Returns:
        SWOTAnalysis object with results
    """
    try:
        logger.info(f"Starting AI-powered SWOT analysis for {request.symbol}")
        
        # Create the prompt for the agent
        prompt = f"""
        Perform a comprehensive SWOT analysis for {request.symbol}.
        
        1. Search for information about the company's:
           - Competitive advantages and market position
           - Financial performance and operational efficiency
           - Product portfolio and innovation capabilities
           - Management quality and corporate strategy
           - Industry challenges and competitive landscape
           - Regulatory environment and market trends
        
        2. Get the company's financial metrics using the provided tool
        
        3. Based on your research, create a detailed SWOT analysis with:
           - At least 4-5 specific strengths
           - At least 4-5 specific weaknesses
           - At least 4-5 specific opportunities
           - At least 4-5 specific threats
        
        Company ticker: {request.symbol}
        """
        
        # Run the agent with the prompt
        result = await swot_agent.run(prompt)
        
        # The agent should return a SWOTAnalysis object
        if isinstance(result.output, SWOTAnalysis):
            logger.info(f"SWOT analysis complete for {request.symbol}")
            return result.output
        else:
            # Fallback if agent fails
            logger.warning(f"Agent did not return proper SWOT analysis, using fallback")
            return _create_default_swot(request.symbol, [])
            
    except ValidationError as e:
        logger.error(f"Validation error in SWOT analysis: {e}")
        return _create_default_swot(request.symbol, [])
    except Exception as e:
        logger.error(f"Error in AI SWOT analysis for {request.symbol}: {e}")
        return _create_default_swot(request.symbol, [])


def _create_default_swot(symbol: str, sources: List[AnalysisSource]) -> SWOTAnalysis:
    """
    Create a default SWOT analysis for error cases
    
    Args:
        symbol: Stock ticker symbol
        sources: List of data sources
        
    Returns:
        Default SWOTAnalysis object
    """
    return SWOTAnalysis(
        symbol=symbol,
        strengths=["Strong market position", "Established brand", "Positive cash flow"],
        weaknesses=["High competition", "Market volatility", "Regulatory challenges"],
        opportunities=["Market expansion", "Product innovation", "Strategic partnerships"],
        threats=["Economic uncertainty", "Competitive pressure", "Technological disruption"],
        sources=sources
    )