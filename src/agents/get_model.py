import os
from typing import Any, Optional
from dotenv import load_dotenv
from pydantic_ai.models.openai import OpenAIChatModel, OpenAIResponsesModelSettings, WebSearchToolParam
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.providers.google import GoogleProvider
from src.llm_model import LLMProviders

load_dotenv()


def get_chat_model(provider: str, model_name: str, enable_web_search: bool = True) -> Any:
    """
    Get a chat model based on the provider and model name.
    
    Args:
        provider: The model provider (e.g., 'openai', 'gemini')
        model_name: The specific model name (e.g., 'gpt-4', 'gpt-5-mini', 'gemini-1.5-pro')
        enable_web_search: Whether to enable web search capabilities for supported models
        
    Returns:
        A configured chat model instance
        
    Raises:
        ValueError: If the provider is not supported
    """
    provider = LLMProviders(provider)

    if provider == LLMProviders.OPENAI:
        if enable_web_search:
            model_settings = OpenAIResponsesModelSettings(
                openai_builtin_tools=[WebSearchToolParam(type="web_search_preview")]
            )
            return OpenAIChatModel(model_name, settings=model_settings)
        else:
            return OpenAIChatModel(model_name)
    
    elif provider == LLMProviders.GOOGLE_GLA:
        google_api_key = os.getenv("GOOGLE_API_KEY")
        if not google_api_key:
            raise ValueError("GOOGLE_API_KEY environment variable is not set. Get one from Google AI Studio.")
        
        google_provider = GoogleProvider(api_key=google_api_key)
        return GoogleModel(model_name, provider=google_provider)
    
    else:
        raise ValueError(f"Unsupported provider: {provider}. Supported providers are: 'openai', 'gemini'")