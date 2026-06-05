import time
from collections import defaultdict

from pydantic_ai.messages import ModelMessage


class ChatMemory:
    def __init__(self, ttl_seconds: int = 300):
        self.ttl_seconds = ttl_seconds
        self._storage: dict[str, list[ModelMessage]] = defaultdict(list)
        self._last_access: dict[str, float] = {}

    def get(self, session_id: str) -> list[ModelMessage]:
        self._prune()
        if session_id not in self._storage:
            self._last_access[session_id] = time.time()
            return []
        self._last_access[session_id] = time.time()
        return list(self._storage[session_id])

    def extend(self, session_id: str, messages: list[ModelMessage]):
        self._last_access[session_id] = time.time()
        self._storage[session_id].extend(messages)

    def clear(self, session_id: str):
        self._storage.pop(session_id, None)
        self._last_access.pop(session_id, None)

    def list_sessions(self) -> list[str]:
        self._prune()
        return list(self._storage.keys())

    def _prune(self):
        now = time.time()
        expired = [
            sid
            for sid, last in self._last_access.items()
            if now - last > self.ttl_seconds
        ]
        for sid in expired:
            self._storage.pop(sid, None)
            self._last_access.pop(sid, None)
