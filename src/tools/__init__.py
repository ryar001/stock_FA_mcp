"""
Tools for Stock Analysis MCP Server
"""
from src.tools.web_search import search_web, fetch_and_parse, WebSearchTool
from src.tools.financial_data import get_financial_data, FinancialDataTool
from src.tools.calculations import calc_dcf, calculate_wacc, calculate_discount_rate

__all__ = [
    "search_web",
    "fetch_and_parse",
    "WebSearchTool",
    "get_financial_data", 
    "FinancialDataTool",
    "calc_dcf",
    "calculate_wacc",
    "calculate_discount_rate",
]