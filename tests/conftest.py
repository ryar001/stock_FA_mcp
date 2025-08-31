"""
Test configuration and fixtures
"""
import sys
from unittest.mock import MagicMock

# Mock pydantic_ai if not installed
try:
    import pydantic_ai
except ImportError:
    sys.modules['pydantic_ai'] = MagicMock()
    
# Mock autogen if not installed
try:
    import autogen_agentchat
except ImportError:
    sys.modules['autogen_agentchat'] = MagicMock()
    sys.modules['autogen_agentchat.agents'] = MagicMock()
    sys.modules['autogen_core'] = MagicMock()
    sys.modules['autogen_core.models'] = MagicMock()
    
# Mock fastmcp if not installed
try:
    import fastmcp
except ImportError:
    sys.modules['fastmcp'] = MagicMock()