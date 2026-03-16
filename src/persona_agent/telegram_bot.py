from __future__ import annotations

import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from .agent import PersonaAgent
from .config import get_settings, require_openai_api_key
from .schemas import AgentMode

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def parse_command_text(update: Update) -> str:
    text = update.message.text or ""
    parts = text.split(maxsplit=1)
    return parts[1].strip() if len(parts) > 1 else ""


def agent_session_id(update: Update) -> str:
    return str(update.effective_chat.id)


async def handle_mode(update: Update, context: ContextTypes.DEFAULT_TYPE, mode: AgentMode) -> None:
    settings = get_settings()
    agent = PersonaAgent(settings)
    user_text = parse_command_text(update)
    if not user_text and update.message and not (update.message.text or "").startswith("/"):
        user_text = update.message.text or ""
    if not user_text:
        await update.message.reply_text("A message is required after the command.")
        return

    if mode == AgentMode.MEMORY:
        await update.message.reply_text(agent.memory_search(user_text))
        return

    result = agent.run(
        session_id=agent_session_id(update),
        user_text=user_text,
        mode=mode,
    )
    await update.message.reply_text(result.text)


async def chat_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await handle_mode(update, context, AgentMode.CHAT)


async def reply_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await handle_mode(update, context, AgentMode.REPLY)


async def rewrite_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await handle_mode(update, context, AgentMode.REWRITE)


async def simulate_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await handle_mode(update, context, AgentMode.SIMULATE)


async def reflect_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await handle_mode(update, context, AgentMode.REFLECT)


async def memory_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await handle_mode(update, context, AgentMode.MEMORY)


async def profile_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    settings = get_settings()
    agent = PersonaAgent(settings)
    await update.message.reply_text(agent.profile_summary())


async def default_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await handle_mode(update, context, AgentMode.CHAT)


def main() -> None:
    settings = get_settings()
    if not settings.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set.")
    require_openai_api_key(settings, command_hint="python -m persona_agent.telegram_bot")

    agent = PersonaAgent(settings)
    agent.store.init()

    app = Application.builder().token(settings.telegram_bot_token).build()

    app.add_handler(CommandHandler("chat", chat_cmd))
    app.add_handler(CommandHandler("reply", reply_cmd))
    app.add_handler(CommandHandler("rewrite", rewrite_cmd))
    app.add_handler(CommandHandler("simulate", simulate_cmd))
    app.add_handler(CommandHandler("reflect", reflect_cmd))
    app.add_handler(CommandHandler("memory", memory_cmd))
    app.add_handler(CommandHandler("profile", profile_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, default_message))

    logger.info("Starting persona agent bot...")
    app.run_polling()


if __name__ == "__main__":
    main()
