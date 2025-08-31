"""
Financial calculations tools
"""
import logging
from typing import Dict, Any

from src.config import settings

logger = logging.getLogger(__name__)


def calc_dcf(
    free_cash_flow: float,
    growth_rate: float,
    discount_rate: float,
    terminal_growth: float = None,
    years: int = 10,
    shares_outstanding: float = 1.0
) -> float:
    """
    Calculate intrinsic value using Discounted Cash Flow method
    
    Args:
        free_cash_flow: Current free cash flow
        growth_rate: Revenue/FCF growth rate for first 5 years
        discount_rate: Discount rate (WACC)
        terminal_growth: Terminal growth rate (default from settings)
        years: Projection period (default 10 years)
        shares_outstanding: Number of shares outstanding
        
    Returns:
        Intrinsic value per share
    """
    if terminal_growth is None:
        terminal_growth = settings.terminal_growth
    
    # Validate inputs
    if discount_rate <= terminal_growth:
        logger.error(f"Discount rate ({discount_rate}) must be greater than terminal growth ({terminal_growth})")
        raise ValueError("Discount rate must be greater than terminal growth rate")
    
    if free_cash_flow <= 0:
        logger.warning(f"Free cash flow is non-positive: {free_cash_flow}")
        return 0
    
    # Calculate present value of cash flows
    total_pv = 0
    
    # Years 1-5: Use full growth rate
    for year in range(1, 6):
        cf = free_cash_flow * ((1 + growth_rate) ** year)
        pv = cf / ((1 + discount_rate) ** year)
        total_pv += pv
        logger.debug(f"Year {year}: CF={cf:,.0f}, PV={pv:,.0f}")
    
    # Years 6-10: Use half of growth rate
    half_growth = growth_rate / 2
    year_5_cf = free_cash_flow * ((1 + growth_rate) ** 5)
    
    for year in range(6, 11):
        cf = year_5_cf * ((1 + half_growth) ** (year - 5))
        pv = cf / ((1 + discount_rate) ** year)
        total_pv += pv
        logger.debug(f"Year {year}: CF={cf:,.0f}, PV={pv:,.0f}")
    
    # Terminal value
    year_10_cf = year_5_cf * ((1 + half_growth) ** 5)
    terminal_cf = year_10_cf * (1 + terminal_growth)
    terminal_value = terminal_cf / (discount_rate - terminal_growth)
    pv_terminal = terminal_value / ((1 + discount_rate) ** 10)
    
    logger.debug(f"Terminal value: {terminal_value:,.0f}, PV={pv_terminal:,.0f}")
    
    # Total enterprise value
    enterprise_value = total_pv + pv_terminal
    
    # Calculate per-share value
    if shares_outstanding > 0:
        intrinsic_value = enterprise_value / shares_outstanding
    else:
        intrinsic_value = enterprise_value
    
    logger.info(f"DCF Calculation: EV={enterprise_value:,.0f}, Intrinsic Value={intrinsic_value:,.2f}")
    
    return intrinsic_value


def calculate_wacc(
    risk_free_rate: float = None,
    market_return: float = None,
    beta: float = 1.0,
    tax_rate: float = None,
    debt_ratio: float = 0.3,
    cost_of_debt: float = 0.04
) -> float:
    """
    Calculate Weighted Average Cost of Capital (WACC)
    
    Args:
        risk_free_rate: Risk-free rate (default from settings)
        market_return: Expected market return (default from settings)
        beta: Company's beta
        tax_rate: Corporate tax rate (default from settings)
        debt_ratio: Debt to total capital ratio
        cost_of_debt: Cost of debt
        
    Returns:
        WACC as decimal
    """
    if risk_free_rate is None:
        risk_free_rate = settings.risk_free_rate
    if market_return is None:
        market_return = settings.market_return
    if tax_rate is None:
        tax_rate = settings.tax_rate
    
    # Calculate cost of equity using CAPM
    cost_of_equity = risk_free_rate + beta * (market_return - risk_free_rate)
    
    # Calculate equity ratio
    equity_ratio = 1 - debt_ratio
    
    # Calculate WACC
    wacc = (equity_ratio * cost_of_equity) + (debt_ratio * cost_of_debt * (1 - tax_rate))
    
    logger.info(f"WACC Calculation: Cost of Equity={cost_of_equity:.3f}, WACC={wacc:.3f}")
    
    return wacc


def calculate_discount_rate(stock_data: Dict[str, Any]) -> float:
    """
    Calculate appropriate discount rate for DCF
    
    Args:
        stock_data: Dictionary with stock financial data
        
    Returns:
        Discount rate as decimal
    """
    beta = stock_data.get("beta", 1.0)
    total_debt = stock_data.get("total_debt", 0)
    market_cap = stock_data.get("market_cap", 1)
    
    # Calculate debt ratio
    total_capital = market_cap + total_debt
    debt_ratio = total_debt / total_capital if total_capital > 0 else 0.3
    
    # Calculate WACC
    return calculate_wacc(beta=beta, debt_ratio=debt_ratio)