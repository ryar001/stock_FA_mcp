"""
Tests for DCF Agent with Google Gemini 2.5 Flash
"""
import pytest
import sys
import asyncio
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from unittest.mock import patch
from pydantic_ai import Agent

from src.models.dcf import DCFAnalysis
from src.models.base import StockRequest
from src.agents.dcf_agent import perform_dcf_analysis


class TestDCFAgentGemini:
    """Test DCF agent with Gemini 2.5 Flash model"""
    
    @pytest.fixture
    def mock_settings(self):
        """Mock settings to use Gemini model"""
        with patch('src.agents.dcf_agent.settings') as mock:
            mock.model_provider = "gemini-2.5-flash"
            mock.terminal_growth = 0.025
            yield mock
    
    @pytest.fixture
    def mock_financial_data(self):
        """Mock financial data response"""
        return {
            "symbol": "AAPL",
            "current_price": 195.89,
            "free_cash_flow": 111000000000,
            "shares_outstanding": 15500000000,
            "beta": 1.25,
            "total_debt": 109280000000,
            "market_cap": 3036000000000,
            "revenue_growth": 0.08,
            "net_income": 97000000000,
            "revenue": 383000000000,
            "operating_margin": 0.301,
            "ebitda": 125000000000
        }
    
    @pytest.mark.asyncio
    async def test_dcf_agent_initialization_with_gemini(self, mock_settings):
        """Test that DCF agent initializes with Gemini model"""
        # Create a new agent with Gemini
        test_agent = Agent(
            model="gemini-2.5-flash",
            system_prompt="""You are a financial analyst specializing in DCF valuation.""",
            output_type=DCFAnalysis
        )
        
        assert test_agent.model is not None  # Model is initialized
        assert test_agent.output_type == DCFAnalysis
    
    @pytest.mark.asyncio
    async def test_dcf_analysis_with_mock_data(self, mock_settings, mock_financial_data):
        """Test DCF analysis with mocked financial data"""
        request = StockRequest(symbol="AAPL")
        
        with patch('src.agents.dcf_agent.get_financial_data') as mock_get_data:
            mock_get_data.return_value = mock_financial_data
            
            with patch('src.agents.dcf_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                with patch('src.agents.dcf_agent.financial_data_tool.calculate_growth_rate') as mock_growth:
                    mock_growth.return_value = 0.12
                    
                    result = await perform_dcf_analysis(request)
        
        assert isinstance(result, DCFAnalysis)
        assert result.symbol == "AAPL"
        assert result.current_price > 0
        assert result.intrinsic_value > 0
        assert 0 < result.growth_rate_used < 1
        assert 0 < result.discount_rate_used < 1
        assert result.free_cash_flow > 0
    
    @pytest.mark.asyncio
    async def test_dcf_calculation_logic(self, mock_settings):
        """Test DCF calculation with specific values"""
        request = StockRequest(symbol="TEST")
        
        test_data = {
            "symbol": "TEST",
            "current_price": 100.0,
            "free_cash_flow": 1000000000,  # $1B FCF
            "shares_outstanding": 100000000,  # 100M shares
            "beta": 1.0,
            "total_debt": 500000000,
            "market_cap": 10000000000,
            "revenue_growth": 0.15
        }
        
        with patch('src.agents.dcf_agent.get_financial_data') as mock_data:
            mock_data.return_value = test_data
            
            with patch('src.agents.dcf_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                with patch('src.agents.dcf_agent.financial_data_tool.calculate_growth_rate') as mock_growth:
                    mock_growth.return_value = 0.15
                    
                    result = await perform_dcf_analysis(request)
        
        assert result.symbol == "TEST"
        assert result.current_price == 100.0
        assert result.intrinsic_value > 0  # Should calculate a positive value
        assert result.growth_rate_used == 0.15
        assert result.free_cash_flow == 1000000000
    
    @pytest.mark.asyncio
    async def test_dcf_error_handling(self, mock_settings):
        """Test DCF agent handles errors gracefully"""
        request = StockRequest(symbol="ERROR")
        
        with patch('src.agents.dcf_agent.get_financial_data') as mock_data:
            mock_data.side_effect = Exception("API Error")
            
            result = await perform_dcf_analysis(request)
        
        # Should return default DCF analysis on error
        assert isinstance(result, DCFAnalysis)
        assert result.symbol == "ERROR"
        assert result.current_price == 100.0  # Default value
        assert result.intrinsic_value == 120.0  # Default value
    
    @pytest.mark.asyncio
    async def test_dcf_with_negative_fcf(self, mock_settings):
        """Test DCF handles negative free cash flow"""
        request = StockRequest(symbol="NEGATIVE")
        
        test_data = {
            "symbol": "NEGATIVE",
            "current_price": 50.0,
            "free_cash_flow": -500000000,  # Negative FCF
            "shares_outstanding": 100000000,
            "beta": 1.5,
            "total_debt": 1000000000,
            "market_cap": 5000000000,
            "revenue_growth": -0.05,
            "net_income": 100000000
        }
        
        with patch('src.agents.dcf_agent.get_financial_data') as mock_data:
            mock_data.return_value = test_data
            
            with patch('src.agents.dcf_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                with patch('src.agents.dcf_agent.financial_data_tool.calculate_growth_rate') as mock_growth:
                    mock_growth.return_value = -0.05
                    
                    result = await perform_dcf_analysis(request)
        
        # Should handle negative FCF by using estimate or default
        assert result.symbol == "NEGATIVE"
        assert result.free_cash_flow > 0  # Should use estimated positive value
        assert result.intrinsic_value > 0

    @pytest.mark.skipif(
        not os.getenv("GOOGLE_API_KEY"),
        reason="GOOGLE_API_KEY not set - skipping live test"
    )
    @pytest.mark.asyncio
    async def test_dcf_agent_live_gemini(self):
        """Test DCF agent with live Gemini API (requires API key)"""
        # This test will only run if GOOGLE_API_KEY is set
        request = StockRequest(symbol="MSFT")
        
        # Use minimal mocking - just the financial data
        test_data = {
            "symbol": "MSFT",
            "current_price": 430.0,
            "free_cash_flow": 59000000000,
            "shares_outstanding": 7430000000,
            "beta": 0.93,
            "total_debt": 97000000000,
            "market_cap": 3190000000000,
            "revenue_growth": 0.11
        }
        
        with patch('src.agents.dcf_agent.get_financial_data') as mock_data:
            mock_data.return_value = test_data
            
            with patch('src.agents.dcf_agent.financial_data_tool.calculate_growth_rate') as mock_growth:
                mock_growth.return_value = 0.11
                
                result = await perform_dcf_analysis(request)
        
        assert isinstance(result, DCFAnalysis)
        assert result.symbol == "MSFT"
        assert result.intrinsic_value > 0

if __name__ == "__main__":
    asyncio.run(TestDCFAgentGemini().test_dcf_agent_live_gemini())