from enum import Enum
from typing import TypedDict


class LLMProviders(str,Enum):
    OPENAI = "openai"
    GOOGLE = "google"
    ANTHROPIC = "anthropic"

class GoogleModels(str,Enum):
    NAME = LLMProviders.GOOGLE
    GEMINI_2_DOT_0_FLASH = "gemini-2.0-flash"
    GEMINI_2_DOT_5_FLASH = "gemini-2.5-flash"
    GEMINI_2_DOT_5_PRO = "gemini-2.5-pro"

class AnthropicModels(str,Enum):
    NAME = LLMProviders.ANTHROPIC
    CLAUDE_3_5_SONNET_LATEST = "claude-3-5-sonnet-latest"
    CLAUDE_3_5_SONNET_20241022 = "claude-3-5-sonnet-20241022"

def get_llm_model(provider=LLMProviders.GOOGLE, model: str="gemini-2.5-flash") -> str:
    # Handle string provider input
    if isinstance(provider, str):
        provider_str = provider.lower()
    elif hasattr(provider, 'value'):
        provider_str = provider.value
    else:
        provider_str = str(provider).lower()
    
    if provider_str == "google":
        if model in [m.value for m in GoogleModels]:
            # pydantic_ai uses just the model name for Google models
            return model
        else:
            raise ValueError(f"Invalid Google model: {model}")
    elif provider_str == "anthropic":
        if model in [m.value for m in AnthropicModels]:
            # pydantic_ai may use different format for Anthropic
            return model
        else:
            raise ValueError(f"Invalid Anthropic model: {model}")
    else:
        raise ValueError(f"Invalid provider: {provider_str}")
