"""
DCF Analysis models
"""
from typing import Optional
from pydantic import BaseModel, Field, field_validator
from src.models.base import BaseAnalysis


class DCFInputParameters(BaseModel):
    """Structured input parameters for DCF calculation"""
    revenue_growth_rate: Optional[float] = Field(None, description="Revenue growth rate used")
    fcf_growth_rate: Optional[float] = Field(None, description="Free cash flow growth rate")
    terminal_growth_rate: Optional[float] = Field(None, description="Terminal growth rate")
    discount_rate: Optional[float] = Field(None, description="WACC/Discount rate")
    risk_free_rate: Optional[float] = Field(None, description="Risk-free rate used")
    market_risk_premium: Optional[float] = Field(None, description="Market risk premium")
    beta: Optional[float] = Field(None, description="Company beta")
    cost_of_debt: Optional[float] = Field(None, description="Cost of debt")
    tax_rate: Optional[float] = Field(None, description="Corporate tax rate")
    debt_to_equity: Optional[float] = Field(None, description="Debt to equity ratio")
    projection_years: Optional[int] = Field(None, description="Number of projection years")
    shares_outstanding: Optional[float] = Field(None, description="Number of shares outstanding")
    free_cash_flow_ttm: Optional[float] = Field(None, description="Trailing twelve months free cash flow")
    
    class Config:
        extra = "forbid"


class DCFAnalysis(BaseAnalysis):
    """Model for DCF valuation results"""
    current_price: float = Field(..., description="Current stock price")
    intrinsic_value: float = Field(..., description="Calculated intrinsic value")
    growth_rate_used: float = Field(..., description="Revenue growth rate used in calculation")
    discount_rate_used: float = Field(..., description="Discount rate used in calculation")
    terminal_growth_rate: float = Field(0.025, description="Terminal growth rate used")
    free_cash_flow: Optional[float] = Field(None, description="Latest free cash flow")
    upside_potential: Optional[float] = Field(None, description="Percentage upside/downside")
    input_parameters: Optional[DCFInputParameters] = Field(
        None,
        description="Structured input parameters used in the DCF calculation"
    )
    confidence_lvl: int = Field(
        50,
        ge=0,
        le=100,
        description="Confidence level (0-100) based on project stability, data integrity, and management ability"
    )
    remarks: str = Field(
        "",
        description="Concise explanation of growth rate derivation, calculation methodology, and confidence assessment"
    )
    
    @field_validator('confidence_lvl')
    @classmethod
    def validate_confidence_level(cls, v: int) -> int:
        """Ensure confidence level is between 0 and 100"""
        if not 0 <= v <= 100:
            raise ValueError('Confidence level must be between 0 and 100')
        return v
    
    def model_post_init(self, __context) -> None:
        """Calculate upside potential after initialization"""
        super().model_post_init(__context)
        if self.current_price > 0:
            self.upside_potential = ((self.intrinsic_value - self.current_price) / self.current_price) * 100

    def to_dict(self) -> dict:
        """Convert model to dictionary"""
        return self.model_dump()
    
    def to_json(self) -> str:
        """Convert model to JSON string"""
        return self.model_dump_json()