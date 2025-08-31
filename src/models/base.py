"""
Base models for all agents
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime


class StockRequest(BaseModel):
    """Request model for stock analysis"""
    symbol: str = Field(..., description="Stock ticker symbol")
    
    @validator("symbol")
    def validate_symbol(cls, value: str) -> str:
        """Validate and normalize stock symbol"""
        if not value:
            raise ValueError("Stock symbol cannot be empty")
        # Convert to uppercase and strip whitespace
        return value.upper().strip()
    

class AnalysisSource(BaseModel):
    """Model for data source information"""
    url: str = Field(..., description="URL of the data source")
    title: str = Field(..., description="Title or description of the source")
    date: Optional[datetime] = Field(None, description="Date of the source")
    

class BaseAnalysis(BaseModel):
    """Base model for all analysis results"""
    symbol: str = Field(..., description="Stock ticker symbol analyzed")
    sources: List[AnalysisSource] = Field(default_factory=list, description="Data sources used")
    timestamp: datetime = Field(default_factory=datetime.now, description="Analysis timestamp")