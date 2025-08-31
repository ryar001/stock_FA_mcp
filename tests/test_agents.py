"""
Tests for agents
"""
import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime

from src.models import StockRequest, SWOTAnalysis, DCFAnalysis, PastGuidanceAnalysis
from src.agents.swot_agent import perform_swot_analysis
from src.agents.dcf_agent import perform_dcf_analysis
from src.agents.guidance_agent import get_past_guidance
from src.agents.report_agent import generate_full_report


class TestSWOTAgent:
    """Test SWOT analysis agent"""
    
    @pytest.mark.asyncio
    async def test_swot_analysis_structure(self):
        """Test SWOT analysis returns correct structure"""
        request = StockRequest(symbol="AAPL")
        
        # Mock the financial data and web search
        with patch('src.agents.swot_agent.get_financial_data') as mock_data:
            mock_data.return_value = {
                "symbol": "AAPL",
                "current_price": 150.0,
                "market_cap": 2000000000000
            }
            
            with patch('src.agents.swot_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                result = await perform_swot_analysis(request)
        
        assert isinstance(result, SWOTAnalysis)
        assert result.symbol == "AAPL"
        assert isinstance(result.strengths, list)
        assert isinstance(result.weaknesses, list)
        assert isinstance(result.opportunities, list)
        assert isinstance(result.threats, list)
    
    @pytest.mark.asyncio
    async def test_swot_error_handling(self):
        """Test SWOT analysis error handling"""
        request = StockRequest(symbol="INVALID")
        
        with patch('src.agents.swot_agent.get_financial_data') as mock_data:
            mock_data.side_effect = Exception("API Error")
            
            result = await perform_swot_analysis(request)
        
        # Should return default SWOT even on error
        assert isinstance(result, SWOTAnalysis)
        assert result.symbol == "INVALID"
        assert len(result.strengths) > 0  # Should have default values


class TestDCFAgent:
    """Test DCF valuation agent"""
    
    @pytest.mark.asyncio
    async def test_dcf_analysis_structure(self):
        """Test DCF analysis returns correct structure"""
        request = StockRequest(symbol="AAPL")
        
        with patch('src.agents.dcf_agent.get_financial_data') as mock_data:
            mock_data.return_value = {
                "symbol": "AAPL",
                "current_price": 150.0,
                "free_cash_flow": 100000000,
                "shares_outstanding": 1000000000,
                "beta": 1.2,
                "total_debt": 100000000,
                "market_cap": 2000000000000,
                "revenue_growth": 0.15
            }
            
            with patch('src.agents.dcf_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                result = await perform_dcf_analysis(request)
        
        assert isinstance(result, DCFAnalysis)
        assert result.symbol == "AAPL"
        assert result.current_price > 0
        assert result.intrinsic_value > 0
        assert 0 <= result.growth_rate_used <= 1
        assert 0 <= result.discount_rate_used <= 1
    
    @pytest.mark.asyncio
    async def test_dcf_with_zero_fcf(self):
        """Test DCF with zero free cash flow"""
        request = StockRequest(symbol="AAPL")
        
        with patch('src.agents.dcf_agent.get_financial_data') as mock_data:
            mock_data.return_value = {
                "symbol": "AAPL",
                "current_price": 150.0,
                "free_cash_flow": 0,  # Zero FCF
                "shares_outstanding": 1000000000,
                "net_income": 50000000,  # But positive net income
                "beta": 1.0
            }
            
            with patch('src.agents.dcf_agent.search_web') as mock_search:
                mock_search.return_value = []
                
                result = await perform_dcf_analysis(request)
        
        assert isinstance(result, DCFAnalysis)
        # Should estimate FCF from net income
        assert result.free_cash_flow > 0


class TestGuidanceAgent:
    """Test past guidance analysis agent"""
    
    @pytest.mark.asyncio
    async def test_guidance_analysis_structure(self):
        """Test guidance analysis returns correct structure"""
        request = StockRequest(symbol="AAPL")
        
        with patch('src.agents.guidance_agent.search_web') as mock_search:
            from src.models.base import AnalysisSource
            mock_search.return_value = [
                AnalysisSource(url="url1", title="Title1", date=datetime.now())
            ]
            
            with patch('src.agents.guidance_agent.get_financial_data') as mock_data:
                mock_data.return_value = {"symbol": "AAPL"}
                
                result = await get_past_guidance(request)
        
        assert isinstance(result, PastGuidanceAnalysis)
        assert result.symbol == "AAPL"
        assert isinstance(result.entries, list)
        assert len(result.entries) > 0
        
        # Check first entry
        if result.entries:
            entry = result.entries[0]
            assert hasattr(entry, "date")
            assert hasattr(entry, "guidance_summary")
            assert hasattr(entry, "consensus_beat")
            assert hasattr(entry, "source_url")


class TestReportAgent:
    """Test full report orchestrator"""
    
    @pytest.mark.asyncio
    async def test_full_report_generation(self):
        """Test full report generation"""
        with patch('src.agents.report_agent.perform_swot_analysis') as mock_swot:
            mock_swot.return_value = SWOTAnalysis(
                symbol="AAPL",
                strengths=["Strong brand"],
                weaknesses=["High prices"],
                opportunities=["Market growth"],
                threats=["Competition"]
            )
            
            with patch('src.agents.report_agent.perform_dcf_analysis') as mock_dcf:
                mock_dcf.return_value = DCFAnalysis(
                    symbol="AAPL",
                    current_price=150.0,
                    intrinsic_value=180.0,
                    growth_rate_used=0.15,
                    discount_rate_used=0.10
                )
                
                with patch('src.agents.report_agent.get_past_guidance') as mock_guidance:
                    from src.models.guidance import GuidanceEntry
                    mock_guidance.return_value = PastGuidanceAnalysis(
                        symbol="AAPL",
                        entries=[
                            GuidanceEntry(
                                date=datetime.now(),
                                guidance_summary="Q1 Beat",
                                consensus_beat=True,
                                source_url="url1"
                            )
                        ]
                    )
                    
                    result = await generate_full_report("AAPL")
        
        assert result.symbol == "AAPL"
        assert result.dcf_analysis.intrinsic_value == 180.0
        assert len(result.swot_analysis.strengths) > 0
        assert len(result.past_guidance.entries) > 0
        assert result.summary != ""
        assert "Executive Summary" in result.summary
    
    @pytest.mark.asyncio
    async def test_report_summary_generation(self):
        """Test that summary is generated properly"""
        with patch('src.agents.report_agent.perform_swot_analysis') as mock_swot:
            mock_swot.return_value = SWOTAnalysis(
                symbol="AAPL",
                strengths=["Innovation", "Brand"],
                weaknesses=["Price"],
                opportunities=["AI", "Services"],
                threats=["Regulation"]
            )
            
            with patch('src.agents.report_agent.perform_dcf_analysis') as mock_dcf:
                mock_dcf.return_value = DCFAnalysis(
                    symbol="AAPL",
                    current_price=150.0,
                    intrinsic_value=200.0,  # 33% upside
                    growth_rate_used=0.20,
                    discount_rate_used=0.10
                )
                
                with patch('src.agents.report_agent.get_past_guidance') as mock_guidance:
                    mock_guidance.return_value = PastGuidanceAnalysis(
                        symbol="AAPL",
                        entries=[],
                        beat_rate=75.0  # Strong beat rate
                    )
                    
                    result = await generate_full_report("AAPL")
        
        # Check summary content
        assert "undervalued" in result.summary.lower()
        assert "BUY" in result.summary  # Should recommend BUY with 33% upside
        assert "Innovation" in result.summary or "Brand" in result.summary
        assert "75%" in result.summary or "strong" in result.summary.lower()