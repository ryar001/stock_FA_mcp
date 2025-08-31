name: "Stock Fundamental Analysis MCP Server - Complete Implementation"
description: |

## Purpose
Build a comprehensive MCP server with multiple AI agents that perform different types of fundamental analysis on companies using their stock symbols. This PRP provides complete context for one-pass implementation success.

## Core Principles
1. **Context is King**: Include ALL necessary documentation, examples, and caveats
2. **Validation Loops**: Provide executable tests/lints the AI can run and fix
3. **Information Dense**: Use keywords and patterns from the codebase
4. **Progressive Success**: Start simple, validate, then enhance
5. **Global rules**: Be sure to follow all rules in CLAUDE.md

---

## Goal
Create a FastMCP server that exposes four AI agents as tools for comprehensive stock analysis:
- SWOT Agent: Performs SWOT analysis on companies
- DCF Agent: Calculates intrinsic value using DCF methodology
- Past Guidance Agent: Analyzes historical guidance vs consensus
- Full Report Agent: Orchestrates all agents to generate comprehensive reports

## Why
- **Business Value**: Automates fundamental analysis research that typically takes hours
- **User Impact**: Provides instant, data-driven insights for investment decisions
- **Problem Solved**: Eliminates manual data gathering and analysis for investors
- **Integration**: Works with Claude and other AI assistants via MCP protocol

## What
MCP server exposing AI-powered stock analysis tools that:
- Accept stock symbols as input
- Gather data from web sources automatically
- Return structured JSON analysis results
- Support both individual and comprehensive analysis

### Success Criteria
- [ ] All four agents functional and returning valid JSON
- [ ] Web scraping/search working for data gathering
- [ ] MCP server properly exposing all tools
- [ ] Comprehensive error handling and validation
- [ ] All tests passing with >80% coverage

## All Needed Context

### Documentation & References
```yaml
# MUST READ - Include these in your context window
- url: https://ai.pydantic.dev/
  why: Pydantic AI documentation for agent creation, tools, dependencies
  sections: 
    - https://ai.pydantic.dev/agents/ (Agent basics)
    - https://ai.pydantic.dev/tools/ (Tool creation)
    - https://ai.pydantic.dev/results/ (Structured outputs)
  
- url: https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/quickstart.html
  why: Autogen for orchestrating multiple agents in full_report_agent
  critical: Use async patterns, proper message passing between agents
  
- url: https://gofastmcp.com/getting-started/welcome
  why: FastMCP for creating the MCP server
  sections:
    - https://gofastmcp.com/getting-started/quickstart (Basic server setup)
    - https://gofastmcp.com/tools/creating-tools (Tool creation)
  
- file: examples/pydantic_agent/tools.py
  why: Pattern for creating Pydantic AI agents with proper error handling
  
- file: examples/pydantic_agent/models.py
  why: Pattern for Pydantic model structures
  
- file: examples/autogen_examples/app_team.py
  why: Pattern for Autogen team coordination

- file: examples/agent_specs/swot_agent.md
  why: Requirements for SWOT agent implementation
  
- file: examples/agent_specs/dcf_agent.md
  why: Requirements for DCF agent implementation
  
- file: examples/agent_specs/past_guidance_agent.md
  why: Requirements for Past Guidance agent implementation
  
- file: examples/agent_specs/full_report_agent.md
  why: Requirements for Full Report agent orchestration
```

### Current Codebase tree
```bash
.
├── examples/
│   ├── agent_specs/
│   │   ├── dcf_agent.md
│   │   ├── full_report_agent.md
│   │   ├── past_guidance_agent.md
│   │   └── swot_agent.md
│   ├── autogen_examples/
│   │   ├── app_agent.py
│   │   ├── app_team.py
│   │   └── app_team_user_proxy.py
│   └── pydantic_agent/
│       ├── coder_agent.py
│       ├── critic_agent.py
│       ├── main.py
│       ├── models.py
│       └── tools.py
├── src/
├── tests/
├── requirements.txt
└── pytest.ini
```

### Desired Codebase tree with files to be added
```bash
.
├── src/
│   ├── __init__.py
│   ├── mcp_server.py          # FastMCP server entry point
│   ├── config.py               # Configuration and environment variables
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py            # Base models for all agents
│   │   ├── swot.py            # SWOT analysis models
│   │   ├── dcf.py             # DCF analysis models
│   │   ├── guidance.py        # Past guidance models
│   │   └── report.py          # Full report models
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── swot_agent.py      # SWOT analysis agent
│   │   ├── dcf_agent.py       # DCF calculation agent
│   │   ├── guidance_agent.py  # Past guidance agent
│   │   └── report_agent.py    # Full report orchestrator
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── web_search.py      # Web search/scraping tools
│   │   ├── financial_data.py  # Financial data gathering
│   │   └── calculations.py    # DCF calculations
│   └── utils/
│       ├── __init__.py
│       └── validators.py      # Input validation utilities
├── tests/
│   ├── __init__.py
│   ├── test_swot_agent.py
│   ├── test_dcf_agent.py
│   ├── test_guidance_agent.py
│   ├── test_report_agent.py
│   ├── test_mcp_server.py
│   └── test_tools.py
├── .env                        # Environment variables
└── README.md                   # Updated documentation
```

### Known Gotchas & Library Quirks
```python
# CRITICAL: Pydantic AI requires async/await patterns
# Example: All agent.run() calls must be awaited

# CRITICAL: FastMCP tools must return dict or JSON-serializable objects
# Example: Convert Pydantic models to dict before returning

# CRITICAL: Autogen message passing requires specific format
# Example: Messages must be dict with 'role' and 'content' keys

# CRITICAL: Web scraping may hit rate limits
# Example: Implement exponential backoff and retry logic

# CRITICAL: Financial APIs often require API keys
# Example: Use environment variables for sensitive data

# GOTCHA: DCF calculations require specific data points
# Free cash flow, growth rates, discount rates - validate all exist

# GOTCHA: Pydantic v2 uses model_validate instead of parse_obj
# Always use model_validate_json for JSON parsing
```

## Implementation Blueprint

### Data models and structure

```python
# Base models for all agents (src/models/base.py)
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class StockRequest(BaseModel):
    symbol: str = Field(..., description="Stock ticker symbol")
    
class AnalysisSource(BaseModel):
    url: str
    title: str
    date: Optional[datetime] = None

# SWOT models (src/models/swot.py)
class SWOTAnalysis(BaseModel):
    strengths: List[str]
    weaknesses: List[str]
    opportunities: List[str]
    threats: List[str]
    sources: List[AnalysisSource]
    
# DCF models (src/models/dcf.py)
class DCFAnalysis(BaseModel):
    current_price: float
    intrinsic_value: float
    growth_rate_used: float
    discount_rate_used: float
    sources: List[AnalysisSource]
    
# Guidance models (src/models/guidance.py)
class GuidanceEntry(BaseModel):
    date: datetime
    guidance_summary: str
    consensus_beat: Optional[bool]
    source_url: str
    
class PastGuidanceAnalysis(BaseModel):
    entries: List[GuidanceEntry]
    sources: List[AnalysisSource]
    
# Full report model (src/models/report.py)
class FullReport(BaseModel):
    symbol: str
    dcf_analysis: DCFAnalysis
    swot_analysis: SWOTAnalysis
    past_guidance: PastGuidanceAnalysis
    summary: str
    sources: List[AnalysisSource]
```

### List of tasks to be completed in order

```yaml
Task 1: Set up project structure and configuration
CREATE src/__init__.py:
  - Empty file for package initialization
  
CREATE src/config.py:
  - Load environment variables using python-dotenv
  - Define API keys and configuration constants
  - PATTERN: Follow examples/pydantic_agent/main.py for env loading

Task 2: Create base models and validators
CREATE src/models/*.py:
  - MIRROR pattern from: examples/pydantic_agent/models.py
  - Use Pydantic BaseModel for all data structures
  - Add validators for stock symbols (uppercase, valid format)

Task 3: Implement web search and data gathering tools
CREATE src/tools/web_search.py:
  - Implement web_search() function that agents can use directly
  - Support both Serper API (if SERPER_API_KEY is set) and mock results
  - Add rate limiting with exponential backoff (0.5s between requests)
  - Return dictionary with search results: {"query", "results", "total_results"}
  - Each result contains: {"title", "url", "date"}
  - Implement search_web() function using httpx or requests
  - Return structured data matching AnalysisSource model
  
CREATE src/tools/financial_data.py:
  - Implement get_financial_data() for fetching stock data
  - Use yfinance or alpha_vantage for market data
  - Handle API errors gracefully

Task 4: Implement SWOT agent
CREATE src/agents/swot_agent.py:
  - PATTERN: Follow examples/pydantic_agent/tools.py structure
  - Create Pydantic AI agent with web search tools
  - System prompt for SWOT analysis expertise
  - Return SWOTAnalysis model

Task 5: Implement DCF agent
CREATE src/agents/dcf_agent.py:
  - Create calc_dcf() function for DCF calculations
  - Integrate financial data tools
  - Handle missing data gracefully
  - Return DCFAnalysis model

Task 6: Implement Past Guidance agent
CREATE src/agents/guidance_agent.py:
  - Search for historical guidance data
  - Compare with consensus estimates
  - Return PastGuidanceAnalysis model

Task 7: Implement Full Report orchestrator
CREATE src/agents/report_agent.py:
  - PATTERN: Follow examples/autogen_examples/app_team.py
  - Use Autogen to coordinate other agents
  - Aggregate results into FullReport model
  - Generate comprehensive summary

Task 8: Create FastMCP server
CREATE src/mcp_server.py:
  - PATTERN: Follow FastMCP quickstart guide
  - Register all four agents as tools
  - Handle async execution properly
  - Convert Pydantic models to dict for MCP

Task 9: Write comprehensive tests
CREATE tests/test_*.py:
  - PATTERN: Mirror test structure from examples
  - Test happy path, edge cases, and errors
  - Mock external API calls appropriately
  - Achieve >80% code coverage

Task 10: Update documentation
MODIFY README.md:
  - Add setup instructions
  - Document all MCP tools
  - Include usage examples
  - Add troubleshooting section
```

### Per task pseudocode

```python
# Task 3: Web Search Tool implementation
# src/tools/web_search.py
from src.tools.web_search import web_search

# The web_search function is now available for agents to use:
async def web_search(query: str, num_results: int = 10) -> dict:
    """
    Performs web searches to gather information
    
    Returns:
    {
        "query": "original query",
        "results": [
            {"title": "...", "url": "...", "date": "..."},
            ...
        ],
        "total_results": 10
    }
    """
    # Implementation details:
    # - Checks for SERPER_API_KEY or SEARCH_API_KEY in environment
    # - If API key exists, uses Serper API for real search results
    # - If no API key, returns mock results for testing
    # - Implements rate limiting (0.5s between requests)
    # - Retry logic with exponential backoff for failed requests
    # - Handles 429 rate limit responses gracefully

# Task 4: SWOT Agent implementation
# src/agents/swot_agent.py
from pydantic_ai import Agent
from src.models.swot import SWOTAnalysis, StockRequest
from src.tools.web_search import web_search

swot_agent = Agent(
    model="openai:gpt-4o-mini",  # or configured model
    system_prompt="""You are a financial analyst specializing in SWOT analysis.
    Search for and analyze company strengths, weaknesses, opportunities, and threats.
    Return structured JSON matching the SWOTAnalysis schema.""",
    output_type=SWOTAnalysis
)

@swot_agent.tool
async def search_company_info(symbol: str) -> dict:
    # PATTERN: Use the web_search tool directly
    results = await web_search(f"{symbol} company SWOT analysis strengths weaknesses")
    return {"search_results": results}

async def perform_swot_analysis(request: StockRequest) -> SWOTAnalysis:
    try:
        # PATTERN: Always validate input first
        validated = request.model_validate(request)
        
        # Run agent with retry logic
        result = await swot_agent.run(validated.symbol)
        
        # CRITICAL: Validate output structure
        return result.output
    except Exception as e:
        # PATTERN: Graceful error handling
        return SWOTAnalysis(
            strengths=["Error retrieving data"],
            weaknesses=[], opportunities=[], threats=[],
            sources=[]
        )

# Task 5: DCF Agent implementation
# src/agents/dcf_agent.py
async def calc_dcf(
    free_cash_flow: float,
    growth_rate: float,
    discount_rate: float,
    terminal_growth: float = 0.03,
    years: int = 10
) -> float:
    # CRITICAL: Validate inputs
    if discount_rate <= terminal_growth:
        raise ValueError("Discount rate must be > terminal growth")
    
    # Year 1-5: constant growth
    pv_cf = 0
    for year in range(1, 6):
        cf = free_cash_flow * ((1 + growth_rate) ** year)
        pv_cf += cf / ((1 + discount_rate) ** year)
    
    # Year 6-10: half growth rate
    half_growth = growth_rate / 2
    for year in range(6, 11):
        cf = free_cash_flow * ((1 + growth_rate) ** 5) * ((1 + half_growth) ** (year - 5))
        pv_cf += cf / ((1 + discount_rate) ** year)
    
    # Terminal value
    terminal_cf = cf * (1 + terminal_growth)
    terminal_value = terminal_cf / (discount_rate - terminal_growth)
    pv_terminal = terminal_value / ((1 + discount_rate) ** 10)
    
    return pv_cf + pv_terminal

# Task 7: Full Report Agent orchestration
# src/agents/report_agent.py
from autogen import AssistantAgent
import asyncio

class FullReportOrchestrator:
    def __init__(self):
        # PATTERN: Initialize sub-agents
        self.swot_agent = SwotAutogenAgent("SWOT_Analyst")
        self.dcf_agent = DcfAutogenAgent("DCF_Analyst")
        self.guidance_agent = GuidanceAutogenAgent("Guidance_Analyst")
        
    async def generate_full_report(self, symbol: str) -> FullReport:
        # PATTERN: Parallel execution for efficiency
        tasks = [
            self.swot_agent.analyze(symbol),
            self.dcf_agent.analyze(symbol),
            self.guidance_agent.analyze(symbol)
        ]
        
        # CRITICAL: Gather all results
        swot, dcf, guidance = await asyncio.gather(*tasks)
        
        # Generate summary using all data
        summary = await self._generate_summary(swot, dcf, guidance)
        
        return FullReport(
            symbol=symbol,
            dcf_analysis=dcf,
            swot_analysis=swot,
            past_guidance=guidance,
            summary=summary,
            sources=self._aggregate_sources(swot, dcf, guidance)
        )

# Task 8: FastMCP Server
# src/mcp_server.py
from fastmcp import FastMCP
from src.agents import swot_agent, dcf_agent, guidance_agent, report_agent

mcp = FastMCP("Stock Analysis Server")

@mcp.tool()
async def analyze_swot(symbol: str) -> dict:
    """Perform SWOT analysis on a company"""
    # CRITICAL: Convert Pydantic model to dict for MCP
    result = await swot_agent.perform_swot_analysis(StockRequest(symbol=symbol))
    return result.model_dump()

@mcp.tool()
async def analyze_dcf(symbol: str) -> dict:
    """Perform DCF valuation on a company"""
    result = await dcf_agent.perform_dcf_analysis(StockRequest(symbol=symbol))
    return result.model_dump()

@mcp.tool()
async def analyze_guidance(symbol: str) -> dict:
    """Analyze past guidance vs consensus"""
    result = await guidance_agent.get_past_guidance(StockRequest(symbol=symbol))
    return result.model_dump()

@mcp.tool()
async def generate_full_report(symbol: str) -> dict:
    """Generate comprehensive analysis report"""
    result = await report_agent.generate_full_report(symbol)
    return result.model_dump()
```

### Integration Points
```yaml
DATABASE:
  - Not required for initial implementation
  - Future: Cache analysis results
  
CONFIG:
  - add to: src/config.py
  - pattern: "OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')"
  - pattern: "SEARCH_API_KEY = os.getenv('SEARCH_API_KEY')"
  
ENVIRONMENT:
  - add to: .env
  - OPENAI_API_KEY=your_key_here
  - SERPER_API_KEY=your_key_here  # Optional: for real web search (get from serper.dev)
  - SEARCH_API_KEY=your_key_here  # Alternative to SERPER_API_KEY
  - MODEL_PROVIDER=openai:gpt-4o-mini
  # Note: If no search API key is provided, mock results will be used for testing
  
DEPENDENCIES:
  - add to: requirements.txt
  - pydantic-ai>=0.1.0
  - autogen>=0.2.0
  - fastmcp>=0.1.0
  - httpx>=0.24.0
  - yfinance>=0.2.0
  - python-dotenv>=1.0.0
```

## Validation Loop

### Level 1: Syntax & Style
```bash
# Run these FIRST - fix any errors before proceeding
ruff check src/ --fix           # Auto-fix style issues
mypy src/                        # Type checking

# Expected: No errors. If errors, READ and fix.
```

### Level 2: Unit Tests
```python
# tests/test_swot_agent.py
import pytest
from src.agents.swot_agent import perform_swot_analysis
from src.models.swot import StockRequest

@pytest.mark.asyncio
async def test_swot_happy_path():
    """Test SWOT analysis with valid input"""
    request = StockRequest(symbol="AAPL")
    result = await perform_swot_analysis(request)
    
    assert len(result.strengths) > 0
    assert len(result.weaknesses) > 0
    assert isinstance(result.sources, list)

@pytest.mark.asyncio
async def test_swot_invalid_symbol():
    """Test SWOT with invalid symbol"""
    request = StockRequest(symbol="")
    with pytest.raises(ValueError):
        await perform_swot_analysis(request)

# tests/test_dcf_agent.py
import pytest
from src.agents.dcf_agent import calc_dcf

def test_dcf_calculation():
    """Test DCF calculation logic"""
    fcf = 1000000  # $1M free cash flow
    intrinsic = await calc_dcf(
        free_cash_flow=fcf,
        growth_rate=0.15,  # 15% growth
        discount_rate=0.10  # 10% discount
    )
    assert intrinsic > 0
    assert intrinsic > fcf  # Should be worth more than current FCF

def test_dcf_invalid_rates():
    """Test DCF with invalid discount rate"""
    with pytest.raises(ValueError):
        await calc_dcf(
            free_cash_flow=1000000,
            growth_rate=0.15,
            discount_rate=0.02,  # Less than terminal growth
            terminal_growth=0.03
        )

# tests/test_mcp_server.py
import pytest
from src.mcp_server import analyze_swot

@pytest.mark.asyncio
async def test_mcp_swot_tool():
    """Test MCP server SWOT tool"""
    result = await analyze_swot("AAPL")
    
    assert isinstance(result, dict)
    assert "strengths" in result
    assert "weaknesses" in result
    assert "opportunities" in result
    assert "threats" in result
```

```bash
# Run unit tests
pytest tests/ -v --cov=src --cov-report=term-missing

# Expected: All tests pass, >80% coverage
# If failing: Fix implementation, don't mock to pass
```

### Level 3: Integration Test
```bash
# Start the MCP server
python -m src.mcp_server

# Test individual tools via MCP
mcp test analyze_swot --param symbol=AAPL
mcp test analyze_dcf --param symbol=AAPL
mcp test analyze_guidance --param symbol=AAPL
mcp test generate_full_report --param symbol=AAPL

# Expected: Valid JSON responses for each tool
# If error: Check logs for stack traces
```

### Level 4: End-to-End Test
```python
# Manual test script
import asyncio
from src.agents.report_agent import FullReportOrchestrator

async def test_e2e():
    orchestrator = FullReportOrchestrator()
    report = await orchestrator.generate_full_report("AAPL")
    
    print(f"Symbol: {report.symbol}")
    print(f"DCF Intrinsic Value: ${report.dcf_analysis.intrinsic_value:,.2f}")
    print(f"SWOT Strengths: {len(report.swot_analysis.strengths)}")
    print(f"Guidance Entries: {len(report.past_guidance.entries)}")
    print(f"Summary: {report.summary[:200]}...")

asyncio.run(test_e2e())
```

## Final Validation Checklist
- [ ] All tests pass: `pytest tests/ -v`
- [ ] No linting errors: `ruff check src/`
- [ ] No type errors: `mypy src/`
- [ ] MCP server starts: `python -m src.mcp_server`
- [ ] All four tools callable via MCP
- [ ] Error cases handled gracefully
- [ ] Web scraping includes retry logic
- [ ] API keys properly loaded from .env
- [ ] README.md updated with usage instructions
- [ ] Code follows patterns from examples/

## Anti-Patterns to Avoid
- ❌ Don't hardcode API keys - use environment variables
- ❌ Don't skip input validation - validate all user inputs
- ❌ Don't ignore rate limits - implement backoff
- ❌ Don't use sync functions in async context
- ❌ Don't catch all exceptions - be specific
- ❌ Don't return raw exceptions to users - format errors
- ❌ Don't create files >500 lines - split into modules
- ❌ Don't skip tests - test all critical paths

---

## Confidence Score: 8/10

**Reasoning**: 
- Strong context with example patterns from codebase
- Clear documentation links for all libraries
- Detailed implementation pseudocode
- Comprehensive validation gates
- Minor uncertainty around specific web scraping APIs (-1)
- Potential complexity in Autogen orchestration (-1)

**Success Factors**:
- Follow existing patterns from examples/
- Implement incrementally with validation at each step
- Use proper async/await patterns throughout
- Test each agent individually before orchestration