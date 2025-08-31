**Past Guidance Agent**

**Inputs and Outputs for Past Guidance**
- Takes a company ticker/name as input.
- Searches for past financial guidance issued by the company.
- Outputs a JSON object with the findings, including:
  - date: [Date of the guidance]
  - guidance_summary: [Summary of the guidance]
  - source_url: [Link to the guidance source]

**Python Code**
- A Python function `get_past_guidance` that takes a company ticker/name and returns the JSON output.
