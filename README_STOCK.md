# Stock Fundamental Analysis MCP Server

A comprehensive MCP (Model Context Protocol) server that provides AI-powered fundamental analysis tools for stocks. The server exposes four specialized AI agents that perform different types of analysis on companies using their stock symbols.

## Current Status (September 3, 2025)

✅ **Completed:**
- Core project structure implemented
- All four agents (SWOT, DCF, Past Guidance, Full Report) created
- Pydantic models for data validation
- Financial data tools using yfinance
- DCF calculation engine with WACC
- MCP server setup with FastMCP v2.2.0
- Import issues fixed (WebSearchTool compatibility)
- Manual testing framework created

🔄 **In Progress:**
- Integration testing with live data
- Handling rate limiting from Yahoo Finance API
- Web search tool optimization

⏳ **Pending:**
- Complete end-to-end testing
- Production deployment configuration
- Enhanced error handling for API rate limits

## Features

- **SWOT Analysis Agent**: Analyzes company strengths, weaknesses, opportunities, and threats
- **DCF Valuation Agent**: Calculates intrinsic value using Discounted Cash Flow methodology
- **Past Guidance Agent**: Analyzes historical earnings guidance vs consensus estimates
- **Full Report Agent**: Orchestrates all agents to generate comprehensive investment reports

## Architecture

```
src/
├── agents/           # AI agents for different analysis types
│   ├── swot_agent.py
│   ├── dcf_agent.py
│   ├── guidance_agent.py
│   └── report_agent.py
├── models/           # Pydantic data models
│   ├── base.py
│   ├── swot.py
│   ├── dcf.py
│   ├── guidance.py
│   └── report.py
├── tools/            # Web scraping, financial data, and calculation tools
│   ├── web_search.py
│   ├── financial_data.py
│   └── calculations.py
├── utils/            # Validation utilities
│   └── validators.py
└── server.py         # FastMCP server entry point
```

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd stock_FA_mcp
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key:
# OPENAI_API_KEY=your_key_here
```

## Usage

### Starting the MCP Server

```bash
python -m src.server
```

The server will start and expose the following MCP tools:

### Available MCP Tools

#### 1. analyze_swot
Performs SWOT analysis on a company.

**Input:**
- `symbol` (string): Stock ticker symbol (e.g., "AAPL", "GOOGL")

**Output:**
```json
{
  "symbol": "AAPL",
  "strengths": ["Strong brand", "Innovation", ...],
  "weaknesses": ["High prices", ...],
  "opportunities": ["Market expansion", ...],
  "threats": ["Competition", ...],
  "sources": [...]
}
```

#### 2. analyze_dcf
Calculates intrinsic value using DCF methodology.

**Input:**
- `symbol` (string): Stock ticker symbol

**Output:**
```json
{
  "symbol": "AAPL",
  "current_price": 150.00,
  "intrinsic_value": 180.00,
  "growth_rate_used": 0.15,
  "discount_rate_used": 0.10,
  "upside_potential": 20.0,
  "sources": [...]
}
```

#### 3. analyze_guidance
Analyzes past earnings guidance vs consensus.

**Input:**
- `symbol` (string): Stock ticker symbol

**Output:**
```json
{
  "symbol": "AAPL",
  "entries": [
    {
      "date": "2024-01-01",
      "guidance_summary": "Q1 2024: Revenue $10B",
      "consensus_beat": true,
      "source_url": "..."
    }
  ],
  "beat_rate": 75.0,
  "sources": [...]
}
```

#### 4. generate_report
Generates a comprehensive fundamental analysis report.

**Input:**
- `symbol` (string): Stock ticker symbol

**Output:**
```json
{
  "symbol": "AAPL",
  "dcf_analysis": {...},
  "swot_analysis": {...},
  "past_guidance": {...},
  "summary": "## Executive Summary...",
  "sources": [...]
}
```

## Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_key_here

# Cache Configuration
CACHE_TTL_MINUTES=15

# API Configuration
MAX_RETRIES=3
RETRY_DELAY=1.0

# Financial Parameters
RISK_FREE_RATE=0.045      # Risk-free rate for WACC calculation
MARKET_RETURN=0.10         # Expected market return
TERMINAL_GROWTH=0.025      # Terminal growth rate for DCF
TAX_RATE=0.21             # Corporate tax rate

# Model Provider
MODEL_PROVIDER=openai:gpt-4o-mini

# Optional API Keys (for enhanced data)
# ALPHA_VANTAGE_API_KEY=your_key_here
# FINNHUB_API_KEY=your_key_here
```

## Development

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=src --cov-report=term-missing

# Run specific test file
pytest tests/test_models.py -v
```

### Code Quality

```bash
# Run linter
ruff check src/ --fix

# Format code
black src/ tests/

# Type checking
mypy src/
```

### Project Structure Details

- **agents/**: Contains AI agents using Pydantic AI and Autogen
- **models/**: Pydantic models for data validation and structure
- **tools/**: Utility functions for web scraping, financial data, and calculations
- **utils/**: Helper functions and validators
- **tests/**: Comprehensive test suite using pytest

## API Examples

### Python Client Example

```python
import asyncio
from src.agents import generate_full_report

async def analyze_stock():
    # Generate full report for Apple
    report = await generate_full_report("AAPL")
    
    print(f"Symbol: {report.symbol}")
    print(f"Intrinsic Value: ${report.dcf_analysis.intrinsic_value:.2f}")
    print(f"Current Price: ${report.dcf_analysis.current_price:.2f}")
    print(f"Upside: {report.dcf_analysis.upside_potential:.1f}%")
    print(f"\n{report.summary}")

asyncio.run(analyze_stock())
```

### Using with Claude

Once the MCP server is running, Claude can use these tools directly:

```
User: Can you analyze Apple stock for me?

Claude: I'll analyze Apple stock using the available financial analysis tools.

[Uses analyze_swot tool]
[Uses analyze_dcf tool]
[Uses analyze_guidance tool]
[Uses generate_report tool]

Based on my comprehensive analysis of Apple (AAPL):

**Valuation**: The DCF analysis shows an intrinsic value of $180 compared to the current price of $150, suggesting 20% upside potential.

**Company Position**: Apple demonstrates strong fundamentals with key strengths including brand loyalty and innovation capabilities...

[Full analysis report]
```

## Technical Details

### DCF Methodology

The DCF agent uses a 10-year projection model:
- Years 1-5: Full growth rate
- Years 6-10: Half of the growth rate
- Terminal value: Perpetual growth at terminal rate

### WACC Calculation

Weighted Average Cost of Capital is calculated using:
- Cost of Equity: CAPM (Risk-free rate + Beta × Market risk premium)
- Cost of Debt: Interest rate × (1 - Tax rate)
- Weights: Based on market cap and total debt

### Data Sources

- **Financial Data**: Yahoo Finance via yfinance
- **Market Data**: Real-time stock prices and fundamentals
- **News & Analysis**: Web scraping for SWOT and guidance information

## Troubleshooting

### Common Issues

1. **ModuleNotFoundError**: Ensure all dependencies are installed:
   ```bash
   pip install -r requirements.txt
   ```

2. **API Key Errors**: Verify your OpenAI API key is set in `.env`

3. **Rate Limiting**: The tool implements exponential backoff for API calls

4. **No Financial Data**: Some stocks may have limited data available

## Contributing

Contributions are welcome! Please ensure:
- All tests pass (`pytest tests/`)
- Code is formatted (`black src/`)
- No linting errors (`ruff check src/`)
- Coverage remains above 80%

## License

[Your License Here]

## Disclaimer

This tool is for educational and research purposes only. Always perform your own due diligence before making investment decisions. The analysis provided should not be considered as financial advice.