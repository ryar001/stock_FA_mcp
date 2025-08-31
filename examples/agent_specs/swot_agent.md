**SWOT Agent**

**Inputs and Outputs for SWOT Analysis**
- Takes a company ticker/name as input.
- Scours the web for the company's Strengths, Weaknesses, Opportunities, and Threats.
- Outputs a JSON object summarizing the analysis, including:
  - strengths: [List of strengths]
  - weaknesses: [List of weaknesses]
  - opportunities: [List of opportunities]
  - threats: [List of threats]
  - sources: [List of URLs for data sources]

**Available Tools**
- **Web Search Tool**: A tool that performs web searches to gather information about company SWOT analysis, competitive advantages, market challenges, and strategic opportunities. The tool accepts search queries and returns relevant results with URLs and summaries.
  - Function: `web_search(query: str) -> dict`
  - Returns: Dictionary containing search results with titles, URLs, and snippets

**Python Code**
- A Python function `perform_swot_analysis` that accepts a company ticker/name and returns the JSON output.
