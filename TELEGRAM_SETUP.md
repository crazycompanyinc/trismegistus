# TRISMEGISTUS Telegram Setup

## Step 1: Create a Telegram Bot
1. Open Telegram and search for **@BotFather**
2. Send `/newbot`
3. Give it a name (e.g., "Trismegistus Agent OS")
4. Give it a username (e.g., "trismegistus_os_bot")
5. BotFather will give you a token like: `123456789:ABCdefGHIjklMNOpqrSTUvwxYZ`

## Step 2: Set Environment Variable
```bash
export TELEGRAM_BOT_TOKEN="your_token_here"
```

Or add to ~/.hermes/dotenv:
```
TELEGRAM_BOT_TOKEN=your_token_here
```

## Step 3: Install Dependencies
```bash
pip install python-telegram-bot
```

## Step 4: Start the Gateway
```bash
cd /root/hermes
./start-telegram.sh <YOUR_BOT_TOKEN>
```

Or directly:
```bash
export TELEGRAM_BOT_TOKEN="your_token_here"
python3 -m trismegistus.telegram.gateway
```

## Step 5: Interact
Open Telegram, find your bot, and send:
- /start - Welcome message
- /status - System status
- /agents - List agents
- /create <name> - Create agent
- /radar - Workspace radar
- /demo - Run full demo
- /security - Security status
- /budget - Financial overview

## Bot Commands
All TRISMEGISTUS subsystems are accessible through the bot:
- Agent management (create, start, stop, checkpoint, restore)
- Workspace radar (real-time agent activity)
- Security monitoring (Sentry + Sentinel)
- Financial tracking (Ledger)
- Incident prediction (Oracle)
- Code review (DiffGuard)
- And all 21 subsystems...
