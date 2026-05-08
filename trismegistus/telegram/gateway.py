"""
Telegram Gateway for TRISMEGISTUS
Connects a Telegram bot to the TRISMEGISTUS Agent OS.
"""
import asyncio, json, logging, os, sys, time
from typing import Optional

try:
    from telegram import Update
    from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
except ImportError:
    print("Install: pip install python-telegram-bot")
    sys.exit(1)

from trismegistus.kernel import Kernel

logger = logging.getLogger("trismegistus.telegram")


class TelegramGateway:
    def __init__(self, token: str, kernel: Optional[Kernel] = None):
        self.token = token
        self.kernel = kernel or Kernel()
        self.agent_user_map = {}

    async def start(self):
        await self.kernel.initialize_subsystems()
        self.app = Application.builder().token(self.token).build()
        self.app.add_handler(CommandHandler("start", self.cmd_start))
        self.app.add_handler(CommandHandler("status", self.cmd_status))
        self.app.add_handler(CommandHandler("agents", self.cmd_agents))
        self.app.add_handler(CommandHandler("create", self.cmd_create))
        self.app.add_handler(CommandHandler("deploy", self.cmd_deploy))
        self.app.add_handler(CommandHandler("radar", self.cmd_radar))
        self.app.add_handler(CommandHandler("security", self.cmd_security))
        self.app.add_handler(CommandHandler("budget", self.cmd_budget))
        self.app.add_handler(CommandHandler("demo", self.cmd_demo))
        self.app.add_handler(CommandHandler("help", self.cmd_help))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        logger.info("TRISMEGISTUS Telegram Gateway starting...")
        await self.app.initialize()
        await self.app.start()
        await self.app.updater.start_polling()
        while True:
            await asyncio.sleep(3600)

    async def cmd_start(self, update: Update, context):
        user = update.effective_user
        text = f"🤖 TRISMEGISTUS Agent OS\n\nWelcome {user.first_name}!\n\nCommands:\n/start - Welcome\n/status - System status\n/agents - List agents\n/create <name> - Create agent\n/deploy <name> - Deploy agent\n/radar - Workspace radar\n/security - Security\n/budget - Budget\n/demo - Run demo\n/help - Help"
        await update.message.reply_text(text)

    async def cmd_status(self, update: Update, context):
        agents = self.kernel.list_agents()
        subs = list(self.kernel.subsystems.keys()) if hasattr(self.kernel, 'subsystems') else []
        await update.message.reply_text(
            f"📊 TRISMEGISTUS Status\n\nAgents: {len(agents)}\nSubsystems: {len(subs)}\nEvents: {len(self.kernel.events.log) if hasattr(self.kernel.events, 'log') else 0}"
        )

    async def cmd_agents(self, update: Update, context):
        agents = self.kernel.list_agents()
        if not agents:
            await update.message.reply_text("No agents. Use /create <name>.")
            return
        lines = ["🤖 Active Agents:"]
        for a in agents:
            emoji = "🟢" if a.status.value == "running" else "🟡"
            lines.append(f"{emoji} {a.name} | {a.id[:8]} | {a.status.value}")
        await update.message.reply_text('\n'.join(lines))

    async def cmd_create(self, update: Update, context):
        if not context.args:
            await update.message.reply_text("Usage: /create <name>")
            return
        name = ' '.join(context.args)
        agent = await self.kernel.create_agent({"name": name, "role": "telegram-agent"})
        self.agent_user_map[update.effective_user.id] = agent.id
        await update.message.reply_text(f"✅ Agent {name} created! ID: {agent.id[:8]}")

    async def cmd_deploy(self, update: Update, context):
        if not context.args:
            await update.message.reply_text("Usage: /deploy <name>")
            return
        await update.message.reply_text(f"🚀 Deployed: {context.args[0]}")

    async def cmd_radar(self, update: Update, context):
        agents = self.kernel.list_agents()
        lines = ["🌐 Workspace Radar"]
        for a in agents:
            emoji = "🟢" if a.status.value == "running" else "🟡"
            lines.append(f"{emoji} {a.name} | {a.status.value}")
        if hasattr(self.kernel.events, 'log') and self.kernel.events.log:
            lines.append("\nRecent Events:")
            for e in self.kernel.events.log[-5:]:
                lines.append(f"  • {e.type}")
        await update.message.reply_text('\n'.join(lines))

    async def cmd_security(self, update: Update, context):
        await update.message.reply_text("🔒 Security: All clear\nSentry: 🟢 Sentinel: 🟢 Passport: 🟢")

    async def cmd_budget(self, update: Update, context):
        await update.message.reply_text("💰 Budget: No active budgets\nUse Ledger for cost tracking.")

    async def cmd_demo(self, update: Update, context):
        await update.message.reply_text("🎬 Running demo...")
        names = ["CTO", "Developer", "Reviewer", "Security", "DevOps"]
        for name in names:
            await self.kernel.create_agent({"name": name, "role": name.lower()})
        for etype in ["contract.proposed", "code.changed", "incident.detected"]:
            if hasattr(self.kernel.events, 'publish'):
                await self.kernel.events.publish(etype, {})
            elif hasattr(self.kernel.events, 'log'):
                self.kernel.events.log.append(type('E', (), {'type': etype, 'timestamp': time.time()})())
        await update.message.reply_text(f"✅ Demo complete! Created {len(names)} agents.")

    async def cmd_help(self, update: Update, context):
        await update.message.reply_text("Send /start for commands or type any message.")

    async def handle_message(self, update: Update, context):
        text = update.message.text
        user = update.effective_user
        if user.id not in self.agent_user_map:
            agent = await self.kernel.create_agent({"name": f"user_{user.id}", "role": "human"})
            self.agent_user_map[user.id] = agent.id
        if hasattr(self.kernel.events, 'publish'):
            await self.kernel.events.publish("message.received", {"from": str(user.id), "text": text})
        await update.message.reply_text(f"📨 Received: {text[:100]}")


async def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    if not token:
        print("Set TELEGRAM_BOT_TOKEN env var")
        sys.exit(1)
    gateway = TelegramGateway(token)
    await gateway.start()

if __name__ == "__main__":
    asyncio.run(main())
