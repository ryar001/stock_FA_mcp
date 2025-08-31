"""
SWOT Analysis models
"""
from typing import List
from pydantic import Field
from src.models.base import BaseAnalysis


class SWOTAnalysis(BaseAnalysis):
    """Model for SWOT analysis results"""
    strengths: List[str] = Field(default_factory=list, description="Company strengths")
    weaknesses: List[str] = Field(default_factory=list, description="Company weaknesses")
    opportunities: List[str] = Field(default_factory=list, description="Market opportunities")
    threats: List[str] = Field(default_factory=list, description="Market threats or risks")