# 30Xob — Onboarding Agent for 30X

A conversational AI agent that answers questions about the 30X organization
using only internal documentation. It is the first point of contact for anyone
new to 30X — founders, team members, partners — available through Telegram or
a terminal REPL.

---

## What is 30Xob?

When someone joins 30X, there is no single system that explains how the
organization works. 30Xob fills that gap.

It is an agent that:

- **Answers from documents** — every response is backed by citations from the
  internal markdown knowledge base. No hallucinations, no guesswork.
- **Maintains context** — remembers the conversation within each session so
  follow-up questions feel natural.
- **Knows its limits** — when the documents don't contain the answer, it says
  so clearly rather than fabricating one.
- **Works where you are** — Telegram bot for mobile, CLI REPL for the terminal.

The knowledge base covers 30X's organization, programs, team, and tools —
everything a newcomer needs to get up to speed.

---

## Why AgenticRAG?

Most RAG systems follow the **Semantic RAG** pattern: chunk documents, embed
them into a vector database, and retrieve the top-k most similar chunks for
each query.

30Xob takes a different approach: **AgenticRAG**.

```
Semantic RAG                              AgenticRAG
─────────────                             ──────────

User Query                                User Query
    │                                         │
    ▼                                         ▼
Chunking → Embed → Vector DB              LLM decides what to search
    │                                         │
    ▼                                    ┌────┴────┐
Top-k → Rerank → Include in prompt       ▼         ▼         ▼
    │                                  grep     list_files  read_file
    ▼                                    │         │         │
LLM → Answer                             └────┬────┘         │
                                             ▼               │
                                       Retrieved results ────┘
                                             │
                                             ▼
                                          LLM → Answer (with citations)
```

### Why grep instead of embeddings?

|              | Semantic RAG       | AgenticRAG            |
|--------------|--------------------|-----------------------|
| Best for     | Marketing, FAQs, books | Code, wikis, structured docs |
| Determinism  | Low (embedding drift) | High (exact text match) |
| Token cost   | Lower              | Slightly higher       |
| Latency      | Fast               | Moderate (tool calls) |
| Maintenance  | Vector DB, chunking | Plain text files only |

For 30X's internal documentation — structured markdown files with clear
headings, tables, and terminology — exact pattern matching with `grep` is more
reliable than semantic similarity. The agent searches for what you actually
asked, not what a vector thinks is related.

This pattern was directly inspired by how modern coding agents (Claude Code,
Codex) navigate codebases: **glob** to find files, **grep** to search content,
**read** to get context — then answer with citations.

---

## How It Works

```
                    ┌──────────────────────────────┐
                    │        Knowledge Base         │
                    │   (markdown files, read-only) │
                    └──────────┬───────────────────┘
                               │
                    ┌──────────┴──────────┐
                    │   grep  │  list  │ read │    ← Agent tools
                    └──────────┴──────────┘
                               │
 User ──► Telegram / CLI ──► LLM (Claude) ──► Answer + Citations
                               │
                    ┌──────────┴──────────┐
                    │    Chat Memory       │    ← Session context
                    │  (5-min TTL per user) │
                    └──────────────────────┘
```

**The loop for every query:**

1. User sends a question via Telegram or the CLI REPL.
2. The LLM decides which tool to call — `grep` to find relevant terms,
   `list_files` to discover what documents exist, or `read_file` to fetch
   surrounding context.
3. The tool runs against the `knowledge/` directory and returns results.
4. The LLM may call more tools if needed, then produces a final answer with
   exact citations (file path + quoted line).
5. The conversation is stored in ChatMemory so follow-up questions build on
   previous context. Sessions auto-expire after 5 minutes of inactivity.

### Stack

| Component        | Technology                           |
|------------------|--------------------------------------|
| LLM              | Anthropic Claude (Haiku 4.5)         |
| Agent framework  | PydanticAI                           |
| Search tools     | ripgrep (`rg`), Python `glob`, file I/O |
| API server       | FastAPI + Uvicorn                    |
| Telegram gateway | aiogram                              |
| CLI              | Python `input()` REPL                |
| Packaging        | Docker, `uv`                         |

---

## Quick Start

### Prerequisites

Docker and Docker Compose. Nothing else.

```bash
# Linux
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# Log out and back in

# macOS / Windows
# Download from https://www.docker.com/products/docker-desktop
```

### Setup

```bash
git clone https://github.com/xhapa/30X_AgenticRAG.git
cd 30X_AgenticRAG

cp .env.example .env
# Edit .env with your real API keys
```

Open `.env` and fill in at minimum:
- `ANTHROPIC_API_KEY` — from https://console.anthropic.com/settings/keys
- `HUGGING_FACE_API_KEY` — from https://huggingface.co/settings/tokens (used by PydanticAI for tool-calling routing)

### Run

```bash
# Option A — Pull the pre-built image (fast, no build)
docker compose pull
docker compose up -d

# Option B — Build from source (when you change code)
docker compose up -d --build
```

### First Interaction

Start the CLI REPL and ask a question:

```bash
docker compose --profile cli up cli
```

```
30X Agent — CLI REPL
Session: a1b2c3d4
Commands: /history, /clear, /exit

> What is 30X and who founded it?

30X is a business school for founders, CEOs, and senior executives of
Spanish-speaking companies. It was founded by Andrés Bilbao (co-founder
of Rappi), Daniel Bilbao (co-founder of Truora), and Dylan Rosemberg.

Referencias:
  1. 01_30X_Organizacion.md: "30X es una escuela de negocios ejecutiva..."
  2. 01_30X_Organizacion.md: "Fue fundada por Andrés Bilbao..."
```

---

## Interfaces

### CLI REPL

No Telegram needed. Run directly in the terminal:

```bash
docker compose --profile cli up cli
```

| Command    | What it does             |
|------------|--------------------------|
| `/history` | Show conversation so far |
| `/clear`   | Reset the session        |
| `/exit`    | Quit                     |

### Telegram Bot

The bot receives messages through a Telegram webhook. You need a public HTTPS
URL — ngrok handles this.

**One-time setup:**

1. Get a bot token from [@BotFather](https://t.me/BotFather) (`/mybots` → API Token).
2. Put it in `.env` as `TELEGRAM_BOT_TOKEN`.
3. Set `TELEGRAM_WEBHOOK_SECRET` to a random string.
4. Get an ngrok auth token from https://dashboard.ngrok.com and put it in `.env`.

**Start the stack:**

```bash
docker compose up -d
```

**Register the webhook** (wait a few seconds for ngrok to be ready):

```bash
NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | \
  python3 -c "import sys,json; print(json.load(sys.stdin)['tunnels'][0]['public_url'])")

if [ -n "$NGROK_URL" ]; then
  echo "Ngrok URL: $NGROK_URL"

  curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
    -H "Content-Type: application/json" \
    -d "{\"url\": \"$NGROK_URL/webhook\", \"secret_token\": \"<YOUR_WEBHOOK_SECRET>\"}"
fi
```

Expected response: `{"ok":true,"result":true,"description":"Webhook was set"}`

Now send a message to your bot on Telegram.

---

## Configuration Reference

### Environment Variables

| Variable                 | Required | Description                                      |
|--------------------------|----------|--------------------------------------------------|
| `ANTHROPIC_API_KEY`      | Yes      | API key from https://console.anthropic.com       |
| `HUGGING_FACE_API_KEY`   | Yes      | API key from https://huggingface.co/settings/tokens |
| `MISTRALAI_API_KEY`      | No       | API key from https://console.mistral.ai          |
| `GROQ_API_KEY`           | No       | API key from https://console.groq.com            |
| `TELEGRAM_BOT_TOKEN`     | Yes*     | Bot token from @BotFather                        |
| `TELEGRAM_WEBHOOK_SECRET`| Yes*     | Random string for webhook validation             |
| `NGROK_AUTHTOKEN`        | Yes*     | Auth token from https://dashboard.ngrok.com      |

*Required only for Telegram bot mode. Not needed for CLI-only usage.

### Docker Compose Services

| Service | Purpose                                    | Profile    |
|---------|--------------------------------------------|------------|
| `api`   | FastAPI server + Telegram webhook endpoint | default    |
| `cli`   | Interactive terminal REPL                  | `cli`      |
| `ngrok` | Public HTTPS tunnel for Telegram webhook   | default    |

### Useful Commands

| Command                                    | What it does           |
|--------------------------------------------|------------------------|
| `docker compose logs -f`                   | Watch live logs        |
| `docker compose down`                      | Stop all services      |
| `docker compose restart`                   | Restart services       |
| `docker compose ps`                        | Check running containers |
| `docker compose --profile cli up cli`      | Start CLI REPL         |
| `docker compose --profile cli down`        | Stop CLI               |

---

## Project Structure

```
30X_AgenticRAG/
├── Dockerfile                  # python:3.12-slim + uv + ripgrep
├── docker-compose.yml          # api, cli, ngrok services
├── pyproject.toml              # Python dependencies (uv)
├── .env.example                # Template for environment variables
├── knowledge/                  # Markdown knowledge base (read-only)
│   ├── 01_30X_Organizacion.md
│   ├── 02_30X_Programas_Operacion.md
│   └── 03_30X_Equipo_Herramientas.md
├── docs/                       # Source PDF documents
├── utils/                      # PDF-to-Markdown conversion tools
└── src/
    ├── agent/
    │   ├── handler.py          # AI agent: Claude + tools + citations
    │   └── memory.py           # In-memory session store with TTL
    ├── api/
    │   ├── main.py             # FastAPI app with lifespan
    │   └── routes/webhook.py   # POST /webhook with secret validation
    ├── cli/
    │   └── app.py              # Interactive terminal REPL
    ├── telegram/
    │   ├── gateway.py          # aiogram Bot wrapper
    │   └── handler.py          # Webhook parsing and response formatting
    ├── tools/
    │   └── tools.py            # grep (ripgrep), list_files, read_file
    ├── models/
    │   └── response_models.py  # SearchAnswer + Citation Pydantic models
    ├── helpers/
    │   └── helpers.py          # Path safety, ripgrep install hints
    └── settings.py             # Pydantic Settings from .env
```

---

## Publishing (Maintainers)

Update the public Docker image when releasing changes.

### One-time setup

```bash
docker buildx create --name multiarch-builder --use
docker buildx inspect --bootstrap
docker login
```

### Build and push multi-arch image

```bash
docker buildx build --platform linux/amd64,linux/arm64 \
  -t xhapa/30x-agenticrag:latest --push .
```

After this, anyone can `docker compose pull` on any machine (x86 or ARM).
