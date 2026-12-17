import logging
import asyncio
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters, ContextTypes
)
from config import config
from database import init_db, ensure_user, is_banned, is_maintenance
from handlers import (
    core, ai_chat, shayari, music, fun, content, voice, admin, callbacks
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def maintenance_guard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Block non-admins during maintenance."""
    if not update.effective_user:
        return
    if is_maintenance() and not config.is_admin(update.effective_user.id):
        if update.message:
            await update.message.reply_text(
                "🔧 Bot currently in maintenance mode.\nTry again later."
            )
        return True
    return False


async def main():
    if not config.BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN missing in .env")

    init_db()
    logger.info("✅ DB ready")

    app = Application.builder().token(config.BOT_TOKEN).build()

    # ---- Core ----
    app.add_handler(CommandHandler("start", core.cmd_start))
    app.add_handler(CommandHandler("help", core.cmd_help))
    app.add_handler(CommandHandler("menu", core.cmd_menu))
    app.add_handler(CommandHandler("profile", core.cmd_profile))
    app.add_handler(CommandHandler("settings", core.cmd_settings))
    app.add_handler(CommandHandler("feedback", core.cmd_feedback))
    app.add_handler(CommandHandler("vip", core.cmd_vip))
    app.add_handler(CommandHandler("referral", core.cmd_referral))

    # ---- Features ----
    app.add_handler(CommandHandler("ai", ai_chat.cmd_ai))
    app.add_handler(CommandHandler("shayari", shayari.cmd_shayari))
    app.add_handler(CommandHandler("song", music.cmd_song))
    app.add_handler(CommandHandler("media", content.cmd_media))
    app.add_handler(CommandHandler("instagram", content.cmd_instagram))
    app.add_handler(CommandHandler("caption", content.cmd_caption))
    app.add_handler(CommandHandler("bio", content.cmd_bio))
    app.add_handler(CommandHandler("voice", voice.cmd_voice))
    app.add_handler(CommandHandler("fun", fun.cmd_fun))

    # ---- Admin ----
    app.add_handler(CommandHandler("admin", core.cmd_admin))
    app.add_handler(CommandHandler("stats", admin.cmd_stats))
    app.add_handler(CommandHandler("broadcast", admin.cmd_broadcast))
    app.add_handler(CommandHandler("ban", admin.cmd_ban))
    app.add_handler(CommandHandler("unban", admin.cmd_unban))
    app.add_handler(CommandHandler("userinfo", admin.cmd_userinfo))
    app.add_handler(CommandHandler("addvip", admin.cmd_addvip))
    app.add_handler(CommandHandler("removevip", admin.cmd_removevip))
    app.add_handler(CommandHandler("users", admin.cmd_users))
    app.add_handler(CommandHandler("maintenance", admin.cmd_maintenance))
    app.add_handler(CommandHandler("logs", admin.cmd_logs))

    # ---- Callbacks (single router) ----
    app.add_handler(CallbackQueryHandler(callbacks.handle))

    # ---- Voice ----
    app.add_handler(MessageHandler(filters.VOICE | filters.AUDIO, voice.handle_voice))

    # ---- Text messages (AI chat) ----
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, ai_chat.handle_text))

    logger.info(f"👑 {config.BOT_NAME} bot starting...")
    logger.info(f"Admin UIDs: {config.admin_ids()}")

    await app.initialize()
    await app.start()
    await app.updater.start_polling(drop_pending_updates=True)

    logger.info("✅ Bot is running. Press Ctrl+C to stop.")

    # Block forever
    try:
        while True:
            await asyncio.sleep(3600)
    except (KeyboardInterrupt, SystemExit):
        logger.info("Shutting down...")
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot stopped")
