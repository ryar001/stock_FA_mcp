from pydantic_ai import Agent, WebSearchTool
from dotenv import load_dotenv
import os

load_dotenv()

# Initialize the Gemini agent and pass the WebSearchTool as a builtin tool.
# Use a Gemini model name that supports tool calling, e.g., 'gemini-2.5-flash'.
agent = Agent('google-gla:gemini-2.5-flash', builtin_tools=[WebSearchTool()])

# Run the agent with a query that requires web search.
result = agent.run_sync("What is the latest news on a recent AI breakthrough?")

# The agent will recognize the need to search the web and use the tool automatically.
print(result.output)