#!/usr/bin/env python3
"""
Stock Analysis FastMCP Server
"""
import logging
from fastmcp import FastMCP

from src.config import validate_api_keys
from src.models import StockRequest
from src.agents import (
    perform_swot_analysis,
    perform_dcf_analysis,
    get_past_guidance,
    generate_full_report
)

# Configure logging
logger = logging.getLogger(__name__)

# Create FastMCP instance
mcp = FastMCP("Stock Fundamental Analysis Server")


@mcp.tool()
async def analyze_swot(symbol: str) -> dict:
    """
    Perform SWOT analysis on a company
    
    Args:
        symbol: Stock ticker symbol (e.g., AAPL, GOOGL)
        
    Returns:
        SWOT analysis with strengths, weaknesses, opportunities, and threats
    """
    try:
        logger.info(f"MCP Tool: analyze_swot called for {symbol}")
        request = StockRequest(symbol=symbol)
        result = await perform_swot_analysis(request)
        return result.model_dump()
    except Exception as e:
        logger.error(f"Error in analyze_swot: {e}")
        return {"error": str(e), "symbol": symbol}


@mcp.tool()
async def analyze_dcf(symbol: str) -> dict:
    """
    Perform DCF valuation on a company
    
    Args:
        symbol: Stock ticker symbol (e.g., AAPL, GOOGL)
        
    Returns:
        DCF analysis with intrinsic value calculation
    """
    try:
        logger.info(f"MCP Tool: analyze_dcf called for {symbol}")
        request = StockRequest(symbol=symbol)
        result = await perform_dcf_analysis(request)
        return result.model_dump()
    except Exception as e:
        logger.error(f"Error in analyze_dcf: {e}")
        return {"error": str(e), "symbol": symbol}


@mcp.tool()
async def analyze_guidance(symbol: str) -> dict:
    """
    Analyze past guidance vs consensus for a company
    
    Args:
        symbol: Stock ticker symbol (e.g., AAPL, GOOGL)
        
    Returns:
        Past guidance analysis with beat/miss history
    """
    try:
        logger.info(f"MCP Tool: analyze_guidance called for {symbol}")
        request = StockRequest(symbol=symbol)
        result = await get_past_guidance(request)
        return result.model_dump()
    except Exception as e:
        logger.error(f"Error in analyze_guidance: {e}")
        return {"error": str(e), "symbol": symbol}


@mcp.tool()
async def generate_report(symbol: str) -> dict:
    """
    Generate comprehensive fundamental analysis report
    
    Args:
        symbol: Stock ticker symbol (e.g., AAPL, GOOGL)
        
    Returns:
        Full report including DCF, SWOT, guidance analysis, and executive summary
    """
    try:
        logger.info(f"MCP Tool: generate_report called for {symbol}")
        result = await generate_full_report(symbol)
        return result.model_dump()
    except Exception as e:
        logger.error(f"Error in generate_report: {e}")
        return {"error": str(e), "symbol": symbol}


def main():
    """Main entry point for the MCP server"""
    print("=" * 60)
    print("Stock Fundamental Analysis MCP Server")
    print("=" * 60)
    
    # Validate API keys
    if not validate_api_keys():
        print("\nWARNING: OpenAI API key not configured!")
        print("Some features may not work properly.")
        print("Please set OPENAI_API_KEY in your .env file")
    else:
        print("✓ API keys validated")
    
    print("\nAvailable tools:")
    print("  - analyze_swot: Perform SWOT analysis")
    print("  - analyze_dcf: Calculate intrinsic value using DCF")
    print("  - analyze_guidance: Analyze past guidance vs consensus")
    print("  - generate_report: Generate comprehensive analysis report")
    
    print("\nStarting MCP server...")
    print("-" * 60)
    
    # Run the MCP server
    mcp.run()


if __name__ == "__main__":
    main()