"""
Tests for data models
"""
import pytest
from datetime import datetime
from src.models import (
    StockRequest,
    SWOTAnalysis,
    DCFAnalysis,
    GuidanceEntry,
    PastGuidanceAnalysis,
    FullReport,
    AnalysisSource
)


class TestStockRequest:
    """Test StockRequest model"""
    
    def test_valid_symbol(self):
        """Test with valid symbol"""
        request = StockRequest(symbol="aapl")
        assert request.symbol == "AAPL"  # Should be uppercase
    
    def test_symbol_validation(self):
        """Test symbol validation"""
        request = StockRequest(symbol="  googl  ")
        assert request.symbol == "GOOGL"  # Should be trimmed and uppercase
    
    def test_empty_symbol(self):
        """Test with empty symbol"""
        with pytest.raises(ValueError):
            StockRequest(symbol="")


class TestSWOTAnalysis:
    """Test SWOTAnalysis model"""
    
    def test_creation(self):
        """Test SWOT analysis creation"""
        swot = SWOTAnalysis(
            symbol="AAPL",
            strengths=["Strong brand", "Innovation"],
            weaknesses=["High prices"],
            opportunities=["Market expansion"],
            threats=["Competition"]
        )
        assert swot.symbol == "AAPL"
        assert len(swot.strengths) == 2
        assert len(swot.weaknesses) == 1
        assert len(swot.opportunities) == 1
        assert len(swot.threats) == 1
    
    def test_empty_lists(self):
        """Test with empty lists"""
        swot = SWOTAnalysis(symbol="AAPL")
        assert swot.strengths == []
        assert swot.weaknesses == []
        assert swot.opportunities == []
        assert swot.threats == []


class TestDCFAnalysis:
    """Test DCFAnalysis model"""
    
    def test_creation(self):
        """Test DCF analysis creation"""
        dcf = DCFAnalysis(
            symbol="AAPL",
            current_price=150.0,
            intrinsic_value=180.0,
            growth_rate_used=0.15,
            discount_rate_used=0.10
        )
        assert dcf.symbol == "AAPL"
        assert dcf.current_price == 150.0
        assert dcf.intrinsic_value == 180.0
        assert dcf.upside_potential == pytest.approx(20.0, rel=0.01)
    
    def test_downside_calculation(self):
        """Test downside potential calculation"""
        dcf = DCFAnalysis(
            symbol="AAPL",
            current_price=150.0,
            intrinsic_value=120.0,
            growth_rate_used=0.10,
            discount_rate_used=0.08
        )
        assert dcf.upside_potential == pytest.approx(-20.0, rel=0.01)


class TestGuidanceAnalysis:
    """Test Guidance Analysis models"""
    
    def test_guidance_entry(self):
        """Test GuidanceEntry creation"""
        entry = GuidanceEntry(
            date=datetime(2024, 1, 1),
            guidance_summary="Q1 2024: Revenue $10B",
            consensus_beat=True,
            source_url="https://example.com"
        )
        assert entry.consensus_beat is True
        assert "Q1 2024" in entry.guidance_summary
    
    def test_beat_rate_calculation(self):
        """Test beat rate calculation"""
        entries = [
            GuidanceEntry(
                date=datetime(2024, 1, 1),
                guidance_summary="Q1",
                consensus_beat=True,
                source_url="url1"
            ),
            GuidanceEntry(
                date=datetime(2024, 4, 1),
                guidance_summary="Q2",
                consensus_beat=False,
                source_url="url2"
            ),
            GuidanceEntry(
                date=datetime(2024, 7, 1),
                guidance_summary="Q3",
                consensus_beat=True,
                source_url="url3"
            )
        ]
        
        analysis = PastGuidanceAnalysis(
            symbol="AAPL",
            entries=entries
        )
        assert analysis.beat_rate == pytest.approx(66.67, rel=0.01)
    
    def test_no_consensus_data(self):
        """Test when consensus_beat is None"""
        entries = [
            GuidanceEntry(
                date=datetime(2024, 1, 1),
                guidance_summary="Q1",
                consensus_beat=None,
                source_url="url1"
            )
        ]
        
        analysis = PastGuidanceAnalysis(
            symbol="AAPL",
            entries=entries
        )
        assert analysis.beat_rate is None


class TestFullReport:
    """Test FullReport model"""
    
    def test_source_aggregation(self):
        """Test that sources are aggregated from sub-analyses"""
        source1 = AnalysisSource(url="url1", title="Title1")
        source2 = AnalysisSource(url="url2", title="Title2")
        source3 = AnalysisSource(url="url3", title="Title3")
        
        swot = SWOTAnalysis(
            symbol="AAPL",
            strengths=["Strong"],
            sources=[source1, source2]
        )
        
        dcf = DCFAnalysis(
            symbol="AAPL",
            current_price=150.0,
            intrinsic_value=180.0,
            growth_rate_used=0.15,
            discount_rate_used=0.10,
            sources=[source2, source3]  # source2 is duplicate
        )
        
        guidance = PastGuidanceAnalysis(
            symbol="AAPL",
            entries=[],
            sources=[source1]  # source1 is duplicate
        )
        
        report = FullReport(
            symbol="AAPL",
            dcf_analysis=dcf,
            swot_analysis=swot,
            past_guidance=guidance,
            summary="Test summary"
        )
        
        # Should have 3 unique sources
        assert len(report.sources) == 3
        unique_urls = {s.url for s in report.sources}
        assert unique_urls == {"url1", "url2", "url3"}