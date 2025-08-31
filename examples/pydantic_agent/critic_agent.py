# agents/critic_agent.py
from autogen import AssistantAgent
from tools import review_tool
from models import CodeOutput, ReviewOutput

class CriticAutogenAgent(AssistantAgent):
    def __init__(self, name: str, reviewer_name: str):
        super().__init__(name=name)
        self.reviewer_name = reviewer_name

    async def generate_reply(self, messages, sender, config=None):
        last_msg = messages[-1]["content"]
        code_output = CodeOutput.model_validate_json(last_msg)
        review_result: ReviewOutput = await review_tool(code_output, self.reviewer_name)
        return {"content": review_result.model_dump_json(), "role": "assistant"}