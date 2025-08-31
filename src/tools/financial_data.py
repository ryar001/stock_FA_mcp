"""
Financial data gathering tools
"""
import logging
from typing import Dict, Any
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

from src.config import settings

logger = logging.getLogger(__name__)


class FinancialDataTool:
    """Tool for fetching financial data"""
    
    def __init__(self):
        self.cache = {}
        self.cache_ttl = timedelta(minutes=settings.cache_ttl_minutes)
        
    def _is_cache_valid(self, symbol: str) -> bool:
        """Check if cached data is still valid"""
        if symbol not in self.cache:
            return False
        cache_time = self.cache[symbol].get("timestamp")
        if not cache_time:
            return False
        return datetime.now() - cache_time < self.cache_ttl
    
    def get_stock_data(self, symbol: str) -> Dict[str, Any]:
        """
        Fetch comprehensive stock data
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            Dictionary with stock data
        """
        # Check cache first
        if self._is_cache_valid(symbol):
            logger.info(f"Using cached data for {symbol}")
            return self.cache[symbol]["data"]
        
        try:
            logger.info(f"Fetching fresh data for {symbol}")
            ticker = yf.Ticker(symbol)
            
            # Get basic info
            info = ticker.info
            
            # Get financial statements
            financials = ticker.financials
            # balance_sheet = ticker.balance_sheet  # Could be used for additional metrics
            cash_flow = ticker.cashflow
            
            # Extract key metrics
            data = {
                "symbol": symbol.upper(),
                "company_name": info.get("longName", symbol),
                "current_price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
                "market_cap": info.get("marketCap", 0),
                "pe_ratio": info.get("trailingPE", 0),
                "forward_pe": info.get("forwardPE", 0),
                "price_to_book": info.get("priceToBook", 0),
                "dividend_yield": info.get("dividendYield", 0),
                "beta": info.get("beta", 1.0),
                "revenue_growth": info.get("revenueGrowth", 0),
                "profit_margins": info.get("profitMargins", 0),
                "free_cash_flow": self._get_free_cash_flow(cash_flow),
                "total_debt": info.get("totalDebt", 0),
                "total_cash": info.get("totalCash", 0),
                "shares_outstanding": info.get("sharesOutstanding", 0),
                "book_value": info.get("bookValue", 0),
                "earnings_growth": info.get("earningsGrowth", 0),
                "revenue": self._get_latest_revenue(financials),
                "net_income": self._get_latest_net_income(financials),
            }
            
            # Cache the data
            self.cache[symbol] = {
                "data": data,
                "timestamp": datetime.now()
            }
            
            return data
            
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {e}")
            # Return minimal data on error
            return {
                "symbol": symbol.upper(),
                "error": str(e),
                "current_price": 0,
                "free_cash_flow": 0,
            }
    
    def _get_free_cash_flow(self, cash_flow: pd.DataFrame) -> float:
        """Extract free cash flow from cash flow statement"""
        if cash_flow is None or cash_flow.empty:
            return 0
        
        try:
            # Try to get operating cash flow and capital expenditures
            if "Operating Cash Flow" in cash_flow.index:
                operating_cf = cash_flow.loc["Operating Cash Flow"].iloc[0]
            elif "Total Cash From Operating Activities" in cash_flow.index:
                operating_cf = cash_flow.loc["Total Cash From Operating Activities"].iloc[0]
            else:
                operating_cf = 0
            
            if "Capital Expenditures" in cash_flow.index:
                capex = abs(cash_flow.loc["Capital Expenditures"].iloc[0])
            else:
                capex = 0
            
            return float(operating_cf - capex)
        except Exception as e:
            logger.warning(f"Error calculating free cash flow: {e}")
            return 0
    
    def _get_latest_revenue(self, financials: pd.DataFrame) -> float:
        """Extract latest revenue from financials"""
        if financials is None or financials.empty:
            return 0
        
        try:
            if "Total Revenue" in financials.index:
                return float(financials.loc["Total Revenue"].iloc[0])
            elif "Revenue" in financials.index:
                return float(financials.loc["Revenue"].iloc[0])
            return 0
        except Exception as e:
            logger.warning(f"Error getting revenue: {e}")
            return 0
    
    def _get_latest_net_income(self, financials: pd.DataFrame) -> float:
        """Extract latest net income from financials"""
        if financials is None or financials.empty:
            return 0
        
        try:
            if "Net Income" in financials.index:
                return float(financials.loc["Net Income"].iloc[0])
            return 0
        except Exception as e:
            logger.warning(f"Error getting net income: {e}")
            return 0
    
    def get_historical_prices(self, symbol: str, period: str = "1y") -> pd.DataFrame:
        """
        Get historical price data
        
        Args:
            symbol: Stock ticker symbol
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            
        Returns:
            DataFrame with historical prices
        """
        try:
            ticker = yf.Ticker(symbol)
            return ticker.history(period=period)
        except Exception as e:
            logger.error(f"Error fetching historical prices for {symbol}: {e}")
            return pd.DataFrame()
    
    def calculate_growth_rate(self, symbol: str, years: int = 5) -> float:
        """
        Calculate historical revenue growth rate
        
        Args:
            symbol: Stock ticker symbol
            years: Number of years to look back
            
        Returns:
            Average annual growth rate
        """
        try:
            ticker = yf.Ticker(symbol)
            financials = ticker.financials
            
            if financials is None or financials.empty:
                return 0.10  # Default 10% growth
            
            # Get revenue for available years
            if "Total Revenue" in financials.index:
                revenues = financials.loc["Total Revenue"]
            else:
                return 0.10
            
            if len(revenues) < 2:
                return 0.10
            
            # Calculate year-over-year growth rates
            growth_rates = []
            for i in range(min(len(revenues) - 1, years)):
                if revenues.iloc[i] > 0 and revenues.iloc[i + 1] > 0:
                    growth = (revenues.iloc[i] - revenues.iloc[i + 1]) / revenues.iloc[i + 1]
                    growth_rates.append(growth)
            
            if growth_rates:
                return sum(growth_rates) / len(growth_rates)
            
            return 0.10  # Default if no valid growth rates
            
        except Exception as e:
            logger.warning(f"Error calculating growth rate for {symbol}: {e}")
            return 0.10  # Default 10% growth


# Create singleton instance
financial_data_tool = FinancialDataTool()


def get_financial_data(symbol: str) -> Dict[str, Any]:
    """
    Convenience function to get financial data
    
    Args:
        symbol: Stock ticker symbol
        
    Returns:
        Dictionary with financial data
    """
    return financial_data_tool.get_stock_data(symbol)