from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.agent.handler import AgentHandler
from src.telegram.gateway import TelegramGateway
from src.telegram.handler import TelegramHandler
from src.api.routes.webhook import router as webhook_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    agent = AgentHandler()
    gateway = TelegramGateway()
    handler = TelegramHandler(gateway, agent)

    app.state.agent = agent
    app.state.telegram_handler = handler
    app.state.telegram_gateway = gateway

    yield

    await gateway.close()


app = FastAPI(lifespan=lifespan)
app.include_router(webhook_router)


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.api.main:app", host="0.0.0.0", port=8000, reload=True)
