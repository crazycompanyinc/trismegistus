#!/bin/bash
# TRISMEGISTUS Telegram Gateway Startup Script
# Usage: ./start-telegram.sh <BOT_TOKEN>

set -e

cd /root/hermes

if [ -z "$1" ]; then
    echo "Usage: ./start-telegram.sh <BOT_TOKEN>"
    echo ""
    echo "Get a bot token from @BotFather on Telegram:"
    echo "  1. Open Telegram, search @BotFather"
    echo "  2. Send /newbot"
    echo "  3. Follow the instructions"
    echo "  4. Copy the token and run:"
    echo "     ./start-telegram.sh <your_token>"
    exit 1
fi

export TELEGRAM_BOT_TOKEN="$1"

echo "🤖 Starting TRISMEGISTUS Telegram Gateway..."
echo "   Token: ${TELEGRAM_BOT_TOKEN:0:10}..."
echo ""

python3 -c "
import asyncio
from trismegistus.telegram.gateway import main
asyncio.run(main())
"
