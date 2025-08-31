"""
Input validation utilities
"""
import re
from typing import Optional


def validate_stock_symbol(symbol: str) -> bool:
    """
    Validate stock ticker symbol
    
    Args:
        symbol: Stock ticker symbol
        
    Returns:
        True if valid, False otherwise
    """
    if not symbol:
        return False
    
    # Basic validation: 1-5 uppercase letters
    pattern = r"^[A-Z]{1,5}$"
    return bool(re.match(pattern, symbol.upper().strip()))


def normalize_symbol(symbol: str) -> Optional[str]:
    """
    Normalize stock ticker symbol
    
    Args:
        symbol: Stock ticker symbol
        
    Returns:
        Normalized symbol or None if invalid
    """
    if not symbol:
        return None
    
    normalized = symbol.upper().strip()
    
    if validate_stock_symbol(normalized):
        return normalized
    
    return None