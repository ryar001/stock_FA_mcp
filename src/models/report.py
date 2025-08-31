"""
Full Report models
"""
from typing import List
from pydantic import Field
from src.models.base import BaseAnalysis, AnalysisSource
from src.models.dcf import DCFAnalysis
from src.models.swot import SWOTAnalysis
from src.models.guidance import PastGuidanceAnalysis


class FullReport(BaseAnalysis):
    """Model for comprehensive analysis report"""
    dcf_analysis: DCFAnalysis = Field(..., description="DCF valuation analysis")
    swot_analysis: SWOTAnalysis = Field(..., description="SWOT analysis")
    past_guidance: PastGuidanceAnalysis = Field(..., description="Past guidance analysis")
    summary: str = Field(..., description="Executive summary of the analysis")
    
    def model_post_init(self, __context) -> None:
        """Aggregate sources from all analyses"""
        super().model_post_init(__context)
        # Aggregate all sources from sub-analyses
        all_sources: List[AnalysisSource] = []
        all_sources.extend(self.dcf_analysis.sources)
        all_sources.extend(self.swot_analysis.sources)
        all_sources.extend(self.past_guidance.sources)
        
        # Remove duplicates based on URL
        seen_urls = set()
        unique_sources = []
        for source in all_sources:
            if source.url not in seen_urls:
                seen_urls.add(source.url)
                unique_sources.append(source)
        
        self.sources = unique_sources