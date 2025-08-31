"""
DCF Valuation Agent
"""
import logging
from typing import Dict, Any, List
from pydantic_ai import Agent, RunContext
import asyncio

from src.models.dcf import DCFAnalysis
from src.models.base import StockRequest, AnalysisSource
from src.tools.financial_data import get_financial_data, financial_data_tool
from src.tools.calculations import calc_dcf, calculate_discount_rate
from src.config import settings
from .prompts import DCF_STANDARD_PROMPT
from .get_model import get_chat_model
from src.llm_model import LLMProviders,WEBSEARCH_MODELS

logger = logging.getLogger(__name__)

# Default model configuration
DEFAULT_PROVIDER = LLMProviders.OPENAI.value
DEFAULT_MODEL = LLMProviders.OPENAI.value

# Get provider and model from settings or use defaults
provider = getattr(settings, 'provider', DEFAULT_PROVIDER)
model_name = getattr(settings, 'model_name', DEFAULT_MODEL)

# max retries
MAX_RETRIES = getattr(settings, 'max_retries', 3)

# Get the appropriate chat model
chat_model = get_chat_model(
    provider=provider,
    model_name=model_name,
    enable_web_search=model_name in WEBSEARCH_MODELS  # Only enable web search for OpenAI
)

dcf_agent = Agent(
    model=chat_model,
    system_prompt=DCF_STANDARD_PROMPT,
    output_type=DCFAnalysis
)

@dcf_agent.tool
async def get_financial_metrics(ctx: RunContext[Any], symbol: str) -> Dict[str, Any]:
    """Get financial metrics for DCF calculation"""
    try:
        data = get_financial_data(symbol)
        return {
            "current_price": data.get("current_price", 0),
            "free_cash_flow": data.get("free_cash_flow", 0),
            "shares_outstanding": data.get("shares_outstanding", 1),
            "beta": data.get("beta", 1.0),
            "revenue_growth": data.get("revenue_growth", 0.10),
            "total_debt": data.get("total_debt", 0),
            "total_cash": data.get("total_cash", 0),
            "market_cap": data.get("market_cap", 0),
            "historical_growth": financial_data_tool.calculate_growth_rate(symbol)
        }
    except Exception as e:
        logger.error(f"Error getting financial metrics: {e}")
        return {}


@dcf_agent.tool
async def calculate_intrinsic_value(
    ctx: RunContext[Any],
    free_cash_flow: float,
    growth_rate: float,
    discount_rate: float,
    shares_outstanding: float
) -> float:
    """Calculate DCF intrinsic value"""
    try:
        return calc_dcf(
            free_cash_flow=free_cash_flow,
            growth_rate=growth_rate,
            discount_rate=discount_rate,
            shares_outstanding=shares_outstanding
        )
    except Exception as e:
        logger.error(f"Error calculating intrinsic value: {e}")
        return 0.0


async def perform_dcf_analysis(request: StockRequest) -> DCFAnalysis:
    """
    Perform DCF valuation on a company using AI agent with web search
    
    Args:
        request: Stock request with symbol
        
    Returns:
        DCFAnalysis object with results
    """
    try:
        logger.info(f"Starting AI-powered DCF analysis for {request.symbol}")
        
        # Simple prompt for models with tool support
        prompt = f"Perform a comprehensive DCF valuation for {request.symbol}."
        breakpoint()
        for i in range(MAX_RETRIES):
            try:
                result = await dcf_agent.run(prompt)
                break
            except Exception as e:
                logger.error(f"Error in DCF analysis attempt {i+1}: {e}")
                if i < MAX_RETRIES - 1:
                    await asyncio.sleep(1)

        # The agent should return a DCFAnalysis object
        if isinstance(result.output, DCFAnalysis):
            logger.info(f"DCF analysis complete for {request.symbol}")
            # Ensure symbol is set
            result.output.symbol = request.symbol
            return result.output
        else:
            # Fallback to manual calculation if agent fails
            logger.warning(f"Agent did not return proper DCF analysis, using fallback")
            return await _perform_manual_dcf(request)
        
    except Exception as e:
        logger.error(f"Error in AI DCF analysis for {request.symbol}: {e}")
        # Fallback to manual calculation
        return await _perform_manual_dcf(request)


async def _perform_manual_dcf(request: StockRequest) -> DCFAnalysis:
    """
    Fallback manual DCF calculation when AI agent fails
    
    Args:
        request: Stock request with symbol
        
    Returns:
        DCFAnalysis object with results
    """
    try:
        # Get financial data directly
        financial_data = get_financial_data(request.symbol)
        
        # Extract key metrics
        current_price = financial_data.get("current_price", 0)
        free_cash_flow = financial_data.get("free_cash_flow", 0)
        shares_outstanding = financial_data.get("shares_outstanding", 1)
        
        # Calculate growth rate from historical data
        growth_rate = financial_data_tool.calculate_growth_rate(request.symbol)
        if growth_rate <= 0:
            growth_rate = financial_data.get("revenue_growth", 0.10)
        
        # Calculate discount rate
        discount_rate = calculate_discount_rate(financial_data)
        
        # Ensure valid FCF
        if free_cash_flow <= 0:
            net_income = financial_data.get("net_income", 0)
            if net_income > 0:
                free_cash_flow = net_income * 0.8
            else:
                free_cash_flow = 1000000  # Default $1M
        
        # Calculate intrinsic value
        intrinsic_value = calc_dcf(
            free_cash_flow=free_cash_flow,
            growth_rate=growth_rate,
            discount_rate=discount_rate,
            shares_outstanding=shares_outstanding
        )
        
        # Create result with manual calculation note
        sources = [
            AnalysisSource(
                url="Manual calculation",
                title="Fallback DCF calculation using historical data",
                date=None
            )
        ]
        
        result = DCFAnalysis(
            symbol=request.symbol,
            current_price=current_price,
            intrinsic_value=intrinsic_value,
            growth_rate_used=growth_rate,
            discount_rate_used=discount_rate,
            terminal_growth_rate=settings.terminal_growth,
            free_cash_flow=free_cash_flow,
            sources=sources
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error in manual DCF calculation: {e}")
        return _create_default_dcf(request.symbol, [])


def _create_default_dcf(symbol: str, sources: List[AnalysisSource]) -> DCFAnalysis:
    """
    Create a default DCF analysis for error cases
    
    Args:
        symbol: Stock ticker symbol
        sources: List of data sources
        
    Returns:
        Default DCFAnalysis object
    """
    return DCFAnalysis(
        symbol=symbol,
        current_price=100.0,
        intrinsic_value=120.0,
        growth_rate_used=0.10,
        discount_rate_used=0.08,
        terminal_growth_rate=settings.terminal_growth,
        free_cash_flow=1000000,
        sources=sources
    )