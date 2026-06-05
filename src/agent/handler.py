from pydantic_ai import Agent, UsageLimits
from pydantic_ai.models.anthropic import AnthropicModel
from pydantic_ai.providers.anthropic import AnthropicProvider
from pydantic_ai.messages import ToolCallPart

from src.settings import settings
from src.models.response_models import SearchAnswer
from src.tools.tools import list_files, grep, read_file, AGENT_REQUEST_LIMIT
from src.agent.memory import ChatMemory


class AgentHandler:
    def __init__(self, chat_memory: ChatMemory | None = None):
        model = AnthropicModel(
            settings.MAIN_LLM_NAME,
            provider=AnthropicProvider(api_key=settings.ANTHROPIC_API_KEY),
        )

        self.agent = Agent(
            model,
            tools=[list_files, grep, read_file],
            output_type=SearchAnswer,
            instructions=(
                "Answer questions using the markdown notes available through your tools. "
                "Use grep to search for relevant terms, then read_file to get context. "
                "Always include citations with exact file paths and line quotes. "
                "If no matches are found, say so clearly rather than guessing."
            ),
        )

        self.memory = chat_memory or ChatMemory()

    async def run_async(self, query: str, session_id: str) -> SearchAnswer:
        history = self.memory.get(session_id)

        result = await self.agent.run(
            query,
            message_history=history,
            usage_limits=UsageLimits(request_limit=AGENT_REQUEST_LIMIT),
        )

        self.memory.extend(session_id, result.new_messages())

        return result.output

    async def run_verbose(self, query: str, session_id: str) -> SearchAnswer:
        history = self.memory.get(session_id)

        result = await self.agent.run(
            query,
            message_history=history,
            usage_limits=UsageLimits(request_limit=AGENT_REQUEST_LIMIT),
        )

        for msg in result.all_messages():
            for part in msg.parts:
                if isinstance(part, ToolCallPart):
                    print(f"  [{part.tool_name}] {part.args_as_dict}")

        self.memory.extend(session_id, result.new_messages())

        return result.output
