"""
Full Report Orchestrator Agent
"""
import logging
import asyncio

from src.models.report import FullReport
from src.models.base import StockRequest
from src.agents.swot_agent import perform_swot_analysis
from src.agents.dcf_agent import perform_dcf_analysis
from src.agents.guidance_agent import get_past_guidance
from src.config import settings

logger = logging.getLogger(__name__)


class FullReportOrchestrator:
    """Orchestrator for generating comprehensive analysis reports"""
    
    def __init__(self):
        """Initialize the orchestrator"""
        self.summary_agent = None
        self._initialize_summary_agent()
    
    def _initialize_summary_agent(self):
        """Initialize the summary generation agent"""
        try:
            # Only initialize if we have an API key
            if settings.openai_api_key:
                # Note: In production, properly configure the ChatCompletionClient
                # For now, we'll generate summaries without Autogen
                # model_config = {
                #     "model": "openai:gpt-4o-mini",
                #     "api_key": settings.openai_api_key
                # }
                pass
        except Exception as e:
            logger.warning(f"Could not initialize summary agent: {e}")
    
    async def generate_full_report(self, symbol: str) -> FullReport:
        """
        Generate a comprehensive analysis report
        
        Args:
            symbol: Stock ticker symbol
            
        Returns:
            FullReport object with all analyses
        """
        try:
            logger.info(f"Starting full report generation for {symbol}")
            
            # Create stock request
            request = StockRequest(symbol=symbol)
            
            # Run all analyses in parallel
            tasks = [
                perform_swot_analysis(request),
                perform_dcf_analysis(request),
                get_past_guidance(request)
            ]
            
            # Gather all results
            swot, dcf, guidance = await asyncio.gather(*tasks)
            
            # Generate executive summary
            summary = self._generate_summary(symbol, swot, dcf, guidance)
            
            # Create full report
            report = FullReport(
                symbol=symbol,
                dcf_analysis=dcf,
                swot_analysis=swot,
                past_guidance=guidance,
                summary=summary,
                sources=[]  # Will be aggregated in model_post_init
            )
            
            logger.info(f"Full report generation complete for {symbol}")
            return report
            
        except Exception as e:
            logger.error(f"Error generating full report for {symbol}: {e}")
            raise
    
    def _generate_summary(self, symbol: str, swot, dcf, guidance) -> str:
        """
        Generate executive summary from all analyses
        
        Args:
            symbol: Stock ticker symbol
            swot: SWOT analysis result
            dcf: DCF analysis result
            guidance: Past guidance analysis result
            
        Returns:
            Executive summary string
        """
        try:
            # Calculate key insights
            upside = dcf.upside_potential if dcf.upside_potential else 0
            valuation = "undervalued" if upside > 10 else "overvalued" if upside < -10 else "fairly valued"
            
            beat_rate = guidance.beat_rate if guidance.beat_rate else 0
            guidance_trend = "strong" if beat_rate > 70 else "mixed" if beat_rate > 50 else "weak"
            
            # Generate summary
            summary = f"""## Executive Summary for {symbol}

### Valuation Assessment
Based on DCF analysis, {symbol} appears to be **{valuation}** with an intrinsic value of ${dcf.intrinsic_value:.2f} compared to the current price of ${dcf.current_price:.2f}, representing a {abs(upside):.1f}% {'upside' if upside > 0 else 'downside'} potential.

### Company Position
**Key Strengths:** {', '.join(swot.strengths[:2]) if swot.strengths else 'Strong market position'}
**Main Challenges:** {', '.join(swot.weaknesses[:2]) if swot.weaknesses else 'Competitive pressure'}

### Growth Outlook
The company has demonstrated {guidance_trend} execution with a {beat_rate:.0f}% consensus beat rate. Growth assumptions of {dcf.growth_rate_used:.1%} appear {'conservative' if dcf.growth_rate_used < 0.15 else 'aggressive' if dcf.growth_rate_used > 0.25 else 'reasonable'} given historical performance.

### Investment Thesis
**Opportunities:** {', '.join(swot.opportunities[:2]) if swot.opportunities else 'Market expansion potential'}
**Risks:** {', '.join(swot.threats[:2]) if swot.threats else 'Market volatility'}

### Recommendation
{'BUY' if upside > 20 else 'SELL' if upside < -20 else 'HOLD'} - {symbol} presents {'an attractive investment opportunity' if upside > 20 else 'limited upside potential' if upside < 20 else 'significant downside risk'} at current levels."""
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return f"Comprehensive analysis complete for {symbol}. Please review the detailed sections for insights."


# Create singleton instance
full_report_orchestrator = FullReportOrchestrator()


async def generate_full_report(symbol: str) -> FullReport:
    """
    Convenience function to generate full report
    
    Args:
        symbol: Stock ticker symbol
        
    Returns:
        FullReport object
    """
    return await full_report_orchestrator.generate_full_report(symbol)