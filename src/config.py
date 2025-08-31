"""
Configuration module for Stock Analysis MCP Server
"""
import os
from pathlib import Path
from typing import Optional
import logging

from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from src.llm_model import *

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # AI Model Configuration
    openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY", None)
    google_api_key: Optional[str] = os.getenv("GOOGLE_API_KEY", None)
    anthropic_api_key: Optional[str] = os.getenv("ANTHROPIC_API_KEY", None)
    provider: str = os.getenv("PROVIDER", LLMProviders.GOOGLE_GLA.value)
    model_name:str = os.getenv("MODEL_NAME", "gemini-2.5-flash")
    # Check if MODEL_PROVIDER is explicitly set in env, otherwise calculate it
    model_provider:str = os.getenv("MODEL_PROVIDER") or get_llm_model(provider=provider, model=model_name)
    # Cache Configuration
    cache_ttl_minutes: int = int(os.getenv("CACHE_TTL_MINUTES", "15"))

    # API Configuration
    max_retries: int = int(os.getenv("MAX_RETRIES", "3"))
    retry_delay: float = float(os.getenv("RETRY_DELAY", "1.0"))

    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # Financial Parameters
    risk_free_rate: float = float(os.getenv("RISK_FREE_RATE", "0.045"))
    market_return: float = float(os.getenv("MARKET_RETURN", "0.10"))
    terminal_growth: float = float(os.getenv("TERMINAL_GROWTH", "0.025"))
    tax_rate: float = float(os.getenv("TAX_RATE", "0.21"))

    # Optional API Keys
    alpha_vantage_api_key: Optional[str] = os.getenv("ALPHA_VANTAGE_API_KEY", None)
    finnhub_api_key: Optional[str] = os.getenv("FINNHUB_API_KEY", None)
    search_api_key: Optional[str] = os.getenv("SEARCH_API_KEY", None)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Create global settings instance
settings = Settings()

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def validate_api_keys() -> bool:
    """Validate that required API keys are present"""
    # Check which provider is being used
    provider = settings.provider
    
    if provider == LLMProviders.OPENAI and not settings.openai_api_key:
        print("WARNING: OPENAI_API_KEY not found in environment variables")
        print("Please set OPENAI_API_KEY in your .env file")
        return False
    elif provider == LLMProviders.GOOGLE and not settings.google_api_key:
        print("WARNING: GOOGLE_API_KEY not found in environment variables")
        print("Please set GOOGLE_API_KEY in your .env file for Gemini models")
        return False
    elif provider == LLMProviders.ANTHROPIC and not settings.anthropic_api_key:
        print("WARNING: ANTHROPIC_API_KEY not found in environment variables")
        print("Please set ANTHROPIC_API_KEY in your .env file for Claude models")
        return False
    
    print(f"✓ Using {provider.upper()} model: {settings.model_provider}")
    return True