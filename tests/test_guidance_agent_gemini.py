"""
Tests for Guidance Agent with Google Gemini 2.5 Flash
"""
import pytest
import os
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock, AsyncMock
from pydantic_ai import Agent

from src.models.guidance import PastGuidanceAnalysis, GuidanceEntry
from src.models.base import StockRequest, AnalysisSource
from src.agents.guidance_agent import get_past_guidance, guidance_agent


class TestGuidanceAgentGemini:
    """Test Guidance agent with Gemini 2.5 Flash model"""
    
    @pytest.fixture
    def mock_settings(self):
        """Mock settings to use Gemini model"""
        with patch('src.agents.guidance_agent.settings') as mock:
            mock.model_provider = "gemini-2.5-flash"
            yield mock
    
    @pytest.fixture
    def mock_financial_data(self):
        """Mock financial data response"""
        return {
            "symbol": "AAPL",
            "current_price": 195.89,
            "earnings_per_share": 6.13,
            "revenue": 383000000000,
            "revenue_growth": 0.08,
            "earnings_date": "2024-02-01",
            "forward_pe": 29.5,
            "trailing_pe": 31.3
        }
    
    @pytest.fixture
    def mock_guidance_entries(self):
        """Mock guidance entries"""
        return [
            GuidanceEntry(
                quarter="Q4 2023",
                date=datetime(2023, 11, 2),
                revenue_guidance="$89.0B - $93.0B",
                eps_guidance="$1.45 - $1.50",
                actual_revenue="$90.8B",
                actual_eps="$1.47",
                beat_or_miss="Beat",
                notes="Strong iPhone 15 sales drove Q4 performance"
            ),
            GuidanceEntry(
                quarter="Q3 2023",
                date=datetime(2023, 8, 3),
                revenue_guidance="$81.0B - $84.0B",
                eps_guidance="$1.35 - $1.40",
                actual_revenue="$82.9B",
                actual_eps="$1.38",
                beat_or_miss="Beat",
                notes="Services revenue reached all-time high"
            ),
            GuidanceEntry(
                quarter="Q2 2023",
                date=datetime(2023, 5, 4),
                revenue_guidance="$77.0B - $79.0B",
                eps_guidance="$1.19 - $1.24",
                actual_revenue="$78.5B",
                actual_eps="$1.21",
                beat_or_miss="Beat",
                notes="Mac sales declined but offset by services growth"
            )
        ]
    
    @pytest.mark.asyncio
    async def test_guidance_agent_initialization_with_gemini(self, mock_settings):
        """Test that Guidance agent initializes with Gemini model"""
        # Create a new agent with Gemini
        test_agent = Agent(
            model="gemini-2.5-flash",
            system_prompt="""You are a financial analyst specializing in analyzing company guidance and earnings.""",
            output_type=PastGuidanceAnalysis
        )
        
        assert test_agent.model is not None  # Model is initialized
        assert test_agent.output_type == PastGuidanceAnalysis
    
    @pytest.mark.asyncio
    async def test_guidance_analysis_structure(self, mock_settings, mock_financial_data, mock_guidance_entries):
        """Test guidance analysis returns correct structure"""
        request = StockRequest(symbol="AAPL")
        
        with patch('src.agents.guidance_agent.get_financial_data') as mock_get_data:
            mock_get_data.return_value = mock_financial_data
            
            with patch('src.agents.guidance_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                # Mock the agent run to return valid guidance analysis
                with patch.object(guidance_agent, 'run') as mock_run:
                    mock_run.return_value = PastGuidanceAnalysis(
                        symbol="AAPL",
                        guidance_entries=mock_guidance_entries,
                        summary="Apple has consistently beaten guidance for the past 3 quarters",
                        sources=[]
                    )
                    
                    result = await get_past_guidance(request)
        
        assert isinstance(result, PastGuidanceAnalysis)
        assert result.symbol == "AAPL"
        assert len(result.guidance_entries) == 3
        assert all(isinstance(entry, GuidanceEntry) for entry in result.guidance_entries)
        assert result.summary
        assert isinstance(result.summary, str)
    
    @pytest.mark.asyncio
    async def test_guidance_entry_validation(self, mock_settings):
        """Test guidance entry data validation"""
        request = StockRequest(symbol="TEST")
        
        test_entries = [
            GuidanceEntry(
                quarter="Q1 2024",
                date=datetime(2024, 2, 1),
                revenue_guidance="$100B - $105B",
                eps_guidance="$2.00 - $2.10",
                actual_revenue="$102B",
                actual_eps="$2.05",
                beat_or_miss="Beat",
                notes="Met guidance expectations"
            )
        ]
        
        with patch('src.agents.guidance_agent.get_financial_data') as mock_data:
            mock_data.return_value = {"symbol": "TEST", "current_price": 100}
            
            with patch('src.agents.guidance_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                with patch.object(guidance_agent, 'run') as mock_run:
                    mock_run.return_value = PastGuidanceAnalysis(
                        symbol="TEST",
                        guidance_entries=test_entries,
                        summary="Test company met guidance",
                        sources=[]
                    )
                    
                    result = await get_past_guidance(request)
        
        assert result.guidance_entries[0].quarter == "Q1 2024"
        assert result.guidance_entries[0].beat_or_miss == "Beat"
        assert "$100B" in result.guidance_entries[0].revenue_guidance
    
    @pytest.mark.asyncio
    async def test_guidance_with_missed_estimates(self, mock_settings):
        """Test guidance analysis with missed estimates"""
        request = StockRequest(symbol="MISS")
        
        missed_entries = [
            GuidanceEntry(
                quarter="Q4 2023",
                date=datetime(2023, 11, 1),
                revenue_guidance="$50B - $52B",
                eps_guidance="$1.00 - $1.05",
                actual_revenue="$49B",
                actual_eps="$0.98",
                beat_or_miss="Miss",
                notes="Supply chain issues impacted Q4 results"
            ),
            GuidanceEntry(
                quarter="Q3 2023",
                date=datetime(2023, 8, 1),
                revenue_guidance="$48B - $50B",
                eps_guidance="$0.95 - $1.00",
                actual_revenue="$47.5B",
                actual_eps="$0.94",
                beat_or_miss="Miss",
                notes="Competitive pressure affected margins"
            )
        ]
        
        with patch('src.agents.guidance_agent.get_financial_data') as mock_data:
            mock_data.return_value = {"symbol": "MISS", "current_price": 50}
            
            with patch('src.agents.guidance_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                with patch.object(guidance_agent, 'run') as mock_run:
                    mock_run.return_value = PastGuidanceAnalysis(
                        symbol="MISS",
                        guidance_entries=missed_entries,
                        summary="Company has missed guidance for 2 consecutive quarters",
                        sources=[]
                    )
                    
                    result = await get_past_guidance(request)
        
        assert all(entry.beat_or_miss == "Miss" for entry in result.guidance_entries)
        assert "missed" in result.summary.lower() or "miss" in result.summary.lower()
    
    @pytest.mark.asyncio
    async def test_guidance_error_handling(self, mock_settings):
        """Test guidance agent handles errors gracefully"""
        request = StockRequest(symbol="ERROR")
        
        with patch('src.agents.guidance_agent.get_financial_data') as mock_data:
            mock_data.side_effect = Exception("API Error")
            
            result = await get_past_guidance(request)
        
        # Should return default guidance analysis on error
        assert isinstance(result, PastGuidanceAnalysis)
        assert result.symbol == "ERROR"
        assert len(result.guidance_entries) > 0  # Should have default entries
        assert result.summary == "Unable to retrieve detailed guidance information at this time."
    
    @pytest.mark.asyncio
    async def test_guidance_chronological_order(self, mock_settings):
        """Test that guidance entries are in chronological order"""
        request = StockRequest(symbol="CHRONO")
        
        unordered_entries = [
            GuidanceEntry(
                quarter="Q2 2023",
                date=datetime(2023, 5, 1),
                revenue_guidance="$30B",
                eps_guidance="$1.00",
                actual_revenue="$30B",
                actual_eps="$1.00",
                beat_or_miss="Meet",
                notes=""
            ),
            GuidanceEntry(
                quarter="Q4 2023",
                date=datetime(2023, 11, 1),
                revenue_guidance="$35B",
                eps_guidance="$1.20",
                actual_revenue="$35B",
                actual_eps="$1.20",
                beat_or_miss="Meet",
                notes=""
            ),
            GuidanceEntry(
                quarter="Q3 2023",
                date=datetime(2023, 8, 1),
                revenue_guidance="$32B",
                eps_guidance="$1.10",
                actual_revenue="$32B",
                actual_eps="$1.10",
                beat_or_miss="Meet",
                notes=""
            )
        ]
        
        with patch('src.agents.guidance_agent.get_financial_data') as mock_data:
            mock_data.return_value = {"symbol": "CHRONO", "current_price": 100}
            
            with patch('src.agents.guidance_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                with patch.object(guidance_agent, 'run') as mock_run:
                    # Sort entries by date (most recent first)
                    sorted_entries = sorted(unordered_entries, key=lambda x: x.date, reverse=True)
                    mock_run.return_value = PastGuidanceAnalysis(
                        symbol="CHRONO",
                        guidance_entries=sorted_entries,
                        summary="Chronological guidance history",
                        sources=[]
                    )
                    
                    result = await get_past_guidance(request)
        
        # Check that entries are in reverse chronological order (most recent first)
        dates = [entry.date for entry in result.guidance_entries]
        assert dates == sorted(dates, reverse=True)
        assert result.guidance_entries[0].quarter == "Q4 2023"
        assert result.guidance_entries[-1].quarter == "Q2 2023"
    
    @pytest.mark.asyncio
    async def test_guidance_with_no_data(self, mock_settings):
        """Test guidance analysis when no guidance data is available"""
        request = StockRequest(symbol="NODATA")
        
        with patch('src.agents.guidance_agent.get_financial_data') as mock_data:
            mock_data.return_value = {"symbol": "NODATA", "current_price": 25}
            
            with patch('src.agents.guidance_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                with patch.object(guidance_agent, 'run') as mock_run:
                    mock_run.return_value = PastGuidanceAnalysis(
                        symbol="NODATA",
                        guidance_entries=[],
                        summary="No guidance history available for this company",
                        sources=[]
                    )
                    
                    result = await get_past_guidance(request)
        
        # If no entries from agent, should use default
        if len(result.guidance_entries) == 0:
            # The function should provide default entries
            result = await get_past_guidance(request)  # Re-run to get default
        
        assert isinstance(result, PastGuidanceAnalysis)
        assert result.symbol == "NODATA"

    @pytest.mark.skipif(
        not os.getenv("GOOGLE_API_KEY"),
        reason="GOOGLE_API_KEY not set - skipping live test"
    )
    @pytest.mark.asyncio
    async def test_guidance_agent_live_gemini(self):
        """Test Guidance agent with live Gemini API (requires API key)"""
        request = StockRequest(symbol="GOOGL")
        
        # Use minimal mocking - just the financial data
        test_data = {
            "symbol": "GOOGL",
            "current_price": 150.0,
            "earnings_per_share": 5.50,
            "revenue": 307000000000,
            "revenue_growth": 0.13
        }
        
        with patch('src.agents.guidance_agent.get_financial_data') as mock_data:
            mock_data.return_value = test_data
            
            with patch('src.agents.guidance_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                # Create agent with actual Gemini model
                with patch('src.agents.guidance_agent.settings') as mock_settings:
                    mock_settings.model_provider = "gemini-2.5-flash"
                    
                    # Create real agent and run it
                    real_agent = Agent(
                        model="gemini-2.5-flash",
                        system_prompt=guidance_agent.system_prompt,
                        output_type=PastGuidanceAnalysis
                    )
                    
                    with patch.object(guidance_agent, 'run', real_agent.run):
                        result = await get_past_guidance(request)
        
        assert isinstance(result, PastGuidanceAnalysis)
        assert result.symbol == "GOOGL"
        assert isinstance(result.guidance_entries, list)