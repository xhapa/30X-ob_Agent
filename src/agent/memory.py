from pydantic_ai.messages import ModelMessage


class ChatMemory:
    def __init__(self, ttl_seconds: int = 300):
        pass

    def get(self, session_id: str) -> list[ModelMessage]:
        pass

    def extend(self, session_id: str, messages: list[ModelMessage]):
        pass

    def clear(self, session_id: str):
        pass

    def list_sessions(self) -> list[str]:
        pass

    def _prune(self):
        pass