"""
Pydantic models for Stock Analysis FastMCP Server
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class DCFRequest(BaseModel):
    """Request model for DCF valuation"""
    ticker: str = Field(..., description="Stock ticker symbol")
    use_guidance: bool = Field(True, description="Use company guidance if available")
    custom_growth_rate: Optional[float] = Field(None, ge=0, le=1, description="Override growth rate")
    risk_free_rate: Optional[float] = Field(None, ge=0, le=0.2, description="Override risk-free rate")
    
    @field_validator('ticker')
    @classmethod
    def validate_ticker(cls, v):
        return v.upper().strip()


class DCFResponse(BaseModel):
    """Response model for DCF valuation"""
    ticker: str
    current_price: float
    intrinsic_value: float
    margin_of_safety: float
    growth_rates: Dict[str, float]  # year1-5, year6-10, terminal
    discount_rate: float
    sources: List[str]
    calculation_date: datetime
    sensitivity_analysis: Optional[Dict[str, Dict[str, float]]] = None


class SWOTRequest(BaseModel):
    """Request model for SWOT analysis"""
    ticker: str = Field(..., description="Stock ticker symbol")
    include_competitors: bool = Field(False, description="Include competitive analysis")
    
    @field_validator('ticker')
    @classmethod
    def validate_ticker(cls, v):
        return v.upper().strip()


class SWOTResponse(BaseModel):
    """Response model for SWOT analysis"""
    ticker: str
    strengths: List[str]
    weaknesses: List[str]
    opportunities: List[str]
    threats: List[str]
    sources: List[str]
    analysis_date: datetime
    competitor_analysis: Optional[Dict[str, Any]] = None


class GuidanceRequest(BaseModel):
    """Request model for past guidance"""
    ticker: str = Field(..., description="Stock ticker symbol")
    quarters_back: int = Field(8, ge=1, le=20, description="Number of quarters to look back")
    
    @field_validator('ticker')
    @classmethod
    def validate_ticker(cls, v):
        return v.upper().strip()


class GuidanceResponse(BaseModel):
    """Response model for past guidance"""
    ticker: str
    guidance_history: List[Dict[str, Any]]  # date, metric, guidance, actual, beat/miss
    sources: List[str]
    analysis_date: datetime


class FullReportRequest(BaseModel):
    """Request model for full investment report"""
    ticker: str = Field(..., description="Stock ticker symbol")
    include_dcf: bool = Field(True)
    include_swot: bool = Field(True)
    include_guidance: bool = Field(True)
    
    @field_validator('ticker')
    @classmethod
    def validate_ticker(cls, v):
        return v.upper().strip()


class FullReportResponse(BaseModel):
    """Response model for full investment report"""
    ticker: str
    executive_summary: str
    dcf_analysis: Optional[DCFResponse] = None
    swot_analysis: Optional[SWOTResponse] = None
    past_guidance: Optional[GuidanceResponse] = None
    recommendation: str  # BUY/HOLD/SELL
    risk_assessment: str
    report_date: datetime
    all_sources: List[str]


class StockInfo(BaseModel):
    """Model for stock information"""
    ticker: str
    name: str
    sector: Optional[str] = None
    industry: Optional[str] = None
    market_cap: Optional[float] = None
    pe_ratio: Optional[float] = None
    dividend_yield: Optional[float] = None
    beta: Optional[float] = None
    revenue: Optional[float] = None
    net_income: Optional[float] = None
    total_debt: Optional[float] = None
    total_cash: Optional[float] = None
    shares_outstanding: Optional[float] = None