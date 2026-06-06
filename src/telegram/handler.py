import logging

from src.agent.handler import AgentHandler
from src.telegram.gateway import TelegramGateway, WebhookEvent

logger = logging.getLogger(__name__)


class TelegramHandler:
    def __init__(self, gateway: TelegramGateway, agent: AgentHandler):
        self.gateway = gateway
        self.agent = agent

    async def process_webhook(self, payload: dict) -> None:
        events = self.gateway.parse_webhook(payload)

        for event in events:
            if event.has_text:
                await self._handle_text(event)
            elif event.has_media:
                await self._handle_media(event)

    async def _handle_text(self, event: WebhookEvent) -> None:
        try:
            answer = await self.agent.run_async(event.text, event.sender)
            response = self._format_response(answer)
            await self.gateway.send_message(event.sender, response)
        except Exception as e:
            logger.error("Agent error for sender %s: %s", event.sender, str(e))
            await self.gateway.send_message(
                event.sender,
                "Lo siento, ocurrió un error. Intenta de nuevo."
            )

    async def _handle_media(self, event: WebhookEvent) -> None:
        await self.gateway.send_message(
            event.sender,
            "Lo siento, solo puedo procesar texto por ahora."
        )

    @staticmethod
    def _format_response(answer) -> str:
        parts = [answer.answer]

        if answer.citations:
            parts.append("\nReferencias:")
            for i, c in enumerate(answer.citations, 1):
                parts.append(f"  {i}. {c.file}: {c.quote}")

        return "\n".join(parts)
