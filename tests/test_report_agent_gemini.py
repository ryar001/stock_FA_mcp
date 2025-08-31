"""
Tests for Report Agent (Orchestrator) with Google Gemini 2.5 Flash
"""
import pytest
import os
import asyncio
from datetime import datetime
from unittest.mock import patch, MagicMock, AsyncMock

from src.models.report import FullReport
from src.models.base import StockRequest
from src.models.swot import SWOTAnalysis
from src.models.dcf import DCFAnalysis
from src.models.guidance import PastGuidanceAnalysis, GuidanceEntry
from src.agents.report_agent import FullReportOrchestrator, generate_full_report


class TestReportAgentGemini:
    """Test Report orchestrator with Gemini 2.5 Flash model"""
    
    @pytest.fixture
    def mock_settings(self):
        """Mock settings to use Gemini model"""
        with patch('src.agents.report_agent.settings') as mock:
            mock.model_provider = "gemini-2.5-flash"
            mock.openai_api_key = None  # No OpenAI key for pure Gemini testing
            mock.terminal_growth = 0.025
            yield mock
    
    @pytest.fixture
    def mock_swot_analysis(self):
        """Mock SWOT analysis result"""
        return SWOTAnalysis(
            symbol="AAPL",
            strengths=[
                "Market leader in premium smartphones",
                "Strong ecosystem and brand loyalty",
                "High profit margins"
            ],
            weaknesses=[
                "High dependency on iPhone revenue",
                "Premium pricing strategy",
                "Limited market share in emerging markets"
            ],
            opportunities=[
                "Growth in services and subscriptions",
                "Expansion in wearables market",
                "AI and AR/VR technologies"
            ],
            threats=[
                "Intense competition from Android",
                "Regulatory challenges globally",
                "Economic downturns affecting luxury spending"
            ],
            sources=[]
        )
    
    @pytest.fixture
    def mock_dcf_analysis(self):
        """Mock DCF analysis result"""
        return DCFAnalysis(
            symbol="AAPL",
            current_price=195.89,
            intrinsic_value=225.50,
            growth_rate_used=0.12,
            discount_rate_used=0.09,
            terminal_growth_rate=0.025,
            free_cash_flow=111000000000,
            sources=[]
        )
    
    @pytest.fixture
    def mock_guidance_analysis(self):
        """Mock guidance analysis result"""
        return PastGuidanceAnalysis(
            symbol="AAPL",
            guidance_entries=[
                GuidanceEntry(
                    quarter="Q4 2023",
                    date=datetime(2023, 11, 2),
                    revenue_guidance="$89B - $93B",
                    eps_guidance="$1.45 - $1.50",
                    actual_revenue="$90.8B",
                    actual_eps="$1.47",
                    beat_or_miss="Beat",
                    notes="Strong performance across all segments"
                )
            ],
            summary="Apple has consistently beaten guidance expectations",
            sources=[]
        )
    
    @pytest.mark.asyncio
    async def test_report_orchestrator_initialization(self, mock_settings):
        """Test that report orchestrator initializes correctly"""
        orchestrator = FullReportOrchestrator()
        
        assert orchestrator is not None
        assert orchestrator.summary_agent is None  # No OpenAI key, so no summary agent
    
    @pytest.mark.asyncio
    async def test_full_report_generation(self, mock_settings, mock_swot_analysis, 
                                         mock_dcf_analysis, mock_guidance_analysis):
        """Test full report generation orchestrates all agents"""
        orchestrator = FullReportOrchestrator()
        
        # Mock all the agent functions
        with patch('src.agents.report_agent.perform_swot_analysis') as mock_swot:
            mock_swot.return_value = mock_swot_analysis
            
            with patch('src.agents.report_agent.perform_dcf_analysis') as mock_dcf:
                mock_dcf.return_value = mock_dcf_analysis
                
                with patch('src.agents.report_agent.get_past_guidance') as mock_guidance:
                    mock_guidance.return_value = mock_guidance_analysis
                    
                    result = await orchestrator.generate_full_report("AAPL")
        
        assert isinstance(result, FullReport)
        assert result.symbol == "AAPL"
        assert result.swot_analysis == mock_swot_analysis
        assert result.dcf_analysis == mock_dcf_analysis
        assert result.past_guidance == mock_guidance_analysis
        assert result.timestamp is not None
    
    @pytest.mark.asyncio
    async def test_report_with_summary_generation(self, mock_settings):
        """Test report generation with summary (when available)"""
        orchestrator = FullReportOrchestrator()
        
        mock_swot = SWOTAnalysis(
            symbol="TEST",
            strengths=["Strong position"],
            weaknesses=["High costs"],
            opportunities=["Market growth"],
            threats=["Competition"],
            sources=[]
        )
        
        mock_dcf = DCFAnalysis(
            symbol="TEST",
            current_price=100.0,
            intrinsic_value=120.0,
            growth_rate_used=0.10,
            discount_rate_used=0.08,
            terminal_growth_rate=0.025,
            free_cash_flow=1000000,
            sources=[]
        )
        
        mock_guidance = PastGuidanceAnalysis(
            symbol="TEST",
            guidance_entries=[],
            summary="No recent guidance",
            sources=[]
        )
        
        with patch('src.agents.report_agent.perform_swot_analysis') as mock_swot_fn:
            mock_swot_fn.return_value = mock_swot
            
            with patch('src.agents.report_agent.perform_dcf_analysis') as mock_dcf_fn:
                mock_dcf_fn.return_value = mock_dcf
                
                with patch('src.agents.report_agent.get_past_guidance') as mock_guidance_fn:
                    mock_guidance_fn.return_value = mock_guidance
                    
                    result = await orchestrator.generate_full_report("TEST")
        
        assert result.symbol == "TEST"
        # Check that summary contains key information
        assert "undervalued" in result.summary.lower() or "intrinsic" in result.summary.lower()
        assert isinstance(result.summary, str)
        assert len(result.summary) > 50  # Should be a meaningful summary
    
    @pytest.mark.asyncio
    async def test_report_parallel_execution(self, mock_settings):
        """Test that analyses run in parallel for efficiency"""
        orchestrator = FullReportOrchestrator()
        
        # Track call times to verify parallel execution
        call_times = {}
        
        async def mock_swot_with_delay(request):
            call_times['swot_start'] = asyncio.get_event_loop().time()
            await asyncio.sleep(0.1)  # Simulate API delay
            call_times['swot_end'] = asyncio.get_event_loop().time()
            return SWOTAnalysis(
                symbol=request.symbol,
                strengths=["Test"],
                weaknesses=["Test"],
                opportunities=["Test"],
                threats=["Test"],
                sources=[]
            )
        
        async def mock_dcf_with_delay(request):
            call_times['dcf_start'] = asyncio.get_event_loop().time()
            await asyncio.sleep(0.1)  # Simulate API delay
            call_times['dcf_end'] = asyncio.get_event_loop().time()
            return DCFAnalysis(
                symbol=request.symbol,
                current_price=100,
                intrinsic_value=120,
                growth_rate_used=0.1,
                discount_rate_used=0.08,
                terminal_growth_rate=0.025,
                free_cash_flow=1000000,
                sources=[]
            )
        
        async def mock_guidance_with_delay(request):
            call_times['guidance_start'] = asyncio.get_event_loop().time()
            await asyncio.sleep(0.1)  # Simulate API delay
            call_times['guidance_end'] = asyncio.get_event_loop().time()
            return PastGuidanceAnalysis(
                symbol=request.symbol,
                guidance_entries=[],
                summary="Test",
                sources=[]
            )
        
        with patch('src.agents.report_agent.perform_swot_analysis', mock_swot_with_delay):
            with patch('src.agents.report_agent.perform_dcf_analysis', mock_dcf_with_delay):
                with patch('src.agents.report_agent.get_past_guidance', mock_guidance_with_delay):
                    
                    start_time = asyncio.get_event_loop().time()
                    result = await orchestrator.generate_full_report("PARALLEL")
                    end_time = asyncio.get_event_loop().time()
        
        total_time = end_time - start_time
        
        # If running in parallel, total time should be ~0.1s (plus overhead)
        # If sequential, it would be ~0.3s
        assert total_time < 0.25  # Allow some overhead but should be much less than 0.3
        assert result.symbol == "PARALLEL"
    
    @pytest.mark.asyncio
    async def test_report_error_handling(self, mock_settings):
        """Test report generation handles individual agent failures"""
        orchestrator = FullReportOrchestrator()
        
        # Make one agent fail
        with patch('src.agents.report_agent.perform_swot_analysis') as mock_swot:
            mock_swot.side_effect = Exception("SWOT API Error")
            
            with patch('src.agents.report_agent.perform_dcf_analysis') as mock_dcf:
                mock_dcf.return_value = DCFAnalysis(
                    symbol="ERROR",
                    current_price=100,
                    intrinsic_value=120,
                    growth_rate_used=0.1,
                    discount_rate_used=0.08,
                    terminal_growth_rate=0.025,
                    free_cash_flow=1000000,
                    sources=[]
                )
                
                with patch('src.agents.report_agent.get_past_guidance') as mock_guidance:
                    mock_guidance.return_value = PastGuidanceAnalysis(
                        symbol="ERROR",
                        guidance_entries=[],
                        summary="Test",
                        sources=[]
                    )
                    
                    # Should not raise exception, but handle gracefully
                    result = await orchestrator.generate_full_report("ERROR")
        
        assert isinstance(result, FullReport)
        assert result.symbol == "ERROR"
        # SWOT should have default values due to error
        assert result.swot_analysis is not None
        assert len(result.swot_analysis.strengths) > 0  # Should have defaults
        # Other analyses should be successful
        assert result.dcf_analysis.intrinsic_value == 120
    
    @pytest.mark.asyncio
    async def test_report_all_failures(self, mock_settings):
        """Test report generation when all agents fail"""
        orchestrator = FullReportOrchestrator()
        
        with patch('src.agents.report_agent.perform_swot_analysis') as mock_swot:
            mock_swot.side_effect = Exception("SWOT Error")
            
            with patch('src.agents.report_agent.perform_dcf_analysis') as mock_dcf:
                mock_dcf.side_effect = Exception("DCF Error")
                
                with patch('src.agents.report_agent.get_past_guidance') as mock_guidance:
                    mock_guidance.side_effect = Exception("Guidance Error")
                    
                    # Should still return a report with defaults
                    result = await orchestrator.generate_full_report("ALLFAIL")
        
        assert isinstance(result, FullReport)
        assert result.symbol == "ALLFAIL"
        # All analyses should have default values
        assert result.swot_analysis is not None
        assert result.dcf_analysis is not None
        assert result.past_guidance is not None
        assert "error" in result.summary.lower() or "unable" in result.summary.lower()
    
    @pytest.mark.asyncio
    async def test_generate_full_report_function(self, mock_settings):
        """Test the standalone generate_full_report function"""
        with patch('src.agents.report_agent.perform_swot_analysis') as mock_swot:
            mock_swot.return_value = SWOTAnalysis(
                symbol="FUNC",
                strengths=["Test strength"],
                weaknesses=["Test weakness"],
                opportunities=["Test opportunity"],
                threats=["Test threat"],
                sources=[]
            )
            
            with patch('src.agents.report_agent.perform_dcf_analysis') as mock_dcf:
                mock_dcf.return_value = DCFAnalysis(
                    symbol="FUNC",
                    current_price=150,
                    intrinsic_value=180,
                    growth_rate_used=0.15,
                    discount_rate_used=0.10,
                    terminal_growth_rate=0.025,
                    free_cash_flow=2000000000,
                    sources=[]
                )
                
                with patch('src.agents.report_agent.get_past_guidance') as mock_guidance:
                    mock_guidance.return_value = PastGuidanceAnalysis(
                        symbol="FUNC",
                        guidance_entries=[],
                        summary="Consistent performer",
                        sources=[]
                    )
                    
                    result = await generate_full_report("FUNC")
        
        assert isinstance(result, FullReport)
        assert result.symbol == "FUNC"
        assert result.dcf_analysis.intrinsic_value == 180
        assert "Test strength" in result.swot_analysis.strengths

    @pytest.mark.skipif(
        not os.getenv("GOOGLE_API_KEY"),
        reason="GOOGLE_API_KEY not set - skipping live test"
    )
    @pytest.mark.asyncio
    async def test_report_agent_live_gemini(self):
        """Test Report orchestrator with live Gemini API (requires API key)"""
        orchestrator = FullReportOrchestrator()
        
        # Mock only the financial data, let agents use real Gemini
        mock_financial_data = {
            "symbol": "TSLA",
            "current_price": 250.0,
            "market_cap": 800000000000,
            "revenue": 96000000000,
            "net_income": 15000000000,
            "free_cash_flow": 7000000000,
            "shares_outstanding": 3200000000,
            "operating_margin": 0.095,
            "revenue_growth": 0.35,
            "beta": 2.0,
            "total_debt": 5000000000
        }
        
        with patch('src.agents.swot_agent.get_financial_data') as mock_swot_data:
            mock_swot_data.return_value = mock_financial_data
            
            with patch('src.agents.dcf_agent.get_financial_data') as mock_dcf_data:
                mock_dcf_data.return_value = mock_financial_data
                
                with patch('src.agents.guidance_agent.get_financial_data') as mock_guidance_data:
                    mock_guidance_data.return_value = mock_financial_data
                    
                    with patch('src.agents.swot_agent.search_web') as mock_search:
                        mock_search.return_value = []
                        
                        with patch('src.agents.dcf_agent.search_web') as mock_dcf_search:
                            mock_dcf_search.return_value = []
                            
                            with patch('src.agents.guidance_agent.search_web') as mock_guidance_search:
                                mock_guidance_search.return_value = []
                                
                                with patch('src.agents.dcf_agent.financial_data_tool.calculate_growth_rate'):
                                    result = await orchestrator.generate_full_report("TSLA")
        
        assert isinstance(result, FullReport)
        assert result.symbol == "TSLA"
        assert result.swot_analysis is not None
        assert result.dcf_analysis is not None
        assert result.past_guidance is not None
        # Tesla-specific checks
        assert any("ev" in s.lower() or "electric" in s.lower() for s in result.swot_analysis.strengths + result.swot_analysis.opportunities)