"""
Data fetching utilities for stock information
"""
import yfinance as yf
import aiohttp
from typing import Optional, Dict, Any, List
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class StockDataFetcher:
    """Fetches stock data from various sources"""
    
    def __init__(self, cache):
        """
        Initialize fetcher with cache
        
        Args:
            cache: DataCache instance for caching responses
        """
        self.cache = cache
        self.session = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def fetch_stock_info(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Fetch comprehensive stock information
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Dictionary with stock data or None if error
        """
        cache_key = f"stock_info_{ticker}_{datetime.now().date()}"
        
        def fetch():
            try:
                logger.info(f"Fetching stock info for {ticker}")
                stock = yf.Ticker(ticker)
                
                # Get various data points
                info = stock.info
                
                # Fetch historical data
                history = stock.history(period="5y")
                
                # Fetch financial statements
                financials = stock.financials
                balance_sheet = stock.balance_sheet
                cash_flow = stock.cashflow
                
                # Fetch earnings
                earnings = stock.earnings
                quarterly_earnings = stock.quarterly_earnings
                
                return {
                    "info": info,
                    "history": history.to_dict() if not history.empty else {},
                    "financials": financials.to_dict() if financials is not None else {},
                    "balance_sheet": balance_sheet.to_dict() if balance_sheet is not None else {},
                    "cash_flow": cash_flow.to_dict() if cash_flow is not None else {},
                    "earnings": earnings.to_dict() if earnings is not None else {},
                    "quarterly_earnings": quarterly_earnings.to_dict() if quarterly_earnings is not None else {},
                    "fetched_at": datetime.now().isoformat()
                }
            except Exception as e:
                logger.error(f"Failed to fetch data for {ticker}: {e}")
                return None
        
        return self.cache.get_or_fetch(cache_key, fetch)
    
    async def fetch_financials(self, ticker: str) -> Optional[Dict[str, Any]]:
        """
        Fetch detailed financial statements
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Financial data dictionary or None
        """
        stock_data = await self.fetch_stock_info(ticker)
        if stock_data:
            return {
                "financials": stock_data.get("financials", {}),
                "balance_sheet": stock_data.get("balance_sheet", {}),
                "cash_flow": stock_data.get("cash_flow", {}),
                "info": stock_data.get("info", {})
            }
        return None
    
    async def search_company_news(self, ticker: str, query: str = None) -> List[Dict[str, str]]:
        """
        Search for company news and information
        
        Args:
            ticker: Stock ticker symbol
            query: Optional specific search query
            
        Returns:
            List of news articles/information
        """
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        news_items = []
        # search_query = query or f"{ticker} stock news analysis"
        
        try:
            # For now, using a simple approach - in production, use news APIs
            stock = yf.Ticker(ticker)
            news = stock.news if hasattr(stock, 'news') else []
            
            for item in news[:10]:  # Limit to 10 items
                news_items.append({
                    "title": item.get("title", ""),
                    "link": item.get("link", ""),
                    "publisher": item.get("publisher", ""),
                    "published": datetime.fromtimestamp(item.get("providerPublishTime", 0)).isoformat()
                })
            
            logger.info(f"Found {len(news_items)} news items for {ticker}")
        except Exception as e:
            logger.error(f"Error fetching news for {ticker}: {e}")
        
        return news_items
    
    async def search_earnings_calls(self, ticker: str) -> List[Dict[str, Any]]:
        """
        Search for earnings call transcripts and guidance
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            List of earnings call information
        """
        try:
            stock = yf.Ticker(ticker)
            
            # Get earnings dates and related info
            earnings_dates = stock.earnings_dates if hasattr(stock, 'earnings_dates') else None
            # calendar = stock.calendar if hasattr(stock, 'calendar') else {}
            
            earnings_info = []
            
            if earnings_dates is not None and not earnings_dates.empty:
                for date, row in earnings_dates.head(8).iterrows():  # Last 8 quarters
                    earnings_info.append({
                        "date": date.isoformat(),
                        "eps_estimate": row.get("EPS Estimate", None),
                        "eps_actual": row.get("Reported EPS", None),
                        "surprise": row.get("Surprise(%)", None)
                    })
            
            return earnings_info
        except Exception as e:
            logger.error(f"Error fetching earnings for {ticker}: {e}")
            return []
    
    async def get_analyst_recommendations(self, ticker: str) -> Dict[str, Any]:
        """
        Get analyst recommendations and price targets
        
        Args:
            ticker: Stock ticker symbol
            
        Returns:
            Analyst recommendations data
        """
        try:
            stock = yf.Ticker(ticker)
            
            recommendations = {}
            
            # Get recommendations
            if hasattr(stock, 'recommendations'):
                recs = stock.recommendations
                if recs is not None and not recs.empty:
                    latest_recs = recs.tail(10)  # Last 10 recommendations
                    recommendations["recent"] = latest_recs.to_dict()
            
            # Get analyst info from info dict
            info = stock.info
            recommendations["target_mean"] = info.get("targetMeanPrice")
            recommendations["target_high"] = info.get("targetHighPrice")
            recommendations["target_low"] = info.get("targetLowPrice")
            recommendations["number_of_analysts"] = info.get("numberOfAnalystOpinions")
            recommendations["recommendation_key"] = info.get("recommendationKey")
            
            return recommendations
        except Exception as e:
            logger.error(f"Error fetching recommendations for {ticker}: {e}")
            return {}
    
    def extract_growth_metrics(self, financials: Dict[str, Any]) -> Dict[str, float]:
        """
        Extract growth metrics from financial data
        
        Args:
            financials: Financial statements dictionary
            
        Returns:
            Dictionary of growth metrics
        """
        metrics = {}
        
        try:
            # Extract revenue growth
            if "Total Revenue" in financials:
                revenues = financials["Total Revenue"]
                if len(revenues) >= 2:
                    # Calculate year-over-year growth
                    growth_rates = []
                    revenue_values = list(revenues.values())
                    for i in range(1, len(revenue_values)):
                        if revenue_values[i-1] != 0:
                            growth = (revenue_values[i] - revenue_values[i-1]) / revenue_values[i-1]
                            growth_rates.append(growth)
                    
                    if growth_rates:
                        metrics["revenue_growth_avg"] = sum(growth_rates) / len(growth_rates)
                        metrics["revenue_growth_latest"] = growth_rates[-1] if growth_rates else 0
            
            # Extract profit margins
            if "Net Income" in financials and "Total Revenue" in financials:
                net_income = list(financials["Net Income"].values())
                revenue = list(financials["Total Revenue"].values())
                if net_income and revenue and revenue[0] != 0:
                    metrics["profit_margin"] = net_income[0] / revenue[0]
            
            # Extract EBITDA if available
            if "EBITDA" in financials:
                ebitda = list(financials["EBITDA"].values())
                revenue = list(financials.get("Total Revenue", {}).values())
                if ebitda and revenue and revenue[0] != 0:
                    metrics["ebitda_margin"] = ebitda[0] / revenue[0]
            
        except Exception as e:
            logger.error(f"Error extracting growth metrics: {e}")
        
        return metrics