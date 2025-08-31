"""
Past Guidance Analysis models
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from src.models.base import BaseAnalysis


class GuidanceEntry(BaseModel):
    """Model for a single guidance entry"""
    date: datetime = Field(..., description="Date of the guidance")
    guidance_summary: str = Field(..., description="Summary of the guidance")
    consensus_beat: Optional[bool] = Field(None, description="Whether guidance beat consensus")
    source_url: str = Field(..., description="URL of the guidance source")
    

class PastGuidanceAnalysis(BaseAnalysis):
    """Model for past guidance analysis results"""
    entries: List[GuidanceEntry] = Field(default_factory=list, description="List of guidance entries")
    beat_rate: Optional[float] = Field(None, description="Percentage of times guidance beat consensus")
    
    def model_post_init(self, __context) -> None:
        """Calculate beat rate after initialization"""
        super().model_post_init(__context)
        if self.entries:
            beats = [e for e in self.entries if e.consensus_beat is True]
            total_with_consensus = [e for e in self.entries if e.consensus_beat is not None]
            if total_with_consensus:
                self.beat_rate = (len(beats) / len(total_with_consensus)) * 100