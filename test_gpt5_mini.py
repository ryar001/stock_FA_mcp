import os
from dotenv import load_dotenv
load_dotenv()
from pydantic import BaseModel, Field
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel, OpenAIResponsesModelSettings,WebSearchToolParam


# 1. Define the Pydantic model for structured output.
#    This tells the agent the exact format we expect the final response to be in.
class FinancialSummary(BaseModel):
    """
    A summary of a company's latest quarterly financial results.
    """
    company_name: str = Field(description="The full name of the company.")
    latest_quarter_period: str = Field(description="The quarter and year of the report, e.g., 'Q3 2025'.")
    revenue: str = Field(description="The reported revenue for the latest quarter.")
    net_income: str = Field(description="The reported net income for the latest quarter.")
    summary: str = Field(description="A brief paragraph summarizing the key takeaways from the earnings report.")


# 2. Define the agent with the specified model, output type, and tools.
#    Use OpenAIChatModel and pass the WebSearchToolParam via settings.
model_settings = OpenAIResponsesModelSettings(
    openai_builtin_tools=[WebSearchToolParam(type="web_search_preview")]
)
agent_model = OpenAIChatModel('gpt-5-mini', settings=model_settings)

earnings_agent = Agent(
    model=agent_model, 
    output_type=FinancialSummary,
    system_prompt="You are an expert financial analyst. Your task is to find the latest quarterly earnings report for a given company, extract the key metrics, and provide a concise, structured summary."
)

# 3. Run the agent with a query that requires a web search.
async def main():
    try:
        print("Running agent...")
        # The agent will use its built-in WebSearchTool to find the data.
        result = await earnings_agent.run("Summarize the latest quarterly earnings report for Apple.")
        
        # Access the structured output directly from the result object.
        summary = result.output

        print("\n--- Agent Response (Structured Output) ---")
        print(f"Company: {summary.company_name}")
        print(f"Quarter: {summary.latest_quarter_period}")
        print(f"Revenue: {summary.revenue}")
        print(f"Net Income: {summary.net_income}")
        print(f"\nSummary:")
        print(f"{summary.summary}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
