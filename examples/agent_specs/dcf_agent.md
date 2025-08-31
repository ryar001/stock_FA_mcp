**DCF Agent**

**Inputs to DCF**
- discount rate of risk free, include cash and cash equivilent and debt
- use the revenue growth rate, get from recent guidance(if available) or from average historic growth,
  - make sure the growth rate is reasonable and the company is growing revenue in the past 5 yeas
    - if not ask for user opinions while providing useful information on its growth rate from searched results
  - use constant growth for first 5 years, 
  - then next 5 use half of it, 
  - use termainal growth with inflation rate after 10y

**Available Tools**
- **Web Search Tool**: A tool that performs web searches to find financial data, risk-free rates, company revenue growth, historical financial statements, and market data needed for DCF calculations. The tool accepts search queries and returns relevant results with URLs and summaries.
  - Function: `web_search(query: str) -> dict`
  - Returns: Dictionary containing search results with titles, URLs, and snippets

**DCF calculation**
- the agent will decide all the dcf inputs and use py script to calculate and return the intrinsic value with the inputs given

**Output**
- give a summary of the result in json format, should include:
  - current price
  - intrinsic value
  - growth rate used
  - discount rate used
  - sources links to where all the data came from in a list
  
**Python Code**
- write a python function 'calc_dcf' that takes in all the inputs required for calculating the DCF and returns the output the intrinsic value
- the agent implemented with pydantic ai
- the agent will call the python function 'calc_dcf' to calculate the DCF
