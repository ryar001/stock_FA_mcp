# tools.py
from pydantic_ai import Agent
from models import CodeRequest, CodeOutput, ReviewOutput
from pydantic import ValidationError
from llm_model import get_llm_model,LLMProviders,GoogleModels

# Coder Agent Tool
coder_agent_tool = Agent(
    model=get_llm_model(provider=LLMProviders.GOOGLE, model=GoogleModels.GEMINI_2_DOT_5_FLASH.value),
    system_prompt="You are a coding assistant. Return JSON with filename and code.",
    output_type=CodeOutput
)

# Reviewer Agent Tool
reviewer_agent_tool = Agent(
    model=get_llm_model(provider=LLMProviders.GOOGLE, model=GoogleModels.GEMINI_2_DOT_5_FLASH.value),
    system_prompt="You are a code reviewer. Return JSON with reviewer and comments.",
    output_type=ReviewOutput
)

# Async wrappers
async def code_tool(request: CodeRequest) -> CodeOutput:
    try:
        return await coder_agent_tool.run(request).output
    except ValidationError as e:
        print("Coder validation error:", e)
        return CodeOutput(filename="error.py", code="# Invalid output")

async def review_tool(code, reviewer_name: str) -> ReviewOutput:
    try:
        task_description = f"{code.filename}:\n{code.code}"
        return await reviewer_agent_tool.run({"task": task_description, "reviewer": reviewer_name}).output
    except ValidationError as e:
        print(f"Reviewer {reviewer_name} validation error:", e)
        return ReviewOutput(reviewer=reviewer_name, comments="Invalid review output")
    