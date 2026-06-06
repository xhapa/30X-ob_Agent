# 30X AgenticRAG

Telegram bot + CLI that answers questions from a markdown knowledge base using Anthropic Claude.

---

## Prerequisites

Install Docker + Docker Compose:

```bash
# Linux
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# Log out and back in

# macOS / Windows
# Download from https://www.docker.com/products/docker-desktop
```

---

## Two Ways to Run

Both work on any machine (PC, Raspberry Pi, cloud VPS).

### Setup (same for both)

```bash
git clone https://github.com/xhapa/30X_AgenticRAG.git
cd 30X_AgenticRAG

cp .env.example .env
# Edit .env with your real API keys
# nano .env   or   vim .env
```

### Option A — Pull pre-built image (fast, no build)

```bash
docker compose pull
docker compose up -d
```

### Option B — Build from source (when you change code)

```bash
docker compose up -d --build
```

---

## Set Up Telegram Webhook

```bash
NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | python3 -c "import sys,json; print(json.load(sys.stdin)['tunnels'][0]['public_url'])" 2>/dev/null)

if [ -n "$NGROK_URL" ]; then
  echo "Ngrok URL: $NGROK_URL"

  curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
    -H "Content-Type: application/json" \
    -d "{\"url\": \"$NGROK_URL/webhook\", \"secret_token\": \"<YOUR_WEBHOOK_SECRET>\"}"
else
  echo "Ngrok tunnel not ready yet — wait a few seconds and retry"
fi
```

Expected response:

```
{"ok":true,"result":true,"description":"Webhook was set"}
```

---

## Environment Variables

| Variable | Required | Where to get it |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | https://console.anthropic.com/settings/keys |
| `HUGGING_FACE_API_KEY` | Yes | https://huggingface.co/settings/tokens |
| `MISTRALAI_API_KEY` | No | https://console.mistral.ai/api-keys |
| `GROQ_API_KEY` | No | https://console.groq.com/keys |
| `TELEGRAM_BOT_TOKEN` | Yes (Telegram mode) | BotFather → `/mybots` → API Token |
| `TELEGRAM_WEBHOOK_SECRET` | Yes (Telegram mode) | Make up a random string |
| `NGROK_AUTHTOKEN` | Yes | https://dashboard.ngrok.com/get-started/your-authtoken |

---

## CLI Mode (No Telegram Needed)

```bash
docker compose --profile cli up cli
```

Commands inside the REPL:

| Command | What it does |
|---|---|
| Type your question | Ask the AI |
| `/history` | Show conversation history |
| `/clear` | Reset conversation |
| `/exit` | Quit |

---

## Publishing to Docker Hub (Maintainers)

Only needed when you want to update the public image.

### One-time setup

```bash
docker buildx create --name multiarch-builder --use
docker buildx inspect --bootstrap
docker login
```

### Build for both x86 and ARM

```bash
docker buildx build --platform linux/amd64,linux/arm64 \
  -t xhapa/30x-agenticrag:latest --push .
```

After this, anyone can `docker compose pull` on any machine.

---

## Useful Commands

| Command | What it does |
|---|---|
| `docker compose logs -f` | Watch live logs |
| `docker compose down` | Stop all services |
| `docker compose restart` | Restart services |
| `docker compose ps` | Check running containers |
| `docker compose --profile cli up cli` | Start CLI REPL |
| `docker compose --profile cli down` | Stop CLI |

---

## Project Structure

```
30X_AgenticRAG/
├── Dockerfile              # Builds the container (python:3.12-slim + uv)
├── docker-compose.yml      # api, cli, ngrok services
├── pyproject.toml          # Python dependencies
├── .env.example            # Template — copy to .env and fill keys
├── knowledge/              # Markdown files loaded at startup (read-only)
└── src/
    ├── api/main.py         # FastAPI app (webhook endpoint)
    ├── cli/app.py          # Interactive terminal REPL
    ├── agent/handler.py    # AI agent (Claude + RAG tools)
    ├── telegram/           # Telegram bot gateway & webhook parsing
    └── tools/tools.py      # grep, read_file, list_files tools
```
