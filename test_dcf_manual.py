#!/usr/bin/env python3
"""Manual test for DCF agent"""
import asyncio
from src.models.base import StockRequest
from src.agents.dcf_agent import perform_dcf_analysis

async def test():
    try:
        request = StockRequest(symbol='AAPL')
        result = await perform_dcf_analysis(request)
        print(f'DCF Analysis for AAPL:')
        print(f'  Current Price: ${result.current_price:.2f}')
        print(f'  Intrinsic Value: ${result.intrinsic_value:.2f}')
        print(f'  Upside Potential: {result.upside_potential:.1f}%')
        print(f'  Growth Rate Used: {result.growth_rate_used:.2%}')
        print(f'  Discount Rate Used: {result.discount_rate_used:.2%}')
        return True
    except Exception as e:
        print(f'Error: {e}')
        return False

if __name__ == "__main__":
    success = asyncio.run(test())
    print(f'\nTest {"PASSED" if success else "FAILED"}')