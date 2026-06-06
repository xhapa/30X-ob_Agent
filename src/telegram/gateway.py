from dataclasses import dataclass

from aiogram import Bot
from aiogram.types import Update, Message as TgMessage

from src.settings import settings


@dataclass
class WebhookEvent:
    sender: str
    message_id: int
    text: str | None = None
    media_type: str | None = None
    media_id: str | None = None

    @property
    def has_text(self) -> bool:
        return self.text is not None

    @property
    def has_media(self) -> bool:
        return self.media_type is not None


class TelegramGateway:
    def __init__(self, token: str = ""):
        self._token = token or settings.TELEGRAM_BOT_TOKEN
        self._bot = Bot(token=self._token)

    @property
    def bot(self) -> Bot:
        return self._bot

    async def set_webhook(self, url: str, secret_token: str = "") -> bool:
        return await self._bot.set_webhook(url=url, secret_token=secret_token)

    async def delete_webhook(self, drop_pending_updates: bool = False) -> bool:
        return await self._bot.delete_webhook(drop_pending_updates=drop_pending_updates)

    async def send_message(self, to: str, body: str) -> TgMessage:
        return await self._bot.send_message(chat_id=int(to), text=body)

    async def send_photo(self, to: str, file_id: str, caption: str = "") -> TgMessage:
        return await self._bot.send_photo(chat_id=int(to), photo=file_id, caption=caption)

    async def download_file(self, file_id: str) -> bytes:
        file = await self._bot.get_file(file_id)
        return await self._bot.download_file(file.file_path)

    async def close(self) -> None:
        await self._bot.session.close()

    @staticmethod
    def parse_webhook(payload: dict) -> list[WebhookEvent]:
        update = Update.model_validate(payload)
        events: list[WebhookEvent] = []

        if update.message is None:
            return events

        msg = update.message
        sender = str(msg.chat.id)
        msg_id = msg.message_id

        text_body: str | None = None
        media_type: str | None = None
        media_id: str | None = None

        if msg.text:
            text_body = msg.text
        elif msg.photo:
            media_type = "photo"
            media_id = msg.photo[-1].file_id
        elif msg.document:
            media_type = "document"
            media_id = msg.document.file_id
        elif msg.voice:
            media_type = "voice"
            media_id = msg.voice.file_id
        elif msg.video:
            media_type = "video"
            media_id = msg.video.file_id
        elif msg.audio:
            media_type = "audio"
            media_id = msg.audio.file_id
        else:
            return events

        events.append(WebhookEvent(
            sender=sender,
            message_id=msg_id,
            text=text_body,
            media_type=media_type,
            media_id=media_id,
        ))
        return events
