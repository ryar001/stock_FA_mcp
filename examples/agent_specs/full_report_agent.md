**Full Report Agent**

**Inputs and Outputs for Full Report**
- Takes a company ticker/name as input.
- Orchestrates the DCF, SWOT, and Past Guidance agents to gather data and write a comprehensive report in a professional format expected of a human analyst.
- Outputs a comprehensive JSON object that includes all the analysis and the report:
  - dcf_analysis: {dcf_agent output}
  - swot_analysis: {swot_agent output}
  - past_guidance: {past_guidance_agent output}
  - summary: [Summary of the report]
  - sources: [List of URLs for data sources with proper labelling]

**Available Tools**
- **Web Search Tool**: A tool that performs web searches to gather current information about companies, financial data, news, and market analysis. The tool accepts search queries and returns relevant results with URLs and summaries.
  - Function: `web_search(query: str) -> dict`
  - Returns: Dictionary containing search results with titles, URLs, and snippets

**Python Code**
- A Python function `generate_full_report` that takes a company ticker/name and returns the consolidated JSON report.
