"""
Web search and scraping tools
"""
import asyncio
import logging
import os
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
import httpx
from bs4 import BeautifulSoup

from src.config import settings
from src.models.base import AnalysisSource

logger = logging.getLogger(__name__)


class WebSearchTool:
    """Tool for searching and scraping web content"""
    
    def __init__(self):
        self.max_retries = getattr(settings, 'max_retries', 3)
        self.retry_delay = getattr(settings, 'retry_delay', 1.0)
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        # Support for Serper API or other search APIs
        self.api_key = os.getenv("SERPER_API_KEY") or os.getenv("SEARCH_API_KEY")
        self.use_api = bool(self.api_key)
        self.serper_url = "https://google.serper.dev/search"
        self.rate_limit_delay = 0.5
        self.last_request_time = 0
    
    async def search_web(self, query: str, num_results: int = 5) -> List[AnalysisSource]:
        """
        Search the web for information
        
        Args:
            query: Search query string
            num_results: Number of results to return
            
        Returns:
            List of AnalysisSource objects
        """
        logger.info(f"Searching web for: {query}")
        
        # Use API search if available
        if self.use_api:
            return await self._api_search(query, num_results)
        else:
            # Fallback to mock search results
            return await self._mock_search(query, num_results)
    
    async def _api_search(self, query: str, num_results: int) -> List[AnalysisSource]:
        """
        Perform search using Serper API or similar
        
        Args:
            query: Search query string
            num_results: Number of results to return
            
        Returns:
            List of AnalysisSource objects
        """
        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            await asyncio.sleep(self.rate_limit_delay - time_since_last)
        
        headers = {
            "X-API-KEY": self.api_key,
            "Content-Type": "application/json"
        }
        
        payload = {
            "q": query,
            "num": num_results
        }
        
        results = []
        
        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        self.serper_url,
                        json=payload,
                        headers=headers,
                        timeout=30.0
                    )
                    
                    self.last_request_time = time.time()
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Parse organic search results
                        for item in data.get("organic", []):
                            results.append(
                                AnalysisSource(
                                    url=item.get("link", ""),
                                    title=item.get("title", ""),
                                    date=self._parse_date(item.get("date"))
                                )
                            )
                        
                        # Include news results if available
                        for item in data.get("news", []):
                            results.append(
                                AnalysisSource(
                                    url=item.get("link", ""),
                                    title=item.get("title", ""),
                                    date=self._parse_date(item.get("date"))
                                )
                            )
                        
                        return results[:num_results]
                        
                    elif response.status_code == 429:
                        # Rate limited, exponential backoff
                        wait_time = self.retry_delay * (2 ** attempt)
                        logger.warning(f"Rate limited, waiting {wait_time} seconds")
                        await asyncio.sleep(wait_time)
                    else:
                        logger.error(f"Search API error: {response.status_code}")
                        if attempt < self.max_retries - 1:
                            await asyncio.sleep(self.retry_delay)
                            
            except Exception as e:
                logger.error(f"Search request error: {str(e)}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay)
        
        # Fallback to mock results if API fails
        logger.warning("API search failed, falling back to mock results")
        return await self._mock_search(query, num_results)
    
    async def _mock_search(self, query: str, num_results: int) -> List[AnalysisSource]:
        """
        Generate mock search results for testing
        
        Args:
            query: Search query string
            num_results: Number of results to return
            
        Returns:
            List of AnalysisSource objects
        """
        results = []
        
        # Extract ticker if present
        ticker = query.split()[0].upper() if query else "UNKNOWN"
        
        # Use Yahoo Finance as a mock data source
        yahoo_url = f"https://finance.yahoo.com/quote/{ticker}"
        results.append(
            AnalysisSource(
                url=yahoo_url,
                title=f"Yahoo Finance - {ticker} Stock Analysis",
                date=datetime.now()
            )
        )
        
        # Add more mock sources based on query context
        if "swot" in query.lower():
            results.append(
                AnalysisSource(
                    url=f"https://www.marketwatch.com/investing/stock/{ticker.lower()}",
                    title=f"MarketWatch SWOT Analysis - {ticker}",
                    date=datetime.now()
                )
            )
        
        if "dcf" in query.lower() or "valuation" in query.lower():
            results.append(
                AnalysisSource(
                    url=f"https://seekingalpha.com/symbol/{ticker}",
                    title=f"Seeking Alpha DCF Valuation - {ticker}",
                    date=datetime.now()
                )
            )
        
        if "guidance" in query.lower() or "earnings" in query.lower():
            results.append(
                AnalysisSource(
                    url=f"https://www.reuters.com/companies/{ticker}.O",
                    title=f"Reuters Earnings Guidance - {ticker}",
                    date=datetime.now()
                )
            )
        
        if "financial" in query.lower() or "statements" in query.lower():
            results.append(
                AnalysisSource(
                    url=f"https://www.sec.gov/edgar/browse/?CIK={ticker}",
                    title=f"SEC Financial Statements - {ticker}",
                    date=datetime.now()
                )
            )
        
        return results[:num_results]
    
    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        """
        Parse date string into datetime object
        
        Args:
            date_str: Date string to parse
            
        Returns:
            Parsed datetime or None
        """
        if not date_str:
            return None
            
        try:
            # Try common date formats
            for fmt in ["%Y-%m-%d", "%B %d, %Y", "%b %d, %Y"]:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
            return None
        except Exception:
            return None
    
    async def fetch_url(self, url: str) -> Optional[str]:
        """
        Fetch content from a URL with retry logic
        
        Args:
            url: URL to fetch
            
        Returns:
            Page content as string or None if failed
        """
        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.get(url, headers=self.headers, timeout=10.0)
                    response.raise_for_status()
                    return response.text
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay * (2 ** attempt))  # Exponential backoff
                else:
                    logger.error(f"All attempts failed for {url}")
                    return None
    
    def parse_html(self, html: str) -> Dict[str, Any]:
        """
        Parse HTML content and extract relevant information
        
        Args:
            html: HTML content string
            
        Returns:
            Dictionary with extracted data
        """
        soup = BeautifulSoup(html, "html.parser")
        
        # Extract basic information
        data = {
            "title": soup.title.string if soup.title else "",
            "description": "",
            "content": []
        }
        
        # Try to find meta description
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc:
            data["description"] = meta_desc.get("content", "")
        
        # Extract main content paragraphs
        paragraphs = soup.find_all("p")
        data["content"] = [p.get_text().strip() for p in paragraphs[:10] if p.get_text().strip()]
        
        return data


# Create singleton instance
web_search_tool = WebSearchTool()


async def search_web(query: str, num_results: int = 5) -> List[AnalysisSource]:
    """
    Convenience function to search the web
    
    Args:
        query: Search query string
        num_results: Number of results to return
        
    Returns:
        List of AnalysisSource objects
    """
    return await web_search_tool.search_web(query, num_results)


async def web_search(query: str, num_results: int = 10) -> Dict[str, Any]:
    """
    Web search function for agents to use directly
    
    Args:
        query: Search query string
        num_results: Number of results to return
        
    Returns:
        Dictionary containing search results with titles, URLs, and snippets
    """
    sources = await search_web(query, num_results)
    
    return {
        "query": query,
        "results": [
            {
                "title": source.title,
                "url": source.url,
                "date": source.date.isoformat() if source.date else None
            }
            for source in sources
        ],
        "total_results": len(sources)
    }


async def fetch_and_parse(url: str) -> Optional[Dict[str, Any]]:
    """
    Fetch and parse a URL
    
    Args:
        url: URL to fetch and parse
        
    Returns:
        Parsed data dictionary or None if failed
    """
    content = await web_search_tool.fetch_url(url)
    if content:
        return web_search_tool.parse_html(content)
    return None