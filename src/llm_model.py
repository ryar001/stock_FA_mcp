from enum import Enum


class LLMProviders(str,Enum):
    OPENAI = "openai"
    GOOGLE_GLA = "google-gla"
    ANTHROPIC = "anthropic"

class GoogleModels(str,Enum):
    NAME = LLMProviders.GOOGLE_GLA
    GEMINI_2_DOT_0_FLASH = "gemini-2.0-flash"
    GEMINI_2_DOT_5_FLASH = "gemini-2.5-flash"
    GEMINI_2_DOT_5_PRO = "gemini-2.5-pro"

class AnthropicModels(str,Enum):
    NAME = LLMProviders.ANTHROPIC
    CLAUDE_3_5_SONNET_LATEST = "claude-3-5-sonnet-latest"
    CLAUDE_3_5_SONNET_20241022 = "claude-3-5-sonnet-20241022"

class OpenAIModels(str,Enum):
    NAME = LLMProviders.OPENAI
    GPT_4O_MINI = "gpt-4o-mini"
    GPT_4O = "gpt-4o"
    GPT_4_TURBO = "gpt-4-turbo"
    GPT_3_5_TURBO = "gpt-3.5-turbo"
    GPT_5_MINI = "gpt-5-mini"
    GPT_5 = "gpt-5"
    
WEBSEARCH_MODELS = [GoogleModels.GEMINI_2_DOT_5_FLASH,GoogleModels.GEMINI_2_DOT_5_PRO,OpenAIModels.GPT_5_MINI,OpenAIModels.GPT_5]

def get_llm_model(provider=LLMProviders.GOOGLE_GLA, model: str="gemini-2.5-flash") -> str:
    # Handle string provider input
    if isinstance(provider, str):
        provider_str = provider.lower()
    elif hasattr(provider, 'value'):
        provider_str = provider.value
    else:
        provider_str = str(provider).lower()

    if provider_str ==LLMProviders.GOOGLE_GLA.value:
        # For Google/Gemini models, pydantic_ai expects just the model name
        # e.g., "gemini-2.5-flash" not "gemini:gemini-2.5-flash"
        return f"{LLMProviders.GOOGLE_GLA.value}:{model}"
    elif provider_str == LLMProviders.ANTHROPIC.value:
        # For Anthropic models, pydantic_ai expects format: "anthropic:<model-name>"
        if model in [m.value for m in AnthropicModels]:
            return f"{LLMProviders.ANTHROPIC.value}:{model}"
        else:
            return f"{LLMProviders.ANTHROPIC.value}:{model}"
    elif provider_str == LLMProviders.OPENAI.value:
        # For OpenAI models, pydantic_ai expects format: "openai:<model-name>"
        return f"{LLMProviders.OPENAI.value}:{model}"
    else:
        raise ValueError(f"Invalid provider: {provider_str}")
