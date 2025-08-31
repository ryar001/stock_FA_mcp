"""
Tests for MCP server
"""
import pytest
from unittest.mock import patch, MagicMock
from src.server import analyze_swot, analyze_dcf, analyze_guidance, generate_report
from src.models import SWOTAnalysis, DCFAnalysis, PastGuidanceAnalysis, FullReport


class TestMCPTools:
    """Test MCP server tools"""
    
    @pytest.mark.asyncio
    async def test_analyze_swot_tool(self):
        """Test SWOT analysis MCP tool"""
        with patch('src.mcp_server.perform_swot_analysis') as mock_swot:
            mock_swot.return_value = SWOTAnalysis(
                symbol="AAPL",
                strengths=["Strong brand", "Innovation"],
                weaknesses=["High prices"],
                opportunities=["Market expansion"],
                threats=["Competition"]
            )
            
            result = await analyze_swot("AAPL")
        
        assert isinstance(result, dict)
        assert result["symbol"] == "AAPL"
        assert "strengths" in result
        assert "weaknesses" in result
        assert "opportunities" in result
        assert "threats" in result
        assert len(result["strengths"]) == 2
    
    @pytest.mark.asyncio
    async def test_analyze_dcf_tool(self):
        """Test DCF analysis MCP tool"""
        with patch('src.mcp_server.perform_dcf_analysis') as mock_dcf:
            mock_dcf.return_value = DCFAnalysis(
                symbol="AAPL",
                current_price=150.0,
                intrinsic_value=180.0,
                growth_rate_used=0.15,
                discount_rate_used=0.10
            )
            
            result = await analyze_dcf("AAPL")
        
        assert isinstance(result, dict)
        assert result["symbol"] == "AAPL"
        assert result["current_price"] == 150.0
        assert result["intrinsic_value"] == 180.0
        assert result["growth_rate_used"] == 0.15
        assert result["discount_rate_used"] == 0.10
    
    @pytest.mark.asyncio
    async def test_analyze_guidance_tool(self):
        """Test guidance analysis MCP tool"""
        from datetime import datetime
        from src.models.guidance import GuidanceEntry
        
        with patch('src.mcp_server.get_past_guidance') as mock_guidance:
            mock_guidance.return_value = PastGuidanceAnalysis(
                symbol="AAPL",
                entries=[
                    GuidanceEntry(
                        date=datetime(2024, 1, 1),
                        guidance_summary="Q1 2024 guidance",
                        consensus_beat=True,
                        source_url="https://example.com"
                    )
                ]
            )
            
            result = await analyze_guidance("AAPL")
        
        assert isinstance(result, dict)
        assert result["symbol"] == "AAPL"
        assert "entries" in result
        assert len(result["entries"]) == 1
        assert result["entries"][0]["consensus_beat"] is True
    
    @pytest.mark.asyncio
    async def test_generate_report_tool(self):
        """Test full report generation MCP tool"""
        from datetime import datetime
        from src.models.guidance import GuidanceEntry
        
        with patch('src.mcp_server.generate_full_report') as mock_report:
            # Create mock sub-analyses
            swot = SWOTAnalysis(
                symbol="AAPL",
                strengths=["Strong"],
                weaknesses=["Weak"],
                opportunities=["Opp"],
                threats=["Threat"]
            )
            
            dcf = DCFAnalysis(
                symbol="AAPL",
                current_price=150.0,
                intrinsic_value=180.0,
                growth_rate_used=0.15,
                discount_rate_used=0.10
            )
            
            guidance = PastGuidanceAnalysis(
                symbol="AAPL",
                entries=[
                    GuidanceEntry(
                        date=datetime.now(),
                        guidance_summary="Q1",
                        consensus_beat=True,
                        source_url="url"
                    )
                ]
            )
            
            mock_report.return_value = FullReport(
                symbol="AAPL",
                dcf_analysis=dcf,
                swot_analysis=swot,
                past_guidance=guidance,
                summary="Test summary"
            )
            
            result = await generate_report("AAPL")
        
        assert isinstance(result, dict)
        assert result["symbol"] == "AAPL"
        assert "dcf_analysis" in result
        assert "swot_analysis" in result
        assert "past_guidance" in result
        assert "summary" in result
        assert result["summary"] == "Test summary"
    
    @pytest.mark.asyncio
    async def test_tool_error_handling(self):
        """Test error handling in MCP tools"""
        with patch('src.mcp_server.perform_swot_analysis') as mock_swot:
            mock_swot.side_effect = Exception("Test error")
            
            result = await analyze_swot("INVALID")
        
        assert isinstance(result, dict)
        assert "error" in result
        assert result["error"] == "Test error"
        assert result["symbol"] == "INVALID"
    
    @pytest.mark.asyncio
    async def test_symbol_normalization(self):
        """Test that symbols are normalized in tools"""
        with patch('src.mcp_server.perform_swot_analysis') as mock_swot:
            mock_swot.return_value = SWOTAnalysis(
                symbol="AAPL",
                strengths=["Test"]
            )
            
            # Test with lowercase symbol
            result = await analyze_swot("aapl")
            
            # Should be called with uppercase
            mock_swot.assert_called_once()
            call_args = mock_swot.call_args[0][0]
            assert call_args.symbol == "AAPL"