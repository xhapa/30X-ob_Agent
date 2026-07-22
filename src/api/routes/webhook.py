from fastapi import APIRouter, Request, HTTPException

from src.settings import settings

router = APIRouter()


@router.post("/webhook")
async def webhook_post(request: Request):
    secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    expected = settings.TELEGRAM_WEBHOOK_SECRET
    if expected and secret != expected:
        raise HTTPException(status_code=403, detail="Invalid secret token")

    payload = await request.json()
    handler = request.app.state.telegram_handler
    await handler.process_webhook(payload)
    return {"status": "ok"} 
