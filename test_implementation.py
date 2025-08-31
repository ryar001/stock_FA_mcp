#!/usr/bin/env python3
"""
Test script to verify the Stock Analysis MCP Server implementation
"""
import asyncio
import sys
from src.models import StockRequest
from src.agents import (
    perform_swot_analysis,
    perform_dcf_analysis,
    get_past_guidance,
    generate_full_report
)


async def test_individual_agents():
    """Test individual agents"""
    symbol = "AAPL"
    request = StockRequest(symbol=symbol)
    breakpoint()
    print(f"\n{'='*60}")
    print(f"Testing Individual Agents for {symbol}")
    print(f"{'='*60}")
    
    # Test SWOT Agent
    print("\n1. SWOT Analysis:")
    print("-" * 40)
    try:
        swot = await perform_swot_analysis(request)
        print(f"✓ Strengths: {len(swot.strengths)} items")
        print(f"✓ Weaknesses: {len(swot.weaknesses)} items")
        print(f"✓ Opportunities: {len(swot.opportunities)} items")
        print(f"✓ Threats: {len(swot.threats)} items")
        if swot.strengths:
            print(f"  Example strength: {swot.strengths[0]}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test DCF Agent
    print("\n2. DCF Valuation:")
    print("-" * 40)
    try:
        dcf = await perform_dcf_analysis(request)
        print(f"✓ Current Price: ${dcf.current_price:.2f}")
        print(f"✓ Intrinsic Value: ${dcf.intrinsic_value:.2f}")
        print(f"✓ Upside Potential: {dcf.upside_potential:.1f}%")
        print(f"✓ Growth Rate: {dcf.growth_rate_used:.1%}")
        print(f"✓ Discount Rate: {dcf.discount_rate_used:.1%}")
    except Exception as e:
        print(f"✗ Error: {e}")
    
    # Test Guidance Agent
    print("\n3. Past Guidance Analysis:")
    print("-" * 40)
    try:
        guidance = await get_past_guidance(request)
        print(f"✓ Entries: {len(guidance.entries)} quarters")
        if guidance.beat_rate:
            print(f"✓ Beat Rate: {guidance.beat_rate:.1f}%")
        if guidance.entries:
            print(f"  Latest: {guidance.entries[0].guidance_summary}")
    except Exception as e:
        print(f"✗ Error: {e}")


async def test_full_report():
    """Test full report generation"""
    symbol = "GOOGL"
    
    print(f"\n{'='*60}")
    print(f"Testing Full Report Generation for {symbol}")
    print(f"{'='*60}")
    
    try:
        report = await generate_full_report(symbol)
        
        print("\n✓ Report Generated Successfully!")
        print("-" * 40)
        print(f"Symbol: {report.symbol}")
        print(f"DCF Intrinsic Value: ${report.dcf_analysis.intrinsic_value:.2f}")
        print(f"SWOT Strengths: {len(report.swot_analysis.strengths)}")
        print(f"Guidance Entries: {len(report.past_guidance.entries)}")
        print(f"Total Sources: {len(report.sources)}")
        
        print("\n--- Executive Summary Preview ---")
        summary_lines = report.summary.split('\n')[:5]
        for line in summary_lines:
            print(line)
        
    except Exception as e:
        print(f"✗ Error generating report: {e}")


async def main():
    """Main test function"""
    print("Stock Analysis MCP Server - Implementation Test")
    print("=" * 60)
    
    # Test individual agents
    await test_individual_agents()
    
    # Test full report
    await test_full_report()
    
    print(f"\n{'='*60}")
    print("✓ All tests completed!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nTest failed with error: {e}")
        sys.exit(1)