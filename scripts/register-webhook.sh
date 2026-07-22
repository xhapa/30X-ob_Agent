#!/usr/bin/env bash
set -euo pipefail

# Register the Telegram webhook with the public API URL.
# Telegram requires HTTPS, so PUBLIC_API_URL must start with https://.

if [ -f .env ]; then
  set -a
  # shellcheck source=/dev/null
  source .env
  set +a
fi

API_URL="${PUBLIC_API_URL:-}"
TOKEN="${TELEGRAM_BOT_TOKEN:-}"
SECRET="${TELEGRAM_WEBHOOK_SECRET:-}"

if [ -z "$API_URL" ]; then
  echo "Error: PUBLIC_API_URL is not set in .env" >&2
  exit 1
fi

if [ -z "$TOKEN" ]; then
  echo "Error: TELEGRAM_BOT_TOKEN is not set in .env" >&2
  exit 1
fi

WEBHOOK_URL="${API_URL%/}/webhook"

echo "Registering Telegram webhook: $WEBHOOK_URL"

curl -s -X POST "https://api.telegram.org/bot${TOKEN}/setWebhook" \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"${WEBHOOK_URL}\",\"secret_token\":\"${SECRET}\"}"

echo
