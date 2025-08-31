"""
Tests for SWOT Agent with Google Gemini 2.5 Flash
"""
import asyncio
import sys
# add src to path
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from pydantic_ai import Agent

from src.models.swot import SWOTAnalysis
from src.models.base import StockRequest, AnalysisSource
from src.agents.swot_agent import perform_swot_analysis, swot_agent


class TestSWOTAgentGemini:
    """Test SWOT agent with Gemini 2.5 Flash model"""
    
    @pytest.fixture
    def mock_settings(self):
        """Mock settings to use Gemini model"""
        with patch('src.agents.swot_agent.settings') as mock:
            mock.model_provider = "gemini-2.5-flash"
            yield mock
    
    @pytest.fixture
    def mock_financial_data(self):
        """Mock financial data response"""
        return {
            "symbol": "AAPL",
            "current_price": 195.89,
            "market_cap": 3036000000000,
            "revenue": 383000000000,
            "net_income": 97000000000,
            "operating_margin": 0.301,
            "debt_to_equity": 1.95,
            "current_ratio": 0.94,
            "pe_ratio": 31.3,
            "revenue_growth": 0.08,
            "earnings_growth": 0.09
        }
    
    @pytest.fixture
    def mock_search_results(self):
        """Mock search results"""
        return [
            AnalysisSource(
                url="https://example.com/apple-swot",
                title="Apple SWOT Analysis 2024",
                content="Apple strengths include brand loyalty and ecosystem..."
            ),
            AnalysisSource(
                url="https://example.com/apple-analysis",
                title="Apple Competitive Analysis",
                content="Apple faces competition from Samsung and Google..."
            )
        ]
    
    @pytest.mark.asyncio
    async def test_swot_agent_initialization_with_gemini(self, mock_settings):
        """Test that SWOT agent initializes with Gemini model"""
        # Create a new agent with Gemini
        test_agent = Agent(
            model="gemini-2.5-flash",
            system_prompt="""You are a financial analyst specializing in SWOT analysis.""",
            output_type=SWOTAnalysis
        )
        
        assert test_agent.model is not None  # Model is initialized
        assert test_agent.output_type == SWOTAnalysis
    
    @pytest.mark.asyncio
    async def test_swot_analysis_structure(self, mock_settings, mock_financial_data, mock_search_results):
        """Test SWOT analysis returns correct structure"""
        request = StockRequest(symbol="AAPL")
        
        with patch('src.agents.swot_agent.get_financial_data') as mock_get_data:
            mock_get_data.return_value = mock_financial_data
            
            with patch('src.agents.swot_agent.search_web') as mock_search:
                mock_search.return_value = mock_search_results
                
                # Mock the agent run to return a valid SWOT analysis
                with patch.object(swot_agent, 'run') as mock_run:
                    mock_run.return_value = SWOTAnalysis(
                        symbol="AAPL",
                        strengths=[
                            "Strong brand loyalty and ecosystem",
                            "High profit margins (30.1% operating margin)",
                            "Massive market cap of $3.04 trillion"
                        ],
                        weaknesses=[
                            "High dependency on iPhone sales",
                            "Premium pricing limits market reach",
                            "Current ratio below 1 (0.94)"
                        ],
                        opportunities=[
                            "Growth in services segment",
                            "Expansion in emerging markets",
                            "AI and machine learning integration"
                        ],
                        threats=[
                            "Intense competition from Android",
                            "Regulatory scrutiny in multiple regions",
                            "Supply chain dependencies"
                        ],
                        sources=mock_search_results
                    )
                    
                    result = await perform_swot_analysis(request)
        
        assert isinstance(result, SWOTAnalysis)
        assert result.symbol == "AAPL"
        assert len(result.strengths) >= 3
        assert len(result.weaknesses) >= 3
        assert len(result.opportunities) >= 3
        assert len(result.threats) >= 3
        assert all(isinstance(s, str) for s in result.strengths)
        assert all(isinstance(w, str) for w in result.weaknesses)
        assert all(isinstance(o, str) for o in result.opportunities)
        assert all(isinstance(t, str) for t in result.threats)
    
    @pytest.mark.asyncio
    async def test_swot_with_different_companies(self, mock_settings):
        """Test SWOT analysis with different company types"""
        test_cases = [
            ("TSLA", "Tesla", "automotive", "EV market"),
            ("GOOGL", "Google", "technology", "search dominance"),
            ("JPM", "JPMorgan", "financial", "banking leadership")
        ]
        
        for symbol, name, industry, strength_keyword in test_cases:
            request = StockRequest(symbol=symbol)
            
            mock_data = {
                "symbol": symbol,
                "current_price": 200.0,
                "market_cap": 500000000000,
                "revenue": 100000000000,
                "net_income": 10000000000,
                "operating_margin": 0.15
            }
            
            with patch('src.agents.swot_agent.get_financial_data') as mock_get_data:
                mock_get_data.return_value = mock_data
                
                with patch('src.agents.swot_agent.search_web') as mock_search:
                    mock_search.return_value = []
                    
                    result = await perform_swot_analysis(request)
            
            assert isinstance(result, SWOTAnalysis)
            assert result.symbol == symbol
            assert len(result.strengths) > 0
    
    @pytest.mark.asyncio
    async def test_swot_error_handling(self, mock_settings):
        """Test SWOT agent handles errors gracefully"""
        request = StockRequest(symbol="ERROR")
        
        with patch('src.agents.swot_agent.get_financial_data') as mock_data:
            mock_data.side_effect = Exception("API Error")
            
            result = await perform_swot_analysis(request)
        
        # Should return default SWOT analysis on error
        assert isinstance(result, SWOTAnalysis)
        assert result.symbol == "ERROR"
        assert len(result.strengths) == 3  # Default has 3 items
        assert len(result.weaknesses) == 3
        assert len(result.opportunities) == 3
        assert len(result.threats) == 3
    
    @pytest.mark.asyncio
    async def test_swot_with_poor_financials(self, mock_settings):
        """Test SWOT analysis with company having poor financials"""
        request = StockRequest(symbol="POOR")
        
        poor_data = {
            "symbol": "POOR",
            "current_price": 5.0,
            "market_cap": 100000000,  # Small cap
            "revenue": 10000000,
            "net_income": -5000000,  # Negative income
            "operating_margin": -0.10,  # Negative margin
            "debt_to_equity": 5.0,  # High debt
            "current_ratio": 0.5  # Poor liquidity
        }
        
        with patch('src.agents.swot_agent.get_financial_data') as mock_data:
            mock_data.return_value = poor_data
            
            with patch('src.agents.swot_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                # Mock agent to return appropriate SWOT for poor financials
                with patch.object(swot_agent, 'run') as mock_run:
                    mock_run.return_value = SWOTAnalysis(
                        symbol="POOR",
                        strengths=["Potential turnaround candidate", "Low stock price", "Small size allows agility"],
                        weaknesses=["Negative profitability", "High debt levels", "Poor liquidity"],
                        opportunities=["Cost reduction potential", "Market consolidation", "Strategic partnership"],
                        threats=["Bankruptcy risk", "Delisting possibility", "Competitor pressure"],
                        sources=[]
                    )
                    
                    result = await perform_swot_analysis(request)
        
        assert result.symbol == "POOR"
        # Check that weaknesses reflect poor financials
        assert any("debt" in w.lower() or "negative" in w.lower() for w in result.weaknesses)
    
    @pytest.mark.asyncio
    async def test_swot_validation_error_handling(self, mock_settings):
        """Test SWOT handles validation errors from agent"""
        request = StockRequest(symbol="VALID")
        
        with patch('src.agents.swot_agent.get_financial_data') as mock_data:
            mock_data.return_value = {"symbol": "VALID", "current_price": 100}
            
            with patch('src.agents.swot_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                # Mock agent to return invalid data that causes ValidationError
                with patch.object(swot_agent, 'run') as mock_run:
                    mock_run.return_value = {"invalid": "data"}  # Not a SWOTAnalysis
                    
                    result = await perform_swot_analysis(request)
        
        # Should return default SWOT on validation error
        assert isinstance(result, SWOTAnalysis)
        assert result.symbol == "VALID"
        assert result.strengths == ["Strong market position", "Established brand", "Positive cash flow"]

    @pytest.mark.skipif(
        not os.getenv("GOOGLE_API_KEY"),
        reason="GOOGLE_API_KEY not set - skipping live test"
    )
    @pytest.mark.asyncio
    async def test_swot_agent_live_gemini(self):
        """Test SWOT agent with live Gemini API (requires API key)"""
        request = StockRequest(symbol="NVDA")
        
        # Use minimal mocking - just the financial data
        test_data = {
            "symbol": "NVDA",
            "current_price": 900.0,
            "market_cap": 2200000000000,
            "revenue": 60000000000,
            "net_income": 30000000000,
            "operating_margin": 0.50,
            "revenue_growth": 1.25  # 125% growth
        }
        
        with patch('src.agents.swot_agent.get_financial_data') as mock_data:
            mock_data.return_value = test_data
            
            with patch('src.agents.swot_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                # Create agent with actual Gemini model
                with patch('src.agents.swot_agent.settings') as mock_settings:
                    mock_settings.model_provider = "gemini-2.5-flash"
                    breakpoint()
                    # Create real agent and run it
                    swot_prompt = """You are a financial analyst specializing in SWOT analysis.
    Analyze the provided company data and search results to identify:
    - Strengths: Internal positive factors (competitive advantages, strong financials, market position)
    - Weaknesses: Internal negative factors (debt, declining margins, operational issues)
    - Opportunities: External positive factors (market growth, trends, expansion potential)
    - Threats: External negative factors (competition, regulations, market risks)
    
    Return a structured JSON matching the SWOTAnalysis schema with at least 3 items in each category.
    Be specific and data-driven in your analysis."""
                    real_agent = Agent(
                        model="gemini-2.5-flash",
                        system_prompt=swot_prompt,
                        output_type=SWOTAnalysis
                    )

                    with patch.object(swot_agent, 'run', real_agent.run):
                        result = await perform_swot_analysis(request)
        
        assert isinstance(result, SWOTAnalysis)
        assert result.symbol == "NVDA"
        assert len(result.strengths) >= 3
        # NVIDIA should have AI/GPU mentioned in strengths
        assert any("ai" in s.lower() or "gpu" in s.lower() for s in result.strengths)

if __name__ == "__main__":
    
    asyncio.run(TestSWOTAgentGemini().test_swot_agent_live_gemini())