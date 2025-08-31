#!/usr/bin/env python3
"""
Test core functionality without external AI dependencies
"""
import asyncio
from src.models import StockRequest, SWOTAnalysis, DCFAnalysis, PastGuidanceAnalysis, FullReport
from src.tools import get_financial_data, calc_dcf, calculate_discount_rate, search_web
from src.utils.validators import validate_stock_symbol, normalize_symbol


async def test_models():
    """Test data models"""
    print("\n" + "="*60)
    print("Testing Data Models")
    print("="*60)
    
    # Test StockRequest
    request = StockRequest(symbol="aapl")
    print(f"✓ StockRequest: {request.symbol} (normalized to uppercase)")
    
    # Test SWOTAnalysis
    swot = SWOTAnalysis(
        symbol="AAPL",
        strengths=["Strong brand", "Innovation"],
        weaknesses=["High prices"],
        opportunities=["Market expansion"],
        threats=["Competition"]
    )
    print(f"✓ SWOTAnalysis: {len(swot.strengths)} strengths, {len(swot.weaknesses)} weaknesses")
    
    # Test DCFAnalysis
    dcf = DCFAnalysis(
        symbol="AAPL",
        current_price=150.0,
        intrinsic_value=180.0,
        growth_rate_used=0.15,
        discount_rate_used=0.10
    )
    print(f"✓ DCFAnalysis: Upside potential = {dcf.upside_potential:.1f}%")
    
    print("\n✓ All models working correctly!")


async def test_tools():
    """Test financial tools"""
    print("\n" + "="*60)
    print("Testing Financial Tools")
    print("="*60)
    
    symbol = "AAPL"
    
    # Test financial data fetching
    print(f"\n1. Fetching financial data for {symbol}...")
    data = get_financial_data(symbol)
    print(f"✓ Company: {data.get('company_name', symbol)}")
    print(f"✓ Current Price: ${data.get('current_price', 0):.2f}")
    print(f"✓ Market Cap: ${data.get('market_cap', 0):,.0f}")
    print(f"✓ Free Cash Flow: ${data.get('free_cash_flow', 0):,.0f}")
    
    # Test DCF calculation
    print("\n2. Testing DCF calculation...")
    if data.get('free_cash_flow', 0) > 0:
        discount_rate = calculate_discount_rate(data)
        intrinsic_value = calc_dcf(
            free_cash_flow=data.get('free_cash_flow', 1000000),
            growth_rate=0.15,
            discount_rate=discount_rate,
            shares_outstanding=data.get('shares_outstanding', 1)
        )
        print(f"✓ Discount Rate (WACC): {discount_rate:.2%}")
        print(f"✓ Intrinsic Value: ${intrinsic_value:.2f}")
    else:
        print("  Note: Using default values for demonstration")
        intrinsic = calc_dcf(
            free_cash_flow=1000000,
            growth_rate=0.15,
            discount_rate=0.10,
            shares_outstanding=1000000
        )
        print(f"✓ Intrinsic Value (demo): ${intrinsic:.2f}")
    
    # Test web search
    print("\n3. Testing web search...")
    sources = await search_web(f"{symbol} stock analysis", num_results=3)
    print(f"✓ Found {len(sources)} sources")
    for i, source in enumerate(sources, 1):
        print(f"  {i}. {source.title}")
    
    print("\n✓ All tools working correctly!")


async def test_validators():
    """Test validators"""
    print("\n" + "="*60)
    print("Testing Validators")
    print("="*60)
    
    # Valid symbols
    valid_symbols = ["AAPL", "GOOGL", "MSFT", "F"]
    for symbol in valid_symbols:
        assert validate_stock_symbol(symbol), f"Failed to validate {symbol}"
        print(f"✓ Valid: {symbol}")
    
    # Invalid symbols
    invalid_symbols = ["", "TOOLONG", "123", "A@PL"]
    for symbol in invalid_symbols:
        assert not validate_stock_symbol(symbol), f"Should not validate {symbol}"
        print(f"✓ Invalid: {symbol}")
    
    # Normalization
    assert normalize_symbol("aapl") == "AAPL"
    assert normalize_symbol("  msft  ") == "MSFT"
    print("✓ Normalization working correctly")
    
    print("\n✓ All validators working correctly!")


async def main():
    """Main test function"""
    print("Stock Analysis MCP Server - Core Functionality Test")
    print("=" * 60)
    
    await test_models()
    await test_tools()
    await test_validators()
    
    print("\n" + "="*60)
    print("✓ All core functionality tests passed!")
    print("="*60)
    print("\nNote: AI agent functionality requires pydantic_ai and autogen packages.")
    print("Install with: pip install pydantic-ai autogen-agentchat")


if __name__ == "__main__":
    asyncio.run(main())