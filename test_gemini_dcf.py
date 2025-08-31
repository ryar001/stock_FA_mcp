import asyncio
import os
from dotenv import load_dotenv

from pydantic import BaseModel, Field
from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModel, GoogleModelSettings
from pydantic_ai.providers.google import GoogleProvider
from google.api_core.exceptions import GoogleAPIError

# Load environment variables from a .env file, including GOOGLE_API_KEY
load_dotenv()

# 1. Define the Pydantic model for structured output.
class FinancialSummary(BaseModel):
    """
    A summary of a company's latest quarterly financial results.
    """
    company_name: str = Field(description="The full name of the company.")
    latest_quarter_period: str = Field(description="The quarter and year of the report, e.g., 'Q3 2025'.")
    revenue: str = Field(description="The reported revenue for the latest quarter.")
    net_income: str = Field(description="The reported net income for the latest quarter.")
    summary: str = Field(description="A brief paragraph summarizing the key takeaways from the earnings report.")


# 2. Define the agent with the specified model and output type.
# For Google models, you create a GoogleProvider and pass it to the model.
async def main():
    try:
        # Check for the API key before running the agent
        if not os.getenv("GOOGLE_API_KEY"):
            print("Error: GOOGLE_API_KEY environment variable is not set. Get one from Google AI Studio.")
            return

        # Initialize the Google provider with the API key
        google_provider = GoogleProvider(api_key=os.getenv("GOOGLE_API_KEY"))
        
        # Configure Gemini 2.5 Flash. This model inherently supports grounding with Google Search.
        # The `pydantic-ai` framework leverages this capability.
        agent_model = GoogleModel('gemini-2.5-flash', provider=google_provider)

        earnings_agent = Agent(
            model=agent_model, 
            output_type=FinancialSummary,
            system_prompt="You are an expert financial analyst. Your task is to find the latest quarterly earnings report for a given company, extract the key metrics, and provide a concise, structured summary."
        )

        print("Running Gemini 2.5 Flash agent with Google Search grounding...")
        # The agent will use its built-in search capabilities to find the data.
        # Use Google's parent company, Alphabet (GOOGL), for a reliable test.
        result = await earnings_agent.run("Summarize the latest quarterly earnings report for Alphabet (GOOGL).")
        breakpoint()
        # Access the structured output directly from the result object.
        summary = result.output

        print("\n--- Agent Response (Structured Output) ---")
        print(f"Company: {summary.company_name}")
        print(f"Quarter: {summary.latest_quarter_period}")
        print(f"Revenue: {summary.revenue}")
        print(f"Net Income: {summary.net_income}")
        print(f"\nSummary:")
        print(f"{summary.summary}")

    except GoogleAPIError as e:
        print(f"A Google API error occurred: {e}. Check your API key and model access.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    asyncio.run(main())

