"""
Tests for tools
"""
import pytest
from src.tools import calc_dcf, calculate_wacc, calculate_discount_rate
from src.tools.financial_data import FinancialDataTool
from src.tools.web_search import WebSearchTool
from src.utils.validators import validate_stock_symbol, normalize_symbol


class TestCalculations:
    """Test financial calculations"""
    
    def test_dcf_calculation(self):
        """Test basic DCF calculation"""
        fcf = 1000000  # $1M free cash flow
        intrinsic = calc_dcf(
            free_cash_flow=fcf,
            growth_rate=0.15,  # 15% growth
            discount_rate=0.10,  # 10% discount
            terminal_growth=0.03,
            shares_outstanding=1000000
        )
        assert intrinsic > 0
        assert intrinsic > 1.0  # Should be worth more than current FCF per share
    
    def test_dcf_invalid_rates(self):
        """Test DCF with invalid discount rate"""
        with pytest.raises(ValueError):
            calc_dcf(
                free_cash_flow=1000000,
                growth_rate=0.15,
                discount_rate=0.02,  # Less than terminal growth
                terminal_growth=0.03
            )
    
    def test_dcf_zero_fcf(self):
        """Test DCF with zero FCF"""
        intrinsic = calc_dcf(
            free_cash_flow=0,
            growth_rate=0.15,
            discount_rate=0.10
        )
        assert intrinsic == 0
    
    def test_wacc_calculation(self):
        """Test WACC calculation"""
        wacc = calculate_wacc(
            risk_free_rate=0.04,
            market_return=0.10,
            beta=1.2,
            tax_rate=0.21,
            debt_ratio=0.3,
            cost_of_debt=0.05
        )
        assert 0 < wacc < 1  # Should be between 0 and 100%
        assert wacc > 0.04  # Should be higher than risk-free rate
    
    def test_discount_rate_calculation(self):
        """Test discount rate calculation from stock data"""
        stock_data = {
            "beta": 1.5,
            "total_debt": 1000000,
            "market_cap": 3000000
        }
        discount_rate = calculate_discount_rate(stock_data)
        assert 0 < discount_rate < 1
        assert discount_rate > 0.045  # Should be higher than risk-free rate


class TestValidators:
    """Test input validators"""
    
    def test_valid_symbols(self):
        """Test valid stock symbols"""
        assert validate_stock_symbol("AAPL") is True
        assert validate_stock_symbol("GOOGL") is True
        assert validate_stock_symbol("F") is True
        assert validate_stock_symbol("BRK") is True
    
    def test_invalid_symbols(self):
        """Test invalid stock symbols"""
        assert validate_stock_symbol("") is False
        assert validate_stock_symbol("TOOLONG") is False
        assert validate_stock_symbol("123") is False
        assert validate_stock_symbol("A@PL") is False
    
    def test_normalize_symbol(self):
        """Test symbol normalization"""
        assert normalize_symbol("aapl") == "AAPL"
        assert normalize_symbol("  GOOGL  ") == "GOOGL"
        assert normalize_symbol("msft") == "MSFT"
        assert normalize_symbol("") is None
        assert normalize_symbol("TOOLONG") is None


class TestFinancialDataTool:
    """Test financial data tool"""
    
    @pytest.fixture
    def tool(self):
        """Create FinancialDataTool instance"""
        return FinancialDataTool()
    
    def test_cache_validation(self, tool):
        """Test cache validation logic"""
        # Initially no cache
        assert tool._is_cache_valid("AAPL") is False
        
        # Add to cache
        from datetime import datetime
        tool.cache["AAPL"] = {
            "data": {"test": "data"},
            "timestamp": datetime.now()
        }
        
        # Should be valid immediately
        assert tool._is_cache_valid("AAPL") is True
    
    def test_get_stock_data_structure(self, tool):
        """Test that get_stock_data returns expected structure"""
        # This would normally mock the yfinance call
        data = tool.get_stock_data("AAPL")
        
        # Check required fields exist
        assert "symbol" in data
        assert "current_price" in data
        assert "free_cash_flow" in data
        assert data["symbol"] == "AAPL"


class TestWebSearchTool:
    """Test web search tool"""
    
    @pytest.fixture
    def tool(self):
        """Create WebSearchTool instance"""
        return WebSearchTool()
    
    @pytest.mark.asyncio
    async def test_search_web(self, tool):
        """Test web search returns results"""
        results = await tool.search_web("AAPL stock analysis", num_results=3)
        
        assert len(results) <= 3
        assert all(hasattr(r, "url") for r in results)
        assert all(hasattr(r, "title") for r in results)
    
    def test_parse_html(self, tool):
        """Test HTML parsing"""
        html = """
        <html>
            <head>
                <title>Test Page</title>
                <meta name="description" content="Test description">
            </head>
            <body>
                <p>First paragraph</p>
                <p>Second paragraph</p>
            </body>
        </html>
        """
        
        data = tool.parse_html(html)
        
        assert data["title"] == "Test Page"
        assert data["description"] == "Test description"
        assert len(data["content"]) == 2
        assert data["content"][0] == "First paragraph"