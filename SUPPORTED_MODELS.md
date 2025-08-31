# Supported AI Models

The Stock Analysis MCP Server supports multiple AI model providers through `pydantic_ai`. Here's how to configure different models:

## Configuration

Set the model provider in your `.env` file:

```env
# Choose your model provider
MODEL_PROVIDER=<provider>:<model>

# Add the corresponding API key
<PROVIDER>_API_KEY=your_api_key_here
```

## Supported Providers

### 1. OpenAI (GPT Models)

```env
OPENAI_API_KEY=your_openai_api_key
MODEL_PROVIDER=openai:gpt-4o-mini  # Fast and cost-effective
# or
MODEL_PROVIDER=openai:gpt-4o       # Most capable
MODEL_PROVIDER=openai:gpt-4-turbo  # Balanced performance
MODEL_PROVIDER=openai:gpt-3.5-turbo # Legacy, fastest
```

### 2. Google Gemini

```env
GOOGLE_API_KEY=your_google_api_key
MODEL_PROVIDER=google:gemini-1.5-flash  # Fast, cost-effective
# or
MODEL_PROVIDER=google:gemini-1.5-pro    # Most capable
MODEL_PROVIDER=google:gemini-1.0-pro    # Previous generation
```

### 3. Anthropic Claude

```env
ANTHROPIC_API_KEY=your_anthropic_api_key
MODEL_PROVIDER=anthropic:claude-3-5-sonnet-latest  # Most capable
# or
MODEL_PROVIDER=anthropic:claude-3-opus    # Powerful
MODEL_PROVIDER=anthropic:claude-3-sonnet  # Balanced
MODEL_PROVIDER=anthropic:claude-3-haiku   # Fast and cheap
```

### 4. Groq (Fast Inference)

```env
GROQ_API_KEY=your_groq_api_key
MODEL_PROVIDER=groq:llama-3.1-70b-versatile  # Open source, powerful
# or
MODEL_PROVIDER=groq:mixtral-8x7b-32768       # MoE model
MODEL_PROVIDER=groq:gemma2-9b-it             # Google's open model
```

### 5. Mistral AI

```env
MISTRAL_API_KEY=your_mistral_api_key
MODEL_PROVIDER=mistral:mistral-large-latest   # Most capable
# or
MODEL_PROVIDER=mistral:mistral-medium         # Balanced
MODEL_PROVIDER=mistral:mistral-small          # Fast
MODEL_PROVIDER=mistral:codestral-latest       # Code-focused
```

## Model Selection Guide

### For Best Quality Analysis
- `openai:gpt-4o` - Best overall quality
- `anthropic:claude-3-5-sonnet-latest` - Excellent reasoning
- `google:gemini-1.5-pro` - Strong with large context
- `mistral:mistral-large-latest` - Good European alternative

### For Cost-Effectiveness
- `openai:gpt-4o-mini` - Best quality/cost ratio
- `google:gemini-1.5-flash` - Very fast and cheap
- `anthropic:claude-3-haiku` - Extremely fast
- `groq:gemma2-9b-it` - Free tier available

### For Speed
- `groq:*` models - Fastest inference (using specialized hardware)
- `google:gemini-1.5-flash` - Very fast
- `anthropic:claude-3-haiku` - Optimized for speed

## Example Configurations

### Example 1: Using Gemini Flash (Fast & Cheap)
```env
GOOGLE_API_KEY=AIzaSyD-abc123def456ghi789
MODEL_PROVIDER=google:gemini-1.5-flash
```

### Example 2: Using Claude for Better Reasoning
```env
ANTHROPIC_API_KEY=sk-ant-api03-abc123def456
MODEL_PROVIDER=anthropic:claude-3-5-sonnet-latest
```

### Example 3: Using Groq for Ultra-Fast Response
```env
GROQ_API_KEY=gsk_abc123def456
MODEL_PROVIDER=groq:llama-3.1-70b-versatile
```

## Testing Your Configuration

After updating your `.env` file, test the configuration:

```bash
python -c "from src.config import validate_api_keys; validate_api_keys()"
```

You should see:
```
✓ Using GOOGLE model: google:gemini-1.5-flash
```

## Notes

1. **API Keys**: Get API keys from the respective providers:
   - OpenAI: https://platform.openai.com/api-keys
   - Google: https://makersuite.google.com/app/apikey
   - Anthropic: https://console.anthropic.com/
   - Groq: https://console.groq.com/keys
   - Mistral: https://console.mistral.ai/

2. **Costs**: Different models have different pricing. Check provider documentation for current rates.

3. **Rate Limits**: Each provider has different rate limits. The server implements retry logic with exponential backoff.

4. **Model Capabilities**: Some models may perform better at specific tasks:
   - Financial calculations: GPT-4, Claude 3.5
   - Web search synthesis: Gemini 1.5 Pro
   - Fast screening: Gemini Flash, Claude Haiku

5. **Fallback**: If a model fails, you can quickly switch by updating `MODEL_PROVIDER` in `.env` and restarting the server.